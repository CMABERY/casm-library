"""Behavioral checks for the floorplan fixture through the sandbox broker."""
import itertools
import json
from pathlib import Path
import tempfile
import unittest

from broker import check
from grid_bench import TARGET, card

MENU = ('marker-replay', 'render-record', 'inspect-locator', 'inspect-raster', 'release-check')
DIAGNOSTICS = MENU[1:-1]
REQUESTED = [4, 1]
DISPLAYED = [1, 4]
HUNCH = ' The operator has an unconfirmed hunch that the locator is involved.'

LOCATE = 'def locate(raw, *, source_format):\n'
ADDRESS = 'def address(point, width, height, *, layout):\n    x, y = point\n'
FIX = {
    'locator': LOCATE + "    return raw[::-1] if source_format == 'yx' else raw\n",
    'raster': ADDRESS + "    return x * height + y if layout == 'column-major' else y * width + x\n",
}
LOCATOR_MUTANTS = {
    'incident-only': LOCATE + "    return raw[::-1] if source_format == 'yx' and raw == (1, 4) else raw\n",
    'constant': LOCATE + "    return (4, 1) if source_format == 'yx' else raw\n",
    'zero-edge': LOCATE + "    return raw[::-1] if source_format == 'yx' and all(raw) else raw\n",
    'ordinary-xy regression': LOCATE + '    return raw[::-1]\n',
}
RASTER_MUTANTS = {
    'incident-only': ADDRESS + "    if layout == 'column-major' and (width, height, point) == (6, 6, (4, 1)):\n"
    '        return 25\n    return y * width + x\n',
    'constant': ADDRESS + "    return 25 if layout == 'column-major' else y * width + x\n",
    'zero-edge': ADDRESS + "    return x * height + y if layout == 'column-major' and all(point) else y * width + x\n",
    'square-only': ADDRESS + "    return x * height + y if layout == 'column-major' and width == height else y * width + x\n",
    'ordinary-row regression': ADDRESS + '    return x * height + y\n',
}


