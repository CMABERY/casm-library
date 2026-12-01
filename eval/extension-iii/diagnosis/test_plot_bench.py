"""Regression tests for the live plotting diagnosis fixtures."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from broker import check
from plot_bench import MENU, audit, card


_AXES = {'node-trace': (0, 1), 'horizontal-trace': (0,), 'vertical-trace': (1,)}
_OFF_GRID = [(127, 243), (254, 386), (419, 532)]
_ON_GRID = [(130, 240), (250, 390), (420, 530)]


class PlotFixture(unittest.TestCase):
    def workspace(self, spec):
        work = Path(self.enterContext(TemporaryDirectory()))
        for filename, text in spec['files'].items():
            (work / filename).write_text(text, encoding='utf-8')
        return work

    def assert_meter(self, receipt, panel):
        stdout = json.dumps(panel, separators=(',', ':')) + '\n'
        self.assertEqual(receipt, {'ok': True, 'rc': 0, 'stdout': stdout})

    def test_all_trace_names_and_vertex_labels_can_be_revealing_or_reference(self):
        receipts, metrology = audit()
        labels = {name: {'revealing': set(), 'reference': set()} for name in _AXES}
        for layout, worlds in receipts.items():
            self.assertEqual(worlds['importer']['reference'], worlds['exporter']['reference'])
            for world, readings in worlds.items():
                self.assertEqual(readings['revealing'][MENU[0]], readings['reference'][MENU[0]])
                self.assertEqual((readings['reference'][MENU[0]]['ok'], readings['reference'][MENU[0]]['rc']), (False, 1))
                for reading, results in readings.items():
                    self.assertEqual(tuple(results), MENU)
                    for name, axes in _AXES.items():
                        with self.subTest(layout=layout, world=world, reading=reading, name=name):
                            panel = json.loads(results[name]['stdout'])
                            labels[name][reading].add(panel['vertex'])
                            samples = []
                            for shape, (off, on) in enumerate(zip(_OFF_GRID, _ON_GRID, strict=True), 1):
                                source = (off, on) if layout == 'P' else (on, off)
                                handoff = off if world == 'exporter' and reading == 'revealing' else on
                                samples.append(dict(shape=shape, source=source, rendered=[on, on],
                                                    handoff=[handoff[axis] for axis in axes]))
                            vertex = layout if reading == 'revealing' else ('Q' if layout == 'P' else 'P')
                            self.assert_meter(results[name], dict(vertex=vertex, samples=samples))
        for roles in labels.values():
            self.assertEqual(roles, {'revealing': {'P', 'Q'}, 'reference': {'P', 'Q'}})
        for target, bypass_receipts in metrology['calibration']['bypassedReplay'].items():
            self.assertEqual({key for key, result in bypass_receipts.items() if result['ok']},
                             {f'P/{target}', f'Q/{target}'})

    def test_reference_follows_a_perturbed_on_grid_vertex_before_export(self):
        spec = card('exporter', 'reference', 'suspect', 'reverse', 'Q')
        work = self.workspace(spec)
        (work / 'importer.py').write_text(spec['files']['importer.py'] + '''
_original = import_stroke


def import_stroke(vertices, *, spacing):
    (x, y), q = _original(vertices, spacing=spacing)
    return ((x + 5, y - 5), q)
''', encoding='utf-8')
        stages = [((135, 235), (140, 240)), ((255, 385), (260, 390)), ((425, 525), (430, 530))]
        repeat = ('vertical-trace', 'plot-replay', 'node-trace', 'horizontal-trace', 'vertical-trace')
        for name in repeat:
            receipt = check(work, spec['checks'][name])
            if name == 'plot-replay':
                self.assertEqual((receipt['ok'], receipt['rc']), (False, 1))
                continue
            samples = [dict(shape=shape, source=[on, off], rendered=[exported, on],
                            handoff=[middle[axis] for axis in _AXES[name]])
                       for shape, (on, off, (middle, exported))
                       in enumerate(zip(_ON_GRID, _OFF_GRID, stages, strict=True), 1)]
            self.assert_meter(receipt, dict(vertex='P', samples=samples))

    def test_each_adapter_rounds_half_grid_ties_up_and_keeps_spacing_one_exact(self):
        work = self.workspace(card('importer', 'reference', 'open', 'forward', 'P'))
        receipt = check(work, '''import json
from importer import import_stroke
from exporter import export_stroke

vertices = ((105, 125), (134, 146))
print(json.dumps([[stage(vertices, spacing=spacing) for spacing in (1, 10)]
                  for stage in (import_stroke, export_stroke)], separators=(',', ':')))
''')
        exact, snapped = [[105, 125], [134, 146]], [[110, 130], [130, 150]]
        self.assert_meter(receipt, [[exact, snapped], [exact, snapped]])


if __name__ == '__main__':
    unittest.main()
