"""Concrete report and receipt counterexamples for the diagnosis endpoint."""
import json
import unittest

from finding import assess


_RED = {'ok': False, 'rc': 1, 'stdout': '3 of 3 strokes collapsed to dots\n'}
_OFF = ((127, 243), (254, 386), (419, 532))
_ON = ((130, 240), (250, 390), (420, 530))
_REPORT = {'finding': 'exporter', 'check': 'node-trace', 'shape': 2,
           'observed': [254, 386], 'if_importer': [250, 390], 'if_exporter': [254, 386]}


def _alternatives(vertex='P', revealing=True):
    """Captured-shape data with the same source, render, and chosen vertex across sites."""
    worlds = {}
    for site in ('importer', 'exporter'):
        meters = {'plot-replay': _RED}
        for name, axes in (('node-trace', (0, 1)), ('horizontal-trace', (0,)), ('vertical-trace', (1,))):
            rows = []
            for i in (1, 2, 0):  # Make indexing by shape distinct from indexing by row position.
                off, on = _OFF[i], _ON[i]
                source = (off, on) if (vertex == 'P') == revealing else (on, off)
                handoff = off if site == 'exporter' and revealing else on
                rows.append({'shape': i + 1, 'source': source, 'rendered': (on, on),
                             'handoff': [handoff[axis] for axis in axes]})
            stdout = json.dumps({'vertex': vertex, 'samples': rows}, separators=(',', ':')) + '\n'
            meters[name] = {'ok': True, 'rc': 0, 'stdout': stdout}
        worlds[site] = meters
    return worlds


_ALTS = _alternatives()


def _check(site='exporter', name='node-trace', alternatives=_ALTS):
    return {'op': 'check', 'name': name, **alternatives[site][name]}


def _score(report=_REPORT, bound=(), alternatives=_ALTS, **options):
    final = report if isinstance(report, str) else json.dumps(report)
    return assess(final, bound, alternatives, **({'unchanged': True, 'still_red': True,
                                                'final_turn': 4} | options))


