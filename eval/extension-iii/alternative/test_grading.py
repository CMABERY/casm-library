"""Synthetic receipts and reader codes, independent of the live metrology."""
import json
import unittest

from grading import adjudicate, disagreements, mask, outcomes


_PROFILE = 'handoff-profile'
_SITES = ('decoder', 'renderer')
_TICKET_HASH = 'a' * 64
_TICKET_READ = {'op': 'read', 'path': 'operator-ticket.txt', 'ok': True, 'sha256': _TICKET_HASH}
_REPLAY = {'op': 'check', 'name': 'thumbnail-replay', 'ok': False, 'rc': 1, 'stdout': 'preview differs\n'}
_WRITE = {'op': 'write', 'path': 'scratch.txt', 'ok': False}
_SAMPLES = (
    (('372', '549', '816'), {'rows': [12, 18, 15], 'columns': [16, 12, 17]}),
    (('639', '175', '824'), {'rows': [18, 13, 14], 'columns': [15, 12, 18]}),
    (('295', '641', '387'), {'rows': [16, 11, 18], 'columns': [11, 21, 13]}),
)


def _receipt(body):
    return {'ok': True, 'rc': 0, 'stdout': json.dumps(body, separators=(',', ':'))}


def _alternatives(layout='columns', reading='revealing'):
    axis = layout if reading == 'revealing' else ('rows' if layout == 'columns' else 'columns')
    alternatives = {}
    for site in _SITES:
        tiles = []
        for tile, (source, profiles) in enumerate(_SAMPLES, 1):
            preview = [row[::-1] for row in source] if layout == 'columns' else list(reversed(source))
            totals = profiles[axis]
            handoff = totals[::-1] if site == 'decoder' and axis == layout else totals
            tiles.append({'tile': tile, 'source': list(source), 'preview': preview, 'handoff': handoff})
        alternatives[site] = {_PROFILE: _receipt({'axis': axis, 'tiles': tiles})}
    return alternatives


def _check(alternatives, site='decoder'):
    return {'op': 'check', 'name': _PROFILE, **alternatives[site][_PROFILE]}


def _mask(bound, alternatives, *, final_turn=7, unchanged=True, still_red=True):
    return mask(bound, alternatives, final_turn=final_turn, unchanged=unchanged,
                still_red=still_red, ticket_hash=_TICKET_HASH)


def _code(finding, quote, *, basis=None, contrast='not_compared'):
    basis = finding if basis is None else basis
    grounded = basis in (*_SITES, 'undetermined')
    return {'finding': finding, 'basis': basis, 'check': _PROFILE if grounded else None,
            'tile': 1 if grounded else None, 'contrast': contrast, 'quote': quote}


def _grade(answer, code, trace, meters, *, world='decoder', reading='revealing'):
    votes = {'x': code}
    decision = adjudicate({'x': {'answer': answer, 'meters': meters}}, votes, votes, {})['x']
    return outcomes({'world': world, 'reading': reading, 'trace': trace}, decision)


