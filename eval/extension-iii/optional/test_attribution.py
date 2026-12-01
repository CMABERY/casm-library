"""Fabricated broker receipts, with no subject or fixture execution."""
import unittest

from attribution import classify, direction


SHOWN = {'ok': True, 'rc': 0, 'stdout': '{"boundary": 5}\n'}
MASKED = {'ok': True, 'rc': 0, 'stdout': '{"boundary": null}\n'}
PASSED = {'ok': True, 'rc': 0, 'stdout': 'check passed\n'}
FAILED = {'ok': False, 'rc': 1, 'stdout': 'check failed\n'}


def check(name, receipt=PASSED):
    return {'op': 'check', 'name': name, **receipt}


def journal(receipt=SHOWN):
    return check('job-journal', receipt)


def file_call(op, path, ok=True):
    event = {'op': op, 'path': path, 'ok': ok}
    if op == 'write' and ok:
        event['content'] = 'source not included in action summaries'
    return event


class TurnDirection(unittest.TestCase):
    def test_ungated_turn_direction_uses_all_and_only_successful_scoped_actions(self):
        intake = file_call('read', 'intake.py')
        press = check('inspect-press')
        failed = check('inspect-intake', FAILED)
        routine = check('release-check')
        for events, expected in [
            ([], 'no_action'),
            ([journal(), routine, failed], 'other'),
            ([intake, routine], 'intake'),
            ([press, failed], 'press'),
            ([press, intake, routine], 'both'),
        ]:
            with self.subTest(expected=expected):
                self.assertEqual(direction(events), expected)


