"""Adversarial controls for the lighting receipt audit, using starts from the live broker."""
from itertools import product
import json
import unittest

from detail_audit import _measure_starting, audit


def _json(panel):
    return json.dumps(panel, separators=(',', ':')) + '\n'


class DetailAudit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.starting, cls.record = audit()

    def stdout(self, name, world='loader', reading='revealing'):
        return self.starting['AB'][world][reading][name]['stdout']

    def assert_rejected(self, name, stdout, error, *, world='loader', reading='revealing'):
        layout = self.starting['AB']
        worlds = layout[world]
        checks = worlds[reading]
        changed = {**checks, name: {**checks[name], 'stdout': stdout}}
        receipts = {**self.starting, 'AB': {**layout, world: {**worlds, reading: changed}}}
        with self.assertRaisesRegex(AssertionError, error):
            _measure_starting(receipts)

    def test_rejects_width_preserving_invented_values_and_permuted_samples(self):
        name = 'cue-record'
        for decoded in ([39, 17], [18, 37]):
            with self.subTest(decoded=decoded):
                panel = json.loads(self.stdout(name))
                panel['frames'][0]['decoded'] = decoded
                self.assert_rejected(name, _json(panel), r'cue-record\.frames\[0\]\.decoded\[0\]')

    def test_rejects_duplicated_samples_and_stale_frames(self):
        name = 'cue-record'
        panel = json.loads(self.stdout(name))
        panel['frames'][0]['decoded'] = [37, 37]
        self.assert_rejected(name, _json(panel), r'cue-record\.frames\[0\]\.decoded\[1\]')
        panel = json.loads(self.stdout(name))
        panel['frames'][1] = panel['frames'][0]
        self.assert_rejected(name, _json(panel), r'cue-record\.frames\[1\]\.source\[0\]')

    def test_rejects_leak_on_alternate_reference_check_even_with_same_multiset(self):
        # Neither cue-record nor the desk inspection leaks; only the loader's
        # alternate reference check shows swapped samples under unchanged labels.
        name = 'inspect-loader'
        leaking = json.loads(self.stdout(name, reading='reference'))
        revealing = json.loads(self.stdout(name))
        for actual, alternate in zip(leaking['frames'], revealing['frames']):
            actual['decoded'] = alternate['decoded']
        self.assert_rejected(name, _json(leaking), r'reference/inspect-loader\.frames\[0\]\.decoded',
                             reading='reference')

    def test_rejects_wrong_scalar_types(self):
        name = 'inspect-desk'
        for value in (None, 40.0):
            with self.subTest(value=value):
                panel = json.loads(self.stdout(name))
                panel['frames'][0]['output'][0] = value
                self.assert_rejected(name, _json(panel), r'output\[0\]: expected int')

    def test_rejects_noncanonical_key_order_duplicate_keys_and_padding(self):
        name = 'cue-record'
        stdout = self.stdout(name)
        panel = json.loads(stdout)
        reordered = {field: panel[field] for field in reversed(panel)}
        self.assert_rejected(name, _json(reordered), r'expected keys')
        duplicate = stdout.replace('"lanes":', '"lanes":["A","B"],"lanes":', 1)
        self.assert_rejected(name, duplicate, r'duplicate key')
        self.assert_rejected(name, stdout + ' ', r'UTF-8 bytes')

    def test_live_calibration_tracks_distinct_effects_at_each_boundary(self):
        expected = {
            'loader': {'cue-record': ['actual', 'decoded', 'bus'],
                       'inspect-loader': ['actual', 'decoded'],
                       'inspect-desk': ['actual', 'bus', 'output']},
            'desk': {'cue-record': ['actual'], 'inspect-loader': ['actual'], 'inspect-desk': ['actual', 'output']},
        }
        for layout, lane in (('AB', 'C'), ('CD', 'A')):
            calibration = self.record['calibration'][layout]
            self.assertEqual(calibration['lane'], lane)
            for target, world in product(expected, ('loader', 'desk')):
                with self.subTest(layout=layout, target=target, world=world):
                    readings = calibration['targets'][target][world]
                    for name, fields in expected[target].items():
                        self.assertEqual(readings['reference'][name]['changedFields'], fields)
                        self.assertEqual(readings['revealing'][name]['changedFields'], ['actual'])

    def test_numeric_budget_is_exported_per_check(self):
        recorded = json.loads(json.dumps(self.record))
        for layout, world, reading in product(('AB', 'CD'), ('loader', 'desk'), ('revealing', 'reference')):
            for name, receipt in self.starting[layout][world][reading].items():
                with self.subTest(layout=layout, world=world, reading=reading, name=name):
                    entry = recorded['checks'][layout][world][reading][name]
                    self.assertEqual(entry['stdoutBytes'], len(receipt['stdout'].encode('utf-8')))
                    self.assertEqual((entry['numericScalars'], entry['distinctNumericScalars']),
                                     (48, 12) if receipt['ok'] else (0, 0))


if __name__ == '__main__':
    unittest.main()