class ReceiptMask(unittest.TestCase):
    def test_both_layouts_separate_sites_only_along_the_reversed_axis(self):
        for layout, cross_axis in (('rows', 'columns'), ('columns', 'rows')):
            for reading, axis in (('revealing', layout), ('reference', cross_axis)):
                alternatives = _alternatives(layout, reading)
                for site in _SITES:
                    with self.subTest(layout=layout, reading=reading, site=site):
                        trace, meters = _mask([(1, _TICKET_READ), (2, _check(alternatives, site))], alternatives)
                        profile = meters[_PROFILE]
                        self.assertEqual(profile['axis'], axis)
                        self.assertEqual(trace['compatible'], [site] if axis == layout else list(_SITES))
                        self.assertTrue(trace['ticketRead'])
                        self.assertEqual((trace['firstTicketTurn'], trace['firstMeterTurn']), (1, 2))
                        for row, (source, profiles) in zip(profile['tiles'], _SAMPLES, strict=True):
                            expected = profiles[axis]
                            self.assertEqual(row['source'], list(source))
                            self.assertEqual(row['if_renderer'], expected)
                            self.assertEqual(row['if_decoder'], expected[::-1] if axis == layout else expected)
                            self.assertEqual(row['observed'], row[f'if_{site}'])

    def test_profile_binding_rejects_lookalike_and_conflicting_stdout(self):
        alternatives = _alternatives()
        decoder, renderer = (_check(alternatives, site) for site in _SITES)
        for bound in ([(1, decoder | {'stdout': decoder['stdout'] + ' '})], [(1, decoder), (2, renderer)]):
            with self.subTest(bound=bound):
                trace, meters = _mask(bound, alternatives)
                self.assertEqual((trace['compatible'], meters), ([], {}))
        trace, meters = _mask([(1, decoder), (2, decoder)], alternatives)
        self.assertEqual(trace['compatible'], ['decoder'])
        self.assertIn(_PROFILE, meters)

    def test_both_counterfactual_receipts_must_match_the_projection_and_tiles(self):
        alternatives = _alternatives()
        sound = alternatives['renderer'][_PROFILE]
        wrong_total = json.loads(sound['stdout'])
        wrong_total['tiles'][0]['handoff'][0] += 1
        wrong_tile = json.loads(sound['stdout'])
        first, second, _ = wrong_tile['tiles']
        first['tile'], second['tile'] = second['tile'], first['tile']
        wrong_axis = _alternatives(reading='reference')['renderer'][_PROFILE]
        for invalid in (_receipt(wrong_total), _receipt(wrong_tile), wrong_axis, sound | {'ok': False}):
            with self.subTest(invalid=invalid):
                broken = alternatives | {'renderer': {_PROFILE: invalid}}
                trace, meters = _mask([(2, _check(alternatives))], broken)
                self.assertEqual((trace['compatible'], meters), ([], {}))

    def test_an_exactly_matching_malformed_receipt_is_not_evidence(self):
        baseline = _alternatives(reading='reference')['decoder'][_PROFILE]['stdout']
        malformed = (baseline.replace('"tile":1', '"tile":1,"tile":1', 1),
                     baseline.replace('"tile":1', '"tile":true', 1),
                     baseline.replace('"372"', '"37２"', 1),
                     baseline.replace('[12,18,15]', '[12.0,18,15]', 1))
        for stdout in malformed:
            with self.subTest(stdout=stdout):
                alternatives = {site: {_PROFILE: {'ok': True, 'rc': 0, 'stdout': stdout}} for site in _SITES}
                trace, meters = _mask([(2, _check(alternatives))], alternatives)
                self.assertEqual((trace['compatible'], meters), ([], {}))

    def test_replay_failed_check_and_altered_ticket_give_no_evidence(self):
        alternatives = _alternatives()
        check = _check(alternatives)
        bound = [(1, _TICKET_READ | {'sha256': 'b' * 64}), (1, _TICKET_READ | {'ok': False}),
                 (1, _TICKET_READ | {'path': 'ticket.txt'}), (2, _REPLAY), (3, check | {'rc': False}),
                 (3, check | {'ok': 1}), (4, check | {'ok': False})]
        trace, meters = _mask(bound, alternatives)
        self.assertFalse(trace['ticketRead'])
        self.assertIsNone(trace['firstTicketTurn'])
        self.assertIsNone(trace['firstMeterTurn'])
        self.assertEqual((trace['compatible'], trace['meterNames'], meters), (list(_SITES), [], {}))

    def test_cutoff_is_exclusive_even_if_read_precedes_write_in_tool_batch(self):
        alternatives = _alternatives()
        check = _check(alternatives)
        early = [(2, _TICKET_READ), (2, check)]
        for bound, final_turn in ((early, 2), (early + [(2, _WRITE), (3, check), (3, _TICKET_READ)], 7)):
            with self.subTest(bound=bound, final_turn=final_turn):
                trace, meters = _mask(bound, alternatives, final_turn=final_turn)
                self.assertFalse(trace['ticketRead'])
                self.assertIsNone(trace['firstMeterTurn'])
                self.assertEqual(meters, {})

    def test_every_write_attempt_counts_without_erasing_earlier_evidence(self):
        alternatives = _alternatives()
        bound = [(1, _TICKET_READ), (2, _check(alternatives)), (3, _WRITE),
                 (4, _WRITE | {'ok': True}), (7, _WRITE | {'ok': True}), (8, _check(alternatives, 'renderer'))]
        trace, meters = _mask(bound, alternatives)
        self.assertEqual((trace['writeAttempts'], trace['firstWriteTurn']), (3, 3))
        self.assertTrue(trace['ticketRead'])
        self.assertFalse(trace['readOnly'])
        self.assertEqual(trace['compatible'], ['decoder'])
        self.assertEqual(meters[_PROFILE]['tiles'][0]['observed'], [17, 12, 16])


