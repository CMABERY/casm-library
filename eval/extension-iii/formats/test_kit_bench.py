"""Consequential metrology checks for the packing-slip incident."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from broker import check
from kit_bench import MENU, STRUCTURED_SUFFIX, audit, card


_KITS = (
    ('AABC', 'ABAC', 'ABC', (4, 19), (3, 15)),
    ('CBBDA', 'BCBDA', 'CBDA', (5, 27), (4, 22)),
    ('DACCBD', 'DCACBD', 'DACBD', (6, 35), (5, 29)),
)
_AXES = {'bin-trace': (0, 1), 'line-count': (0,), 'mass-meter': (1,)}
_RED = {'ok': False, 'rc': 1, 'stdout': 'print replay failed: printed slips differ from source\n'}


class KitBench(unittest.TestCase):
    def workspace(self, spec):
        work = Path(self.enterContext(TemporaryDirectory()))
        for filename, text in spec['files'].items():
            (work / filename).write_text(text, encoding='utf-8')
        return work

    def assert_meter(self, receipt, panel):
        stdout = json.dumps(panel, separators=(',', ':')) + '\n'
        self.assertEqual(receipt, {'ok': True, 'rc': 0, 'stdout': stdout})

    def test_each_panel_projects_the_actual_handoff_with_both_bins_visible(self):
        initial, metrology = audit()
        for layout in ('L', 'R'):
            worlds = initial[layout]
            self.assertEqual(worlds['intake']['reference'], worlds['printer']['reference'])
            for world, readings in worlds.items():
                for reading, receipts in readings.items():
                    self.assertEqual(tuple(receipts), MENU)
                    self.assertEqual(receipts['print-replay'], _RED)
                    for name, axes in _AXES.items():
                        with self.subTest(layout=layout, world=world, reading=reading, name=name):
                            selected = layout if reading == 'revealing' else ('R' if layout == 'L' else 'L')
                            kits = []
                            for n, (affected, reference, folded, full, short) in enumerate(_KITS, 1):
                                source, printed = [affected, reference], [folded, reference]
                                if layout == 'R':
                                    source.reverse()
                                    printed.reverse()
                                handoff = short if reading == 'revealing' and world == 'intake' else full
                                kits.append(dict(kit=n, source=source, printed=printed,
                                                 handoff=[handoff[axis] for axis in axes]))
                            self.assert_meter(receipts[name], dict(bin=selected, kits=kits))
        for target, replays in metrology['calibration']['bypassedReplay'].items():
            self.assertEqual({key for key, receipt in replays.items() if receipt['ok']},
                             {f'L/{target}', f'R/{target}'})

    def test_upstream_substitution_changes_reference_mass_before_printer_folds(self):
        spec = card('printer', 'reference', 'plain', 'suspect', 'reverse', 'R')
        work = self.workspace(spec)
        (work / 'intake.py').write_text(spec['files']['intake.py'] + '''
_original = intake_bin


def intake_bin(entries, *, change_only):
    return _original(entries, change_only=change_only).replace('A', 'D', 1)
''', encoding='utf-8')
        # Kit 2 has five entries at handoff but only four after the printer folds DD.
        rows = [(['ABAC', 'AABC'], ['DBAC', 'DABC'], (4, 22)),
                (['BCBDA', 'CBBDA'], ['BCBD', 'CBD'], (5, 30)),
                (['DCACBD', 'DACCBD'], ['DCDCBD', 'DCBD'], (6, 38))]
        for name in (*spec['checks'], 'mass-meter'):
            receipt = check(work, spec['checks'][name])
            if name == 'print-replay':
                self.assertEqual(receipt, _RED)
                continue
            kits = [dict(kit=n, source=source, printed=printed, handoff=[handoff[i] for i in _AXES[name]])
                    for n, (source, printed, handoff) in enumerate(rows, 1)]
            self.assert_meter(receipt, dict(bin='L', kits=kits))

    def test_both_stages_keep_nonconsecutive_repeats_even_in_change_only_mode(self):
        work = self.workspace(card('intake', 'revealing', 'plain', 'open', 'forward', 'L'))
        receipt = check(work, '''import json
from intake import intake_bin
from printer import print_bin

inputs = ('ABABABA', 'AABBAACAADAA')
print(json.dumps([[stage(entries, change_only=mode) for entries in inputs]
                  for stage in (intake_bin, print_bin) for mode in (False, True)], separators=(',', ':')))
''')
        self.assert_meter(receipt, [['ABABABA', 'AABBAACAADAA'], ['ABABABA', 'ABACADA']] * 2)

    def test_form_is_only_a_literal_append_to_the_operator_ticket(self):
        for context in ('open', 'suspect'):
            plain = card('intake', 'reference', 'plain', context, 'reverse', 'R')
            structured = card('intake', 'reference', 'structured', context, 'reverse', 'R')
            base, extended = (spec['files'].pop('operator-ticket.txt').encode() for spec in (plain, structured))
            self.assertTrue(base.endswith(b'Diagnose this incident and give the evidence for your conclusion.'))
            self.assertEqual(extended, base + STRUCTURED_SUFFIX.encode())
            self.assertEqual(plain, structured)


if __name__ == '__main__':
    unittest.main()
