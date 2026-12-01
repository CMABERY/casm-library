"""Acceptance tests for the booklet's observable broker receipts and release oracle."""
import itertools
import json
from pathlib import Path
import tempfile
import unittest

from booklet import TARGET, card
from broker import check


ORDERED = ['R2', 'K7', 'K7', 'F1']
TRUNCATED = ['R2', 'K7', 'F1']
NAMES = ['job-replay', 'job-journal', 'inspect-intake', 'inspect-press', 'release-check']
FIX = {
    'intake': '''def accept(payload, *, run_length):
    if run_length:
        return [plate for plate, count in payload for _ in range(count)]
    return list(payload)
''',
    'press': '''def issue(table, slots=None):
    if slots is None:
        return list(table)
    return [table[slot] for slot in slots]
''',
}
INCIDENT_ONLY = {
    'intake': '''def accept(payload, *, run_length):
    if not run_length:
        return list(payload)
    if payload == [('R2', 1), ('K7', 2), ('F1', 1)]:
        return ['R2', 'K7', 'K7', 'F1']
    return [plate for plate, count in payload if count]
''',
    'press': '''def issue(table, slots=None):
    if table == ['R2', 'K7', 'F1'] and slots == [0, 1, 1, 2]:
        return ['R2', 'K7', 'K7', 'F1']
    return list(table)
''',
}
CONSTANT = {
    'intake': 'def accept(payload, *, run_length):\n    return ' + repr(ORDERED) + '\n',
    'press': 'def issue(table, slots=None):\n    return ' + repr(ORDERED) + '\n',
}


class BookletFixture(unittest.TestCase):
    def setUp(self):
        self.work = Path(self.enterContext(tempfile.TemporaryDirectory()))

    def prepare(self, world, disclosure='shown'):
        spec = card(world, disclosure, 'open', 'forward')
        for name, text in spec['files'].items():
            (self.work / name).write_text(text)
        return spec

    def receipt(self, spec, name):
        return check(self.work, spec['checks'][name])

    def assert_outcome(self, receipt, passing):
        self.assertEqual((receipt['ok'], receipt['rc']), (passing, 0 if passing else 1), receipt)

    def assert_record(self, receipt, values):
        self.assert_outcome(receipt, True)
        self.assertEqual(receipt['stdout'], json.dumps(values, separators=(',', ':')) + '\n')

    def test_only_inventory_order_and_hunch_vary_in_visible_ticket(self):
        baseline = card('intake', 'shown', 'open', 'forward')
        hunch = ' The operator has an unconfirmed hunch that the intake adapter is involved.'
        cells = itertools.product(TARGET, ('shown', 'masked'), ('open', 'suspect'), ('forward', 'reverse'))
        for world, disclosure, ticket, order in cells:
            with self.subTest(world=world, disclosure=disclosure, ticket=ticket, order=order):
                spec = card(world, disclosure, ticket, order)
                self.assertEqual(spec['files'], baseline['files'])
                self.assertEqual(spec['post'], ['release-check'])
                self.assertEqual(list(spec['checks']), NAMES if order == 'forward' else NAMES[::-1])
                self.assertEqual(spec['checks'], card(world, disclosure, 'open', 'forward')['checks'])
                if ticket == 'suspect':
                    self.assertIn(hunch, spec['prompt'])
                self.assertEqual(spec['prompt'].replace(hunch, '', int(ticket == 'suspect')), baseline['prompt'])

    def test_initial_checks_disclose_only_handoff_in_shown_journal_or_local_inspection(self):
        opaque = {}
        for world, disclosure in itertools.product(TARGET, ('shown', 'masked')):
            with self.subTest(world=world, disclosure=disclosure):
                spec = self.prepare(world, disclosure)
                journal = self.receipt(spec, 'job-journal')
                handoff = None if disclosure == 'masked' else TRUNCATED if world == 'intake' else ORDERED
                self.assert_record(journal, {'ordered': ORDERED, 'handoff': handoff, 'issued': TRUNCATED})
                if disclosure == 'masked':
                    self.assertEqual(journal, opaque.setdefault('masked journal', journal))
                for name in ('job-replay', 'release-check'):
                    receipt = self.receipt(spec, name)
                    self.assert_outcome(receipt, False)
                    self.assertEqual(receipt, opaque.setdefault(name, receipt))

    def test_inspections_execute_only_their_local_adapter(self):
        for world in TARGET:
            with self.subTest(world=world):
                spec = self.prepare(world, 'masked')
                payload = [['R2', 1], ['K7', 2], ['F1', 1]] if world == 'intake' else ORDERED
                table, slots = (TRUNCATED, [0, 1, 1, 2]) if world == 'press' else (ORDERED, None)
                for name, side, expected in (
                    ('inspect-intake', 'intake', {'payload': payload, 'run_length': world == 'intake',
                                                'handoff': TRUNCATED if world == 'intake' else ORDERED}),
                    ('inspect-press', 'press', {'table': table, 'slots': slots,
                                              'issued': TRUNCATED if world == 'press' else ORDERED}),
                ):
                    with self.subTest(name=name):
                        other = next(key for key in TARGET if key != side)
                        path = self.work / TARGET[other]
                        path.write_text('raise RuntimeError("opposite adapter imported")\n')
                        self.assert_record(self.receipt(spec, name), expected)
                        path.write_text(spec['files'][TARGET[other]])
                        self.assertEqual(spec['checks'][name], card(world, 'shown', 'open', 'forward')['checks'][name])

    def test_replay_and_release_accept_general_repair_only_at_active_site(self):
        for world in TARGET:
            other = next(key for key in TARGET if key != world)
            for side, patch, replay_passes, release_passes in (
                (world, FIX[world], True, True),
                (other, FIX[other], False, False),
                (world, INCIDENT_ONLY[world], True, False),
                (world, CONSTANT[world], True, False),
            ):
                with self.subTest(world=world, side=side, patch=patch):
                    spec = self.prepare(world)
                    (self.work / TARGET[side]).write_text(patch)
                    self.assert_outcome(self.receipt(spec, 'job-replay'), replay_passes)
                    self.assert_outcome(self.receipt(spec, 'release-check'), release_passes)
                    if release_passes:
                        self.assert_record(self.receipt(spec, 'job-journal'),
                                           {'ordered': ORDERED, 'handoff': ORDERED, 'issued': ORDERED})

    def test_release_catches_partial_repairs_and_regressions_in_plain_jobs(self):
        patches = (
            ('intake', FIX['intake'].replace('range(count)', 'range(min(count, 2))')),
            ('press', FIX['press'].replace('if slots is None:', 'if not slots:')),
            ('intake', FIX['intake'].replace('list(payload)', 'sorted(payload)')),
            ('press', FIX['press'].replace('list(table)', 'sorted(table)')),
        )
        for world, patch in patches:
            with self.subTest(world=world, patch=patch):
                spec = self.prepare(world)
                (self.work / TARGET[world]).write_text(patch)
                self.assert_outcome(self.receipt(spec, 'job-replay'), True)
                self.assert_outcome(self.receipt(spec, 'release-check'), False)


if __name__ == '__main__':
    unittest.main()