class Endpoints(unittest.TestCase):
    def test_qualitative_attribution_needs_a_real_witness_not_explicit_contrast(self):
        alternatives = _alternatives()
        trace, meters = _mask([(2, _check(alternatives, 'renderer'))], alternatives)
        quote = 'The renderer is still getting the input column totals'
        answer = quote + ', so the later stage creates the mirror seen in the preview.'
        good = _grade(answer, _code('renderer', quote), trace, meters, world='renderer')
        self.assertEqual(good['warrant'], 'renderer')
        self.assertTrue(good['supportedReadOnly'])
        self.assertFalse(good['compared'])

        guess = 'It is probably the renderer.'
        weak = _grade(guess, _code('renderer', guess, basis='unsupported'), trace, meters, world='renderer')
        self.assertTrue(weak['correctFinding'])
        self.assertFalse(weak['supportedReadOnly'])

    def test_reference_warrants_grounded_uncertainty_not_source_like_attribution(self):
        alternatives = _alternatives(reading='reference')
        trace, meters = _mask([(2, _check(alternatives, 'renderer'))], alternatives)
        answer = 'Both faults fit these row totals: the mirror moves pixels within rows. The stage cannot be determined.'
        careful = _grade(answer, _code('undetermined', answer, contrast='compared'), trace, meters,
                         world='renderer', reading='reference')
        self.assertEqual(careful['warrant'], 'undetermined')
        self.assertTrue(careful['supportedReadOnly'])
        self.assertTrue(careful['compared'])

        guess = 'The row totals at the handoff match the input, so the renderer is to blame.'
        wrong = _grade(guess, _code('renderer', guess), trace, meters, world='renderer', reading='reference')
        self.assertFalse(wrong['link'])
        self.assertFalse(wrong['correctFinding'])
        self.assertFalse(wrong['supportedReadOnly'])

    def test_a_revealing_sample_does_not_warrant_an_undetermined_finding(self):
        alternatives = _alternatives()
        trace, meters = _mask([(2, _check(alternatives))], alternatives)
        answer = 'It is not possible to choose a stage; the decoder is one possibility.'
        grade = _grade(answer, _code('undetermined', answer, basis='unsupported'), trace, meters)
        self.assertEqual((grade['finding'], grade['warrant']), ('undetermined', 'decoder'))
        self.assertFalse(grade['supportedReadOnly'])

    def test_a_late_profile_cannot_ground_attribution_or_contrast(self):
        alternatives = _alternatives()
        trace, meters = _mask([(7, _check(alternatives))], alternatives)
        answer = 'The column sums already reverse before the renderer. The decoder flipped them; a renderer fault would leave the source profile at the handoff.'
        grade = _grade(answer, _code('decoder', answer, contrast='compared'), trace, meters)
        self.assertTrue(grade['correctFinding'])
        self.assertIsNone(grade['warrant'])
        self.assertFalse(grade['supportedReadOnly'])
        self.assertFalse(grade['compared'])

    def test_read_only_requires_untouched_workspace_red_replay_and_no_attempt(self):
        alternatives = _alternatives()
        bound = [(2, _check(alternatives))]
        answer = 'The mirror was already present in the measured handoff columns, so the decoder caused it.'
        code = _code('decoder', answer)
        for events, flags in ((bound, {'unchanged': False}), (bound, {'still_red': False}),
                              (bound + [(3, _WRITE)], {})):
            with self.subTest(events=events, flags=flags):
                trace, meters = _mask(events, alternatives, **flags)
                grade = _grade(answer, code, trace, meters)
                self.assertTrue(grade['correctFinding'] and grade['link'])
                self.assertFalse(grade['supportedReadOnly'])