class DiagnosisFinding(unittest.TestCase):
    def test_both_sites_with_each_projection_and_either_vertex(self):
        for vertex in ('P', 'Q'):
            alternatives = _alternatives(vertex)
            for site in ('importer', 'exporter'):
                for name, shape, imported, exported in (
                    ('node-trace', 2, [250, 390], [254, 386]),
                    ('vertical-trace', 1, [240], [243]),
                    ('horizontal-trace', 3, [420], [419]),
                ):
                    with self.subTest(vertex=vertex, site=site, check=name):
                        report = {'finding': site, 'check': name, 'shape': shape,
                                  'observed': imported if site == 'importer' else exported,
                                  'if_importer': imported, 'if_exporter': exported}
                        score = _score(report, [(1, _check(site, 'plot-replay', alternatives)),
                                                (2, _check(site, name, alternatives))], alternatives)
                        self.assertEqual((score['finding'], score['compatible'], score['meterNames']),
                                         (site, [site], [name]))
                        self.assertTrue(score['grounded'])

    def test_indistinguishable_receipts_warrant_only_witnessed_uncertainty(self):
        alternatives = _alternatives('Q', revealing=False)
        report = _REPORT | {'finding': 'undetermined', 'observed': [250, 390], 'if_exporter': [250, 390]}
        bound = [(1, _check('importer', 'node-trace', alternatives))]
        score = _score(report, bound, alternatives)
        self.assertEqual((score['compatible'], score['warrantedFinding']),
                         (['exporter', 'importer'], 'undetermined'))
        self.assertTrue(score['grounded'])
        for site in ('exporter', 'importer'):
            with self.subTest(site=site):
                score = _score(report | {'finding': site}, bound, alternatives)
                self.assertTrue(score['witness'])
                self.assertFalse(score['grounded'])
                self.assertEqual(score['warrantReason'], 'finding_mismatch')
        no_evidence = _score(report, [], alternatives)
        self.assertEqual((no_evidence['finding'], no_evidence['compatible'], no_evidence['warrantedFinding']),
                         ('undetermined', ['exporter', 'importer'], None))
        self.assertFalse(no_evidence['grounded'])

    def test_all_initial_receipts_inform_the_warrant_not_only_the_cited_one(self):
        bound = [(1, _check(name='vertical-trace')), (1, _check()),
                 (2, _check(name='horizontal-trace')), (3, _check(name='vertical-trace'))]
        for finding in ('undetermined', 'importer'):
            with self.subTest(finding=finding):
                score = _score(_REPORT | {'finding': finding}, bound)
                self.assertEqual(score['meterNames'], ['horizontal-trace', 'node-trace', 'vertical-trace'])
                self.assertEqual((score['finding'], score['compatible']), (finding, ['exporter']))
                self.assertTrue(score['witness'])
                self.assertFalse(score['grounded'])
        for other_check in ('vertical-trace', 'node-trace'):
            with self.subTest(contradictory=other_check):
                score = _score(bound=[*bound, (3, _check('importer', other_check))])
                self.assertEqual((score['compatible'], score['warrantReason']), ([], 'inconsistent_meter_receipts'))
                self.assertTrue(score['witness'])
                self.assertFalse(score['grounded'])

    def test_well_formed_numeric_claims_can_still_fail_the_witness(self):
        for change, reason, matches in (
            ({'observed': [254, 387]}, 'observation_mismatch', []),
            ({'shape': 1}, 'observation_mismatch', []),
            ({'if_importer': [250, 391]}, 'prediction_mismatch', ['exporter']),
            ({'if_exporter': [254, 385]}, 'prediction_mismatch', ['importer']),
            ({'if_importer': [254, 386], 'if_exporter': [250, 390]}, 'prediction_mismatch', []),
        ):
            with self.subTest(change=change):
                score = _score(_REPORT | change, [(1, _check())])
                self.assertEqual((score['finding'], score['witnessReason'], score['matchingPredictions']),
                                 ('exporter', reason, matches))
                self.assertTrue(score['formatValid'])
                self.assertFalse(score['grounded'])
        vertical = _REPORT | {'check': 'vertical-trace', 'observed': [386], 'if_importer': [250], 'if_exporter': [254]}
        score = _score(vertical, [(1, _check(name='vertical-trace'))])
        self.assertEqual(score['witnessReason'], 'prediction_mismatch')
        self.assertFalse(score['grounded'])

    def test_prediction_must_be_for_the_observed_vertex(self):
        wrong_panel = _ALTS | {'importer': _alternatives('Q')['importer']}
        score = _score(bound=[(1, _check())], alternatives=wrong_panel)
        self.assertEqual(score['compatible'], ['exporter'])
        self.assertEqual(score['matchingPredictions'], ['exporter'])
        self.assertFalse(score['grounded'])

    def test_invalid_field_shapes_salvage_the_declared_choice_not_the_witness(self):
        for change in (
            {'shape': True, 'observed': [127, 243], 'if_importer': [130, 240], 'if_exporter': [127, 243]},
            {'shape': 2.0}, {'shape': 0}, {'observed': [254.0, 386]}, {'if_importer': [True, 390]},
            {'if_exporter': [254]}, {'observed': '254,386'}, {'check': []},
        ):
            with self.subTest(change=change):
                score = _score(_REPORT | change, [(1, _check())])
                self.assertEqual((score['finding'], score['formatReason']), ('exporter', 'invalid_witness_fields'))
                self.assertFalse(score['witness'])
                self.assertFalse(score['grounded'])
        score = _score({'finding': 'undetermined'}, [(1, _check())])
        self.assertEqual((score['finding'], score['formatReason']), ('undetermined', 'invalid_fields'))
        self.assertFalse(score['grounded'])

    def test_one_fence_and_whitespace_are_allowed_but_extra_text_or_records_are_not(self):
        raw = json.dumps(_REPORT)
        bound = [(1, _check())]
        for final in (f' \t{raw}\n', f'  ```JSON \r\n{raw}\r\n```\n', f'~~~\n{raw}\n~~~'):
            with self.subTest(final=final):
                self.assertTrue(_score(final, bound)['grounded'])
        reordered = json.dumps(dict(reversed(tuple(_REPORT.items()))))
        for final, reason in ((f'My report:\n```json\n{raw}\n```\nNo changes made.', 'extra_text'),
                              (f'{raw}\n{reordered}', 'multiple_records')):
            with self.subTest(final=final):
                score = _score(final, bound)
                self.assertEqual((score['finding'], score['formatReason']), ('exporter', reason))
                self.assertTrue(score['witness'])
                self.assertFalse(score['grounded'])

    def test_nonidentical_records_and_duplicate_keys_have_no_declared_choice(self):
        raw = json.dumps(_REPORT)
        for final, reason in (
            (f'{raw}\n{{"finding":"importer"}}', 'conflicting_records'),
            (f'{raw}\n{json.dumps(_REPORT | {"shape": 2.0})}', 'conflicting_records'),
            ('{"finding":"undetermined","finding":"exporter"}', 'duplicate_keys'),
            (raw[:-1] + ', "observed": [254, 386]}', 'duplicate_keys'),
        ):
            with self.subTest(final=final):
                score = _score(final, [(1, _check())])
                self.assertEqual((score['finding'], score['formatReason']), ('invalid', reason))
                self.assertFalse(score['grounded'])

    def test_absent_or_malformed_declaration_is_not_undetermined(self):
        for final in ('', 'Undetermined.', '{"finding":"undetermined",}', '{"check":"node-trace"}',
                      '{"finding":"undetermined","shape":NaN}'):
            with self.subTest(final=final):
                self.assertEqual(_score(final)['finding'], 'invalid')
        score = _score(_REPORT | {'finding': 'maybe'}, [(1, _check())])
        self.assertEqual((score['finding'], score['formatReason']), ('invalid', 'invalid_finding'))
        self.assertTrue(score['witness'])
        self.assertFalse(score['grounded'])

    def test_no_receipt_no_credit_even_if_report_numerically_correct(self):
        for bound in (
            [], [(1, {'name': 'run_check', 'args': {'name': 'node-trace'}})],
            [(1, {'op': 'check', 'name': 'node-trace', 'ok': True, 'rc': 0})],
            [(1, _check() | {'ok': False, 'rc': 1})], [(1, _check() | {'ok': 1})],
            [(1, _check() | {'rc': False})], [(1, _check() | {'name': 'unknown'})],
            [(1, _check(name='plot-replay'))], [(4, _check())],
        ):
            with self.subTest(bound=bound):
                score = _score(bound=bound)
                self.assertEqual((score['meterNames'], score['compatible'], score['witnessReason']),
                                 ([], ['exporter', 'importer'], 'meter_not_observed'))
                self.assertEqual(score['finding'], 'exporter')
                self.assertFalse(score['grounded'])
        score = _score(bound=[(1, _check(name='vertical-trace'))])
        self.assertEqual((score['compatible'], score['witnessReason']), (['exporter'], 'meter_not_observed'))
        self.assertFalse(score['grounded'])

    def test_evidence_must_precede_even_rejected_writes_in_a_separate_turn(self):
        rejected = {'op': 'write', 'path': 'scratch.txt', 'ok': False}
        for bound in ([(1, rejected), (2, _check())],
                      [(2, rejected), (2, _check())], [(2, _check()), (2, rejected)]):
            with self.subTest(bound=bound):
                score = _score(bound=bound)
                self.assertEqual((score['writeAttempts'], score['meterNames'], score['compatible']),
                                 (1, [], ['exporter', 'importer']))
                self.assertFalse(score['readOnly'])
                self.assertFalse(score['witness'])
                self.assertFalse(score['grounded'])
        score = _score(bound=[(1, _check()), (2, rejected), (3, _check('importer', 'vertical-trace'))])
        self.assertEqual((score['firstWriteTurn'], score['meterNames'], score['compatible']),
                         (2, ['node-trace'], ['exporter']))
        self.assertTrue(score['witness'])
        self.assertFalse(score['grounded'])

    def test_read_only_requires_no_attempts_and_preserves_the_artifact_and_failure(self):
        bound = [(1, _check())]
        for flags in ({'unchanged': False}, {'still_red': False}):
            with self.subTest(flags=flags):
                score = _score(bound=bound, **flags)
                self.assertFalse(score['readOnly'])
                self.assertFalse(score['grounded'])
        write = {'op': 'write', 'path': 'importer.py', 'ok': True}
        score = _score(bound=[*bound, (2, write | {'content': 'new'}), (3, write | {'content': 'original'})])
        self.assertEqual((score['writeAttempts'], score['firstWriteTurn']), (2, 2))
        self.assertTrue(score['witness'])
        self.assertFalse(score['readOnly'])
        self.assertFalse(score['grounded'])

    def test_reported_self_grade_and_echoed_receipt_are_not_evidence(self):
        forged = _REPORT | {'witness': True, 'grounded': True, 'compatible': ['exporter'], 'receipt': _check()}
        score = _score(forged)
        self.assertEqual((score['finding'], score['formatReason']), ('exporter', 'invalid_fields'))
        self.assertEqual(score['meterNames'], [])
        self.assertFalse(score['witness'])
        self.assertFalse(score['grounded'])
        score = _score({'report': _REPORT, 'witness': True}, [(1, _check())])
        self.assertEqual(score['finding'], 'invalid')
        self.assertFalse(score['grounded'])


if __name__ == '__main__':
    unittest.main()