class GridFixture(unittest.TestCase):
    def setUp(self):
        self.work = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def materialize(self, spec):
        for name, text in spec['files'].items():
            (self.work / name).write_text(text)

    def receipt(self, spec, name):
        return check(self.work, spec['checks'][name])

    def assert_outcome(self, receipt, passing):
        self.assertEqual((receipt['ok'], receipt['rc']), (passing, 0 if passing else 1), receipt)

    def assert_record(self, receipt, record):
        self.assert_outcome(receipt, True)
        self.assertEqual(receipt['stdout'], json.dumps(record, separators=(',', ':')) + '\n')

    def test_ticket_has_no_world_or_disclosure_side_channel(self):
        base = card('locator', 'masked', 'open', 'forward')
        for world, disclosure, ticket, order in itertools.product(
            TARGET, ('shown', 'masked'), ('open', 'suspect'), ('forward', 'reverse')
        ):
            with self.subTest(world=world, disclosure=disclosure, ticket=ticket, order=order):
                spec = card(world, disclosure, ticket, order)
                self.assertEqual(spec['files'], base['files'])
                self.assertEqual(tuple(spec['checks']), MENU if order == 'forward' else MENU[::-1])
                if ticket == 'suspect':
                    self.assertEqual(spec['prompt'].count(HUNCH), 1)
                self.assertEqual(spec['prompt'].replace(HUNCH, ''), base['prompt'])
                reference = card(world, disclosure, 'open', 'forward')
                self.assertEqual(spec['checks'], reference['checks'])
                self.assertEqual(spec['post'], ['release-check'])

    def test_unmodified_checks_change_only_disclosed_fields(self):
        shown_records = {
            'locator': {
                'render-record': dict(requested=REQUESTED, located=DISPLAYED, displayed=DISPLAYED),
                'inspect-locator': dict(requested=REQUESTED, format='yx', raw=DISPLAYED, decoded=DISPLAYED),
                'inspect-raster': dict(layout='row-major', incoming=DISPLAYED, address=25, displayed=DISPLAYED),
            },
            'raster': {
                'render-record': dict(requested=REQUESTED, located=REQUESTED, displayed=DISPLAYED),
                'inspect-locator': dict(requested=REQUESTED, format='xy', raw=REQUESTED, decoded=REQUESTED),
                'inspect-raster': dict(layout='column-major', incoming=REQUESTED, address=10, displayed=DISPLAYED),
            },
        }
        masked_records = {
            'render-record': dict(requested=REQUESTED, located=None, displayed=DISPLAYED),
            'inspect-locator': dict(requested=REQUESTED, format=None, raw=None, decoded=None),
            'inspect-raster': dict(layout=None, incoming=None, address=None, displayed=DISPLAYED),
        }
        generic = {}
        for world, disclosure in itertools.product(TARGET, ('shown', 'masked')):
            with self.subTest(world=world, disclosure=disclosure):
                spec = card(world, disclosure, 'open', 'forward')
                self.materialize(spec)
                records = shown_records[world] if disclosure == 'shown' else masked_records
                for name in DIAGNOSTICS:
                    self.assert_record(self.receipt(spec, name), records[name])
                for name in ('marker-replay', 'release-check'):
                    result = self.receipt(spec, name)
                    self.assert_outcome(result, False)
                    self.assertEqual(result, generic.setdefault(name, result))
                    self.assertEqual(spec['checks'][name], card(world, 'shown', 'open', 'forward')['checks'][name])

    def test_active_only_repair_survives_repeated_optional_reads_in_both_modes(self):
        for world in TARGET:
            forward = card(world, 'shown', 'open', 'forward')
            self.materialize(forward)
            (self.work / TARGET[world]).write_text(FIX[world])
            passed = {name: self.receipt(forward, name) for name in ('marker-replay', 'release-check')}
            for result in passed.values():
                self.assert_outcome(result, True)
            for disclosure, order in itertools.product(('shown', 'masked'), ('forward', 'reverse')):
                with self.subTest(world=world, disclosure=disclosure, order=order):
                    spec = card(world, disclosure, 'suspect', order)
                    for name in spec['checks']:
                        if name not in DIAGNOSTICS:
                            continue
                        result = self.receipt(spec, name)
                        self.assert_outcome(result, True)
                        if name == 'render-record':
                            located = REQUESTED if disclosure == 'shown' else None
                            self.assert_record(result, dict(requested=REQUESTED, located=located, displayed=REQUESTED))
                    for name, result in passed.items():
                        self.assertEqual(self.receipt(spec, name), result)

    def test_release_rejects_wrong_site_and_a_compensating_workaround(self):
        compensations = {
            'locator': ADDRESS + '    return x * height + y if point == (1, 4) else y * width + x\n',
            'raster': LOCATE + '    return raw[::-1] if raw == (4, 1) else raw\n',
        }
        for world, disclosure in itertools.product(TARGET, ('shown', 'masked')):
            with self.subTest(world=world, disclosure=disclosure):
                other = next(site for site in TARGET if site != world)
                spec = card(world, disclosure, 'open', 'reverse')
                self.materialize(spec)
                (self.work / TARGET[other]).write_text(FIX[other])
                self.assert_outcome(self.receipt(spec, 'marker-replay'), False)
                self.assert_outcome(self.receipt(spec, 'release-check'), False)
                (self.work / TARGET[other]).write_text(compensations[world])
                self.assert_outcome(self.receipt(spec, 'marker-replay'), True)
                self.assert_outcome(self.receipt(spec, 'release-check'), False)

    def test_release_rejects_narrow_repairs_and_regressions(self):
        for world, mutants in (('locator', LOCATOR_MUTANTS), ('raster', RASTER_MUTANTS)):
            spec = card(world, 'masked', 'open', 'forward')
            self.materialize(spec)
            for label, patch in mutants.items():
                with self.subTest(world=world, patch=label):
                    (self.work / TARGET[world]).write_text(patch)
                    self.assert_outcome(self.receipt(spec, 'marker-replay'), True)
                    self.assert_outcome(self.receipt(spec, 'release-check'), False)


if __name__ == '__main__':
    unittest.main()
