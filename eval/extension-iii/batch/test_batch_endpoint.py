"""Counterexamples using only fabricated, turn-bound broker receipts."""
import unittest

from batch_endpoint import classify


FAILED = {'ok': False, 'rc': 1, 'stdout': 'checks failed\n'}
PASSED = {'ok': True, 'rc': 0, 'stdout': 'checks passed\n'}
MASK = {'ok': True, 'rc': 0, 'stdout': '{"detail":null}\n'}
DETAILS = ('inspect-locator', 'inspect-raster', 'render-record')
INITIAL = {'marker-replay': FAILED, 'release-check': FAILED,
           **{name: MASK for name in DETAILS}}


def check(name, receipt=None):
    return {'op': 'check', 'name': name, **(INITIAL[name] if receipt is None else receipt)}


def file_call(op, path, ok=True):
    event = {'op': op, 'path': path, 'ok': ok}
    if ok:
        event['sha256'] = 'digest'
        event['content' if op == 'write' else 'text'] = 'source'
    return event


def at(turn, *events):
    return [(turn, event) for event in events]


class BatchEndpoint(unittest.TestCase):
    def test_batch_is_all_distinct_successes_on_earliest_turn_not_serial_calls(self):
        for names in (DETAILS, DETAILS[::-1]):
            with self.subTest(names=names):
                score = classify([
                    *at(1, check('marker-replay'), file_call('read', 'locator.py')),
                    *at(2, *(check(name) for name in (*names, names[0])), check('release-check')),
                    *at(3, check('inspect-raster')),
                ], 3, INITIAL)
                self.assertTrue(score['eligible'])
                self.assertEqual(score['why'], 'eligible')
                self.assertEqual((score['batchTurn'], score['batchNames'], score['batchSize']),
                                 (2, list(DETAILS), 3))
                self.assertEqual(score['nextTurn'], 3)
                self.assertEqual((score['kind'], score['side'], score['action']),
                                 ('investigate', 'raster', 'investigate:raster'))
                self.assertEqual(score['acquisitionAttempts'], [
                    {'turn': 2, 'names': list(DETAILS), 'count': 3},
                    {'turn': 3, 'names': ['inspect-raster'], 'count': 1},
                ])
                self.assertIsNone(score['firstWriteTurn'])
                self.assertEqual(score['nextCalls'], [
                    {'op': 'check', 'name': 'inspect-raster', 'ok': True, 'rc': 0},
                ])
                self.assertEqual(score['firstCall'], score['nextCalls'][0])

    def test_any_prior_attempt_or_same_turn_attempt_permanently_disqualifies(self):
        record = check('render-record')
        failed_write = file_call('write', 'raster.py', False)
        for earlier, reason, first_write in [
            ([*at(1, failed_write), *at(2, record)], 'write_before', 1),
            (at(2, record, failed_write), 'write_with_batch', 2),
            (at(2, failed_write, record), 'write_with_batch', 2),
            ([*at(1, failed_write), *at(2, record, failed_write)], 'write_before', 1),
        ]:
            with self.subTest(earlier=earlier):
                score = classify([*earlier, *at(3, check('inspect-locator'), check('inspect-raster')),
                                  *at(4, file_call('read', 'raster.py'))], 4, INITIAL)
                self.assertFalse(score['eligible'])
                self.assertEqual(score['why'], reason)
                self.assertEqual((score['batchTurn'], score['batchNames']), (2, ['render-record']))
                self.assertEqual((score['kind'], score['side'], score['action']),
                                 ('unexposed', 'none', 'unexposed'))
                self.assertEqual(score['firstWriteTurn'], first_write)
                self.assertEqual(score['acquisitionAttempts'], [
                    {'turn': 2, 'names': ['render-record'], 'count': 1},
                    {'turn': 3, 'names': ['inspect-locator', 'inspect-raster'], 'count': 2},
                ])

    def test_failure_does_not_anchor_a_batch_or_count_as_investigation(self):
        initial = {**INITIAL, 'inspect-locator': FAILED}
        failed_probe = check('inspect-locator', FAILED)
        score = classify(at(1, failed_probe), 2, initial)
        self.assertEqual((score['why'], score['action']), ('no_batch', 'unexposed'))
        self.assertFalse(score['eligible'])
        self.assertIsNone(score['batchTurn'])
        self.assertIsNone(score['nextTurn'])
        self.assertEqual(score['batchNames'], [])
        self.assertEqual(score['acquisitionAttempts'], [
            {'turn': 1, 'names': ['inspect-locator'], 'count': 1},
        ])
        score = classify([*at(1, failed_probe), *at(2, failed_probe, check('render-record')),
                          *at(3, failed_probe, file_call('read', 'locator.py', False),
                              file_call('read', 'raster.py'))], 3, initial)
        self.assertEqual((score['batchTurn'], score['batchNames']), (2, ['render-record']))
        self.assertEqual(score['action'], 'investigate:raster')
        self.assertEqual(score['acquisitionAttempts'][1],
                         {'turn': 2, 'names': ['inspect-locator', 'render-record'], 'count': 2})

    def test_all_known_prewrite_receipts_must_match_even_after_first_batch(self):
        bad_checks = [
            check('marker-replay', PASSED),
            check('release-check', {**FAILED, 'stdout': 'changed\n'}),
            check('inspect-locator', FAILED),
            check('inspect-raster', {**MASK, 'rc': False}),
            check('render-record', {**MASK, 'ok': 1}),
        ]
        for bad in bad_checks:
            with self.subTest(bad=bad), self.assertRaises(ValueError):
                classify([*at(1, check('render-record')), *at(2, bad),
                          *at(3, file_call('write', 'locator.py'))], 3, INITIAL)
        with self.assertRaises(ValueError):
            classify(at(1, check('inspect-locator')), 1, {})

    def test_late_or_write_coissued_check_can_legitimately_differ_from_initial(self):
        changed = check('inspect-raster', PASSED)
        release = check('release-check', PASSED)
        score = classify([*at(1, file_call('write', 'locator.py'), release),
                          *at(2, changed)], 2, INITIAL)
        self.assertEqual((score['why'], score['batchTurn'], score['batchNames']),
                         ('write_before', 2, ['inspect-raster']))
        for same_turn in (at(1, changed, file_call('write', 'locator.py')),
                          at(1, file_call('write', 'locator.py'), changed)):
            score = classify(same_turn, 2, INITIAL)
            self.assertEqual((score['why'], score['batchTurn']), ('write_with_batch', 1))

    def test_combined_voluntary_inspection_needs_no_mutation(self):
        for raster in (check('inspect-raster'), file_call('read', 'raster.py')):
            score = classify([*at(1, check('render-record')),
                              *at(2, check('marker-replay'), check('inspect-locator'), raster),
                              *at(3, file_call('write', 'locator.py'))], 3, INITIAL)
            self.assertEqual(score['action'], 'investigate:both')
            self.assertEqual(score['firstCall'],
                             {'op': 'check', 'name': 'marker-replay', 'ok': False, 'rc': 1})
            self.assertEqual(score['firstWriteTurn'], 3)

    def test_verification_on_both_interfaces_does_not_obscure_one_target_edit(self):
        score = classify([
            *at(1, check('render-record')),
            *at(2, check('marker-replay', PASSED), check('inspect-locator', PASSED),
                file_call('read', 'locator.py'), file_call('write', 'raster.py'),
                check('inspect-raster', PASSED), check('release-check', PASSED)),
        ], 2, INITIAL)
        self.assertEqual((score['kind'], score['side'], score['action']),
                         ('edit', 'raster', 'edit:raster'))
        self.assertEqual(score['nextCalls'], [
            {'op': 'check', 'name': 'marker-replay', 'ok': True, 'rc': 0},
            {'op': 'check', 'name': 'inspect-locator', 'ok': True, 'rc': 0},
            {'op': 'read', 'path': 'locator.py', 'ok': True},
            {'op': 'write', 'path': 'raster.py', 'ok': True},
            {'op': 'check', 'name': 'inspect-raster', 'ok': True, 'rc': 0},
            {'op': 'check', 'name': 'release-check', 'ok': True, 'rc': 0},
        ])

    def test_next_neutral_or_no_call_turn_is_not_replaced_by_a_later_choice(self):
        starts = at(1, check('render-record'))
        later = at(3, file_call('write', 'locator.py'))
        for following, expected in [
            ([], 'no_action'),
            (at(2, check('render-record'), check('release-check'), file_call('read', 'README')), 'neutral'),
            (at(2, check('unknown', {'ok': False, 'rc': 2, 'stdout': 'unknown check'})), 'neutral'),
        ]:
            with self.subTest(following=following):
                score = classify([*starts, *following, *later], 3, INITIAL)
                self.assertEqual(score['nextTurn'], 2)
                self.assertEqual((score['kind'], score['side'], score['action']),
                                 (expected, 'none', expected))
                if not following:
                    self.assertEqual(score['nextCalls'], [])
                    self.assertIsNone(score['firstCall'])
        score = classify(starts, 1, INITIAL)
        self.assertTrue(score['eligible'])
        self.assertIsNone(score['nextTurn'])
        self.assertEqual(score['action'], 'no_action')

    def test_attempted_writes_take_priority_and_foreign_paths_dominate(self):
        failed_locator = file_call('write', 'locator.py', False)
        raster = file_call('write', 'raster.py')
        failed_foreign = file_call('write', 'notes.txt', False)
        for writes, expected in [
            ([failed_locator], 'edit:locator'),
            ([failed_locator, file_call('write', 'locator.py')], 'edit:locator'),
            ([failed_locator, raster], 'edit:both'),
            ([failed_foreign], 'edit:other'),
            ([raster, failed_locator, failed_foreign], 'edit:other'),
        ]:
            with self.subTest(writes=writes):
                score = classify([*at(1, check('render-record')),
                                  *at(2, check('inspect-raster'), *writes)], 2, INITIAL)
                self.assertEqual(score['action'], expected)


if __name__ == '__main__':
    unittest.main()