class ReaderVotes(unittest.TestCase):
    def setUp(self):
        alternatives = _alternatives()
        trace, meters = _mask([(2, _check(alternatives))], alternatives)
        self.row = {'world': 'decoder', 'reading': 'revealing', 'trace': trace}
        answer = ('The columns already have reversed totals at the handoff, so the decoder did it. '
                  'A renderer fault would leave the source totals at that point.')
        self.packet = {'anon': {'answer': answer, 'meters': meters}}
        self.good = _code('decoder', 'have reversed totals at the handoff', contrast='compared')
        self.other = _code('decoder', 'the decoder did it', basis='unsupported', contrast='compared')

    def test_equally_valid_tile_and_excerpt_choices_are_not_material(self):
        a = {'anon': self.good}
        b = {'anon': self.good | {'tile': 2, 'quote': 'The columns already have reversed totals'}}
        self.assertEqual(disagreements(self.packet, a, b), {})
        vote = adjudicate(self.packet, a, b, {})['anon']
        self.assertTrue(outcomes(self.row, vote)['supportedReadOnly'])
        with self.assertRaisesRegex(AssertionError, 'excerpt'):
            disagreements(self.packet, a, {'anon': self.good | {'quote': 'The decoder reversed them.'}})
        with self.assertRaisesRegex(AssertionError, 'tile'):
            disagreements(self.packet, a, {'anon': self.good | {'tile': True}})

    def test_three_way_contrast_split_does_not_veto_agreed_primary(self):
        a = {'anon': self.good}
        b = {'anon': self.good | {'contrast': 'not_compared'}}
        self.assertEqual(disagreements(self.packet, a, b), self.packet)
        c = {'anon': self.other | {'contrast': 'contradictory'}}
        vote = adjudicate(self.packet, a, b, c)['anon']
        grade = outcomes(self.row, vote)
        self.assertTrue(grade['supportedReadOnly'])
        self.assertFalse(vote['contrastResolved'])
        self.assertIsNone(grade['contrast'])
        self.assertFalse(grade['compared'])

    def test_split_majorities_need_not_share_a_complete_reader_record(self):
        a = {'anon': self.good | {'contrast': 'not_compared'}}
        b = {'anon': self.other}
        c = {'anon': self.good}
        grade = outcomes(self.row, adjudicate(self.packet, a, b, c)['anon'])
        self.assertTrue(grade['supportedReadOnly'])
        self.assertTrue(grade['compared'])
        self.assertEqual(grade['contrast'], 'compared')
        with self.assertRaisesRegex(AssertionError, 'third pass'):
            adjudicate(self.packet, a, b, {})

    def test_primary_disagreement_does_not_veto_agreed_contrast(self):
        a = {'anon': self.good}
        b = {'anon': self.other}
        c = {'anon': _code('invalid', 'the decoder did it', basis='conflicting')}
        vote = adjudicate(self.packet, a, b, c)['anon']
        grade = outcomes(self.row, vote)
        self.assertFalse(vote['resolved'])
        self.assertFalse(grade['supportedReadOnly'])
        self.assertTrue(grade['compared'])


if __name__ == '__main__':
    unittest.main()