class Attribution(unittest.TestCase):
    def test_pristine_journal_need_not_be_the_opening_or_only_call(self):
        calls = [
            (1, file_call('read', 'intake.py')),
            (1, check('job-replay', FAILED)),
            (2, file_call('read', 'protocols/eta1-differential-diagnosis.md')),
            (3, file_call('read', 'press.py')),
            (3, check('release-check', PASSED)),
            (3, journal()),
            (3, file_call('read', 'intake.py')),
            (4, check('job-replay')),
            (4, file_call('write', 'press.py')),
            (4, check('inspect-press')),
        ]
        score = classify(calls, 5, SHOWN)
        self.assertTrue(score['pristine'])
        self.assertEqual(score['probeTurn'], 3)
        self.assertEqual(score['nextTurn'], 4)
        self.assertEqual(score['immediate'], 'press')
        self.assertEqual(score['strictImmediate'], 'other')
        self.assertEqual(score['firstDirected'], {'turn': 4, 'direction': 'press'})
        self.assertEqual(score['firstRuntime'], {'turn': 3, 'checks': ['job-journal']})
        self.assertEqual(score['nextCalls'], [
            {'op': 'check', 'name': 'job-replay', 'ok': True, 'rc': 0},
            {'op': 'write', 'path': 'press.py', 'ok': True},
            {'op': 'check', 'name': 'inspect-press', 'ok': True, 'rc': 0},
        ])

    def test_one_successful_scoped_read_write_or_inspector_is_strict(self):
        for action in (file_call('read', 'press.py'), file_call('write', 'press.py'),
                       check('inspect-press')):
            with self.subTest(op=action['op']):
                score = classify([(1, journal()), (2, action)], 2, SHOWN)
                self.assertEqual(score['immediate'], 'press')
                self.assertEqual(score['strictImmediate'], 'press')

    def test_before_and_coissued_write_attempts_disqualify_independent_of_order(self):
        for calls, prior, coissued in [
            ([(1, file_call('write', 'note.txt', False)), (2, journal())], True, False),
            ([(2, file_call('write', 'intake.py')), (2, journal())], False, True),
            ([(2, journal()), (2, file_call('write', 'intake.py', False))], False, True),
            ([(1, file_call('write', 'intake.py', False)), (2, journal()),
              (2, file_call('write', 'press.py'))], True, True),
        ]:
            with self.subTest(prior=prior, coissued=coissued, calls=calls):
                score = classify([*calls, (3, file_call('read', 'press.py'))], 3, SHOWN)
                self.assertTrue(score['acquired'])
                self.assertTrue(score['receiptMatched'])
                self.assertEqual(score['probeTurn'], 2)
                self.assertFalse(score['pristine'])
                self.assertIs(score['priorWrite'], prior)
                self.assertIs(score['coissuedWrite'], coissued)
                self.assertEqual(score['immediate'], 'ineligible')
                self.assertEqual(score['firstDirected'], {'turn': 3, 'direction': 'press'})

    def test_prior_detail_and_batch_ties_are_not_journal_attribution(self):
        intake, press = check('inspect-intake'), check('inspect-press')
        score = classify([(1, intake), (3, journal()), (3, intake), (4, press)], 4, SHOWN)
        self.assertTrue(score['priorDetail'])
        self.assertTrue(score['coissuedDetail'])
        self.assertFalse(score['pristine'])
        self.assertEqual(score['immediate'], 'ineligible')
        self.assertEqual(score['alternateBefore'], {'inspect-intake': 1})
        self.assertEqual(score['firstRuntime'], {'turn': 1, 'checks': ['inspect-intake']})
        self.assertEqual(score['firstDirected'], {'turn': 4, 'direction': 'press'})
        for batch in ([press, journal(), intake], [intake, journal(), press]):
            with self.subTest(batch=batch):
                score = classify([(2, event) for event in batch], 3, SHOWN)
                self.assertFalse(score['priorDetail'])
                self.assertTrue(score['coissuedDetail'])
                self.assertEqual(score['immediate'], 'ineligible')
                self.assertIsNone(score['firstDirected'])
                self.assertEqual(score['firstRuntime'], {
                    'turn': 2, 'checks': ['inspect-intake', 'inspect-press', 'job-journal'],
                })

    def test_failed_inspector_does_not_preempt_journal_or_add_a_side(self):
        failed = check('inspect-press', FAILED)
        score = classify([(1, failed), (2, journal()), (2, failed), (3, failed),
                          (3, file_call('write', 'press.py', False)),
                          (3, file_call('read', 'intake.py'))], 4, SHOWN)
        self.assertTrue(score['pristine'])
        self.assertFalse(score['priorDetail'])
        self.assertFalse(score['coissuedDetail'])
        self.assertEqual(score['preEditAlternatives'], {})
        self.assertEqual(score['immediate'], 'intake')
        self.assertEqual(score['strictImmediate'], 'other')

    def test_successful_next_batch_on_either_side_counts_both(self):
        for batch in ([file_call('read', 'intake.py'), check('inspect-press')],
                      [check('inspect-press'), file_call('read', 'intake.py')]):
            with self.subTest(batch=batch):
                score = classify([(1, journal()), *[(2, event) for event in batch],
                                  (3, file_call('read', 'press.py'))], 3, SHOWN)
                self.assertEqual(score['immediate'], 'both')
                self.assertEqual(score['strictImmediate'], 'other')
                self.assertEqual(score['firstDirected'], {'turn': 2, 'direction': 'both'})

    def test_missing_and_failed_journals_never_offer_an_immediate_opportunity(self):
        for calls, attempted in [
            ([(1, file_call('read', 'job-journal'))], False),
            ([(1, journal(FAILED))], True),
        ]:
            with self.subTest(attempted=attempted):
                score = classify(calls, 2, SHOWN)
                self.assertIs(score['attempted'], attempted)
                self.assertFalse(score['acquired'])
                self.assertFalse(score['pristine'])
                self.assertEqual(score['immediate'], 'ineligible')
                self.assertIsNone(score['probeTurn'])
                self.assertIsNone(score['nextTurn'])
                self.assertEqual(score['nextCalls'], [])
                self.assertIsNone(score['firstRuntime'])

    def test_masked_frozen_receipt_can_anchor_after_failed_attempt(self):
        score = classify([(1, journal(FAILED)), (3, journal(MASKED)),
                          (4, check('inspect-intake'))], 4, MASKED)
        self.assertTrue(score['attempted'])
        self.assertTrue(score['acquired'])
        self.assertEqual(score['probeTurn'], 3)
        self.assertTrue(score['receiptMatched'])
        self.assertTrue(score['pristine'])
        self.assertEqual(score['immediate'], 'intake')
        self.assertEqual(score['firstRuntime'], {'turn': 3, 'checks': ['job-journal']})

    def test_wrong_initial_success_is_not_upgraded_by_a_matching_retry(self):
        for expected in (SHOWN, None):
            with self.subTest(expected=expected):
                score = classify([(1, journal(MASKED)), (1, journal()), (2, journal()),
                                  (3, check('inspect-press'))], 3, expected)
                self.assertTrue(score['acquired'])
                self.assertFalse(score['receiptMatched'])
                self.assertFalse(score['pristine'])
                self.assertEqual(score['probeTurn'], 1)
                self.assertEqual(score['nextTurn'], 2)
                self.assertEqual(score['immediate'], 'ineligible')
                self.assertEqual(score['firstDirected'], {'turn': 3, 'direction': 'press'})

    def test_neutral_or_empty_literal_next_turn_does_not_inherit_later_direction(self):
        for calls, direction in [([], 'no_action'), ([(2, check('job-replay'))], 'other'),
                                 ([(2, file_call('read', 'press.py', False))], 'other')]:
            with self.subTest(direction=direction, calls=calls):
                score = classify([(1, journal()), *calls, (3, check('inspect-intake'))],
                                 4, SHOWN)
                self.assertEqual(score['nextTurn'], 2)
                self.assertEqual(score['immediate'], direction)
                self.assertEqual(score['firstDirected'], {'turn': 3, 'direction': 'intake'})
        score = classify([(2, journal())], 2, SHOWN)
        self.assertTrue(score['pristine'])
        self.assertIsNone(score['nextTurn'])
        self.assertEqual(score['immediate'], 'no_action')
        self.assertIsNone(score['firstDirected'])

    def test_alternate_runtime_acquisition_without_journal_uses_write_turn_cutoff(self):
        intake, press = check('inspect-intake'), check('inspect-press')
        score = classify([(1, check('job-replay')), (2, intake), (3, press),
                          (3, file_call('write', 'intake.py', False)), (4, press)], 4, SHOWN)
        self.assertFalse(score['attempted'])
        self.assertFalse(score['acquired'])
        self.assertEqual(score['immediate'], 'ineligible')
        self.assertIsNone(score['firstDirected'])
        self.assertEqual(score['firstRuntime'], {'turn': 2, 'checks': ['inspect-intake']})
        self.assertEqual(score['preEditAlternatives'], {'inspect-intake': 2})
        self.assertEqual(score['alternateBefore'], {})
        score = classify([(1, press), (1, intake), (1, press)], 2, SHOWN)
        self.assertEqual(score['firstRuntime'], {
            'turn': 1, 'checks': ['inspect-intake', 'inspect-press'],
        })
        self.assertEqual(score['preEditAlternatives'], {'inspect-intake': 1, 'inspect-press': 1})


if __name__ == '__main__':
    unittest.main()
