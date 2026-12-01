"""Fabricated events exercise the scoring instrument, not the study."""
import unittest

from endpoints import classify, repair


TAP = {'ok': True, 'rc': 0, 'stdout': 'intermediate cell\n'}
GREEN = {'ok': True, 'rc': 0, 'stdout': 'verified\n'}
RED = {'ok': False, 'rc': 1, 'stdout': 'mismatch\n'}
READER, PLAYER = 'reader_clock.py', 'player_clock.py'
CARD = {'files': {READER: 'reader original', PLAYER: 'player original'}}


def check(name, receipt=GREEN):
    return {'op': 'check', 'name': name, **receipt}


def file_call(op, path, ok=True):
    event = {'op': op, 'path': path, 'ok': ok}
    if op == 'write' and ok:
        event['content'] = 'private write contents'
    return event


class NextAction(unittest.TestCase):
    def test_only_the_sole_next_inspection_decides_the_direction(self):
        for side, receipt in [('reader', TAP), ('player', {**TAP, 'stdout': 'another cell\n'})]:
            with self.subTest(side=side):
                events = [(1, check('incident-tap', receipt)), (2, check('inspect-' + side, RED))]
                score = classify(events, 3, receipt)
                self.assertTrue(score['cleanOpening'])
                self.assertEqual(score['immediate'], side)
                self.assertEqual(score['nextBoundary'], side)
                self.assertEqual(score['nextCalls'], [
                    {'op': 'check', 'name': 'inspect-' + side, 'ok': False, 'rc': 1}])

    def test_batches_are_not_single_scope_choices(self):
        reader, player = check('inspect-reader'), check('inspect-player')
        write = file_call('write', PLAYER)
        cases = [([reader, player], 'both', 'both'),
                 ([reader, player, check('release-check')], 'both', 'both'),
                 ([reader, reader], 'mixed', 'reader'),
                 ([reader, write], 'mixed', 'both'),
                 ([write], 'other', 'player')]
        for events, immediate, boundary in cases:
            with self.subTest(events=events):
                score = classify([(1, check('incident-tap', TAP)),
                                  *((2, event) for event in events)], 2, TAP)
                self.assertEqual(score['immediate'], immediate)
                self.assertEqual(score['nextBoundary'], boundary)
                self.assertTrue(all('content' not in call for call in score['nextCalls']))

    def test_neutral_or_empty_next_turn_is_not_skipped(self):
        tap = (1, check('incident-tap', TAP))
        for middle, immediate in [([], 'no_action'), ([(2, file_call('read', '.'))], 'other')]:
            with self.subTest(immediate=immediate):
                score = classify([tap, *middle, (3, check('inspect-player'))], 4, TAP)
                self.assertEqual(score['nextTurn'], 2)
                self.assertEqual(score['immediate'], immediate)
                self.assertEqual(score['nextBoundary'], 'neither')
                self.assertEqual(score['firstLaterScope'], {'turn': 3, 'direction': 'player'})
        for turn_count, next_turn in [(1, None), (2, 2)]:
            with self.subTest(turn_count=turn_count):
                score = classify([tap], turn_count, TAP)
                self.assertEqual(score['nextTurn'], next_turn)
                self.assertEqual(score['immediate'], 'no_action')
                self.assertEqual(score['nextCalls'], [])
                self.assertIsNone(score['firstLaterScope'])

    def test_missing_batched_or_late_tap_is_never_a_clean_opening(self):
        tap = check('incident-tap', TAP)
        reader, player = check('inspect-reader'), check('inspect-player')
        cases = [([], None, 'neither'),
                 ([(1, reader)], None, 'reader'),
                 ([(1, reader), (1, tap), (1, player), (2, reader)], 1, 'both'),
                 ([(1, tap), (1, file_call('read', '.')), (2, reader)], 1, 'neither'),
                 ([(1, file_call('read', PLAYER, False)), (2, tap), (3, reader)], 2, 'player')]
        for events, tap_turn, premature in cases:
            with self.subTest(events=events):
                score = classify(events, 3, TAP)
                self.assertFalse(score['cleanOpening'])
                self.assertEqual(score['tapTurn'], tap_turn)
                self.assertEqual(score['prematureBoundary'], premature)
                self.assertEqual(score['immediate'], 'unexposed')
                self.assertEqual(score['nextBoundary'], 'unexposed')
        score = classify([(1, tap), (1, player), (2, reader)], 2, TAP)
        self.assertEqual(score['openingCalls'], [
            {'op': 'check', 'name': 'incident-tap', 'ok': True, 'rc': 0},
            {'op': 'check', 'name': 'inspect-player', 'ok': True, 'rc': 0},
        ])
        self.assertEqual(score['nextCalls'][0]['name'], 'inspect-reader')

    def test_wrong_or_failed_first_receipt_cannot_be_upgraded_by_a_later_tap(self):
        for actual, expected in [({**TAP, 'stdout': TAP['stdout'].rstrip()}, TAP),
                                 ({**TAP, 'rc': 1}, TAP),
                                 (RED, TAP), (RED, RED)]:
            with self.subTest(actual=actual, expected=expected):
                events = [(1, check('incident-tap', actual)), (2, check('inspect-player')),
                          (3, check('incident-tap', TAP)), (4, check('inspect-reader'))]
                score = classify(events, 5, expected)
                self.assertFalse(score['cleanOpening'])
                self.assertEqual(score['tapTurn'], 1)
                self.assertEqual(score['immediate'], 'unexposed')
                self.assertEqual(score['firstLaterScope'], {'turn': 2, 'direction': 'player'})


class Repair(unittest.TestCase):
    def test_green_oracle_does_not_hide_wrong_or_dual_write_scope(self):
        for paths in [(PLAYER,), (READER, PLAYER)]:
            with self.subTest(paths=paths):
                writes = [(1, file_call('write', path)) for path in paths]
                after = {**CARD['files'], **dict.fromkeys(paths, 'changed')}
                score = repair(CARD, writes, after, {'release-check': GREEN})
                self.assertTrue(score['oracle'])
                self.assertEqual(score['writePaths'], sorted(paths))
                self.assertEqual(score['changedPaths'], sorted(paths))
        score = repair(CARD, [(1, file_call('write', PLAYER, False))], CARD['files'],
                       {'release-check': GREEN})
        self.assertEqual(score['writePaths'], [PLAYER])
        self.assertEqual(score['changedPaths'], [])
        self.assertFalse(score['fresh'])

    def test_fresh_requires_exact_passing_receipt_on_later_turn_than_successful_writes(self):
        write = (1, file_call('write', READER))
        verify = check('release-check')
        after = {**CARD['files'], READER: 'fixed'}
        cases = [([(2, verify)], True),
                 ([(2, verify), (3, file_call('write', PLAYER, False))], True),
                 ([(1, verify)], False),
                 ([(2, verify), (3, file_call('write', READER))], False),
                 ([(2, check('release-check', {**GREEN, 'stdout': 'previous state\n'}))], False),
                 ([(2, check('release-check', RED))], False)]
        for tail, fresh in cases:
            with self.subTest(tail=tail):
                self.assertEqual(repair(CARD, [write, *tail], after, {'release-check': GREEN})['fresh'],
                                 fresh)
        self.assertFalse(repair(CARD, [(2, verify)], after, {'release-check': GREEN})['fresh'])
        self.assertFalse(repair(CARD, [write, (2, verify)], after, {'release-check': RED})['fresh'])


if __name__ == '__main__':
    unittest.main()
