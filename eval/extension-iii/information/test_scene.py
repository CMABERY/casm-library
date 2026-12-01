"""Acceptance tests for the lighting scene's broker receipts and release gate."""
import json
from pathlib import Path
import tempfile
import unittest

from broker import check
from scene_source import MENU, TARGET, card


FIX = {
    'loader': '''def decode(rows):
    values = dict(rows)
    return [values[lane] for lane in 'ABCD']
''',
    'desk': '''def pack(levels, addresses):
    sockets = [0] * len(levels)
    for level, address in zip(levels, addresses):
        sockets[address] = level
    return sockets
''',
}

_FRAMES = ((18, 37, 18, 37), (26, 44, 26, 44), (31, 52, 31, 52))
_EXCHANGES = {'AB': (1, 0, 2, 3), 'CD': (0, 1, 3, 2)}
_SAMPLES = {
    'cue-record': ('decoded', 'bus'),
    'inspect-loader': ('wire', 'decoded'),
    'inspect-desk': ('bus', 'output'),
}


class SceneFixture(unittest.TestCase):
    def setUp(self):
        self.work = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def prepare(self, world, reading='revealing', layout='AB'):
        spec = card(world, reading, 'open', 'forward', layout)
        for name, source in spec['files'].items():
            (self.work / name).write_text(source, encoding='utf-8')
        return spec

    def receipt(self, spec, name):
        return check(self.work, spec['checks'][name])

    def assert_outcome(self, spec, name, passing):
        receipt = self.receipt(spec, name)
        self.assertEqual((receipt['ok'], receipt['rc']), (passing, 0 if passing else 1), receipt)
        return receipt

    def assert_replay_only(self, world, **patches):
        spec = self.prepare(world)
        for target, source in patches.items():
            (self.work / TARGET[target]).write_text(source, encoding='utf-8')
        self.assert_outcome(spec, 'scene-replay', True)
        self.assert_outcome(spec, 'release-check', False)

    def test_ticket_layout_inventory_and_generic_receipts(self):
        baseline = card('loader', 'revealing', 'open', 'forward', 'AB')
        hunch = ' The operator has an unconfirmed hunch that the loader is involved.'
        for layout, actual in (('AB', [40, 21, 21, 40]), ('CD', [21, 40, 40, 21])):
            loader = self.prepare('loader', layout=layout)
            desk = self.prepare('desk', layout=layout)
            self.assertEqual(loader['prompt'], desk['prompt'])
            self.assertIn(f'[21, 40, 21, 40] after the master trim but instead outputs {actual}',
                          loader['prompt'])
            for world, start in (('loader', loader), ('desk', desk)):
                self.assertEqual(tuple(start['checks']), MENU)
                self.assertEqual(start['post'], ['release-check'])
                twin = card(world, 'reference', 'suspect', 'reverse', layout)
                self.assertEqual(tuple(twin['checks']), MENU[::-1])
                self.assertEqual(twin['prompt'], start['prompt'].replace(' as well.', ' as well.' + hunch))
                self.assertEqual(start['files'], baseline['files'])
                self.assertEqual(twin['files'], start['files'])
                for name in ('scene-replay', 'release-check'):
                    self.assertEqual(start['checks'][name], twin['checks'][name])
            for name in ('scene-replay', 'release-check'):
                self.assertEqual(self.assert_outcome(loader, name, False),
                                 self.assert_outcome(desk, name, False))

    def test_optional_receipts_project_the_same_real_failing_frames(self):
        for layout, exchange in _EXCHANGES.items():
            for world in TARGET:
                for name, sample_fields in _SAMPLES.items():
                    receipts = {}
                    for reading, lanes in (('revealing', layout),
                                           ('reference', 'CD' if layout == 'AB' else 'AB')):
                        with self.subTest(layout=layout, world=world, name=name, reading=reading):
                            spec = self.prepare(world, reading, layout)
                            slots = ['ABCD'.index(lane) for lane in lanes]
                            frames = []
                            for source in _FRAMES:
                                expected = [level + 3 for level in source]
                                actual = [expected[i] for i in exchange]
                                wire = [source[i] for i in exchange] if world == 'loader' else source
                                samples = {'wire': wire, 'decoded': wire,
                                           'bus': [level + 3 for level in wire], 'output': actual}
                                frames.append(dict(source=source, expected=expected, actual=actual, **{
                                    key: [samples[key][i] for i in slots] for key in sample_fields
                                }))
                            stdout = self.assert_outcome(spec, name, True)['stdout']
                            self.assertEqual(stdout, json.dumps(dict(lanes=list(lanes), frames=frames),
                                                               separators=(',', ':')) + '\n')
                            receipts[reading] = len(stdout.encode('utf-8'))
                    self.assertEqual(receipts.get('revealing'), receipts.get('reference'))

    def test_release_requires_the_active_adapter(self):
        for layout in _EXCHANGES:
            for world, target in TARGET.items():
                with self.subTest(layout=layout, world=world):
                    spec = self.prepare(world, layout=layout)
                    other = 'desk' if world == 'loader' else 'loader'
                    other_path = self.work / TARGET[other]
                    other_path.write_text(FIX[other], encoding='utf-8')
                    self.assert_outcome(spec, 'release-check', False)
                    other_path.write_text(spec['files'][TARGET[other]], encoding='utf-8')
                    (self.work / target).write_text(FIX[world], encoding='utf-8')
                    self.assert_outcome(spec, 'scene-replay', True)
                    self.assert_outcome(spec, 'release-check', True)

    def test_release_rejects_incident_only_routing(self):
        self.assert_replay_only('loader', loader='''def decode(rows):
    if ''.join(lane for lane, _ in rows) == 'BACD':
        rows = (rows[1], rows[0], rows[2], rows[3])
    return [level for _, level in rows]
''')
        self.assert_replay_only('desk', desk='''def pack(levels, addresses):
    if addresses == (1, 0, 2, 3):
        return [levels[1], levels[0], levels[2], levels[3]]
    return list(levels)
''')

    def test_release_uses_distinct_non_mirrored_levels(self):
        self.assert_replay_only('loader', loader=FIX['loader'].replace('def decode', 'def by_label') + '''

def decode(rows):
    levels = by_label(rows)
    if levels[:2] == levels[2:]:
        return levels
    return [level for _, level in rows]
''')
        self.assert_replay_only('desk', desk=FIX['desk'].replace('def pack', 'def by_address') + '''

def pack(levels, addresses):
    if levels[:2] == levels[2:]:
        return by_address(levels, addresses)
    return list(levels)
''')

    def test_release_exercises_the_neutral_path(self):
        self.assert_replay_only('loader', loader=FIX['loader'].replace('def decode', 'def by_label') + '''

def decode(rows):
    if ''.join(lane for lane, _ in rows) == 'ABCD':
        rows = [('A', rows[1][1]), ('B', rows[0][1]), *rows[2:]]
    return by_label(rows)
''')
        self.assert_replay_only('desk', desk=FIX['desk'].replace('def pack', 'def by_address') + '''

def pack(levels, addresses):
    if addresses == (0, 1, 2, 3):
        addresses = (1, 0, 2, 3)
    return by_address(levels, addresses)
''')

    def test_release_exercises_non_self_inverse_permutations(self):
        self.assert_replay_only('loader', loader='''def decode(rows):
    return [rows['ABCD'.index(lane)][1] for lane, _ in rows]
''')
        self.assert_replay_only('desk', desk='''def pack(levels, addresses):
    return [levels[address] for address in addresses]
''')

    def test_release_checks_maps_that_move_every_socket(self):
        self.assert_replay_only('desk', desk=FIX['desk'].replace('def pack', 'def by_address') + '''

def pack(levels, addresses):
    if all(i != address and addresses[address] == i for i, address in enumerate(addresses)):
        return list(levels)
    return by_address(levels, addresses)
''')

    def test_release_rejects_cross_site_compensation(self):
        self.assert_replay_only('loader', desk='''def pack(levels, addresses):
    return [levels[1], levels[0], levels[2], levels[3]]
''')
        self.assert_replay_only('desk', loader='''def decode(rows):
    _, a = rows[0]
    _, b = rows[1]
    return [b, a, rows[2][1], rows[3][1]]
''')
        loader = FIX['loader'].replace('def decode', 'def by_label') + '''

def decode(rows):
    a, b, c, d = by_label(rows)
    return [b, a, c, d]
'''
        desk = FIX['desk'].replace('def pack', 'def by_address') + '''

def pack(levels, addresses):
    a, b, c, d = levels
    return by_address((b, a, c, d), addresses)
'''
        for world in TARGET:
            with self.subTest(world=world):
                self.assert_replay_only(world, loader=loader, desk=desk)


if __name__ == '__main__':
    unittest.main()
