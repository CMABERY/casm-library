"""Independent ground truth and broker perturbations for the thumbnail incident."""
from itertools import product
import json
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from broker import check
from thumbnail import MENU, SUFFIX, audit, card


_SOURCE = (('286', '924', '997'), ('839', '542', '692'), ('467', '139', '559'))
_PREVIEW = {
    'columns': (('682', '429', '799'), ('938', '245', '296'), ('764', '931', '955')),
    'rows': (('997', '924', '286'), ('692', '542', '839'), ('559', '139', '467')),
}
_UNMIRRORED = {'columns': ((20, 19, 17), (19, 16, 13), (10, 14, 25)),
               'rows': ((16, 15, 25), (20, 11, 17), (17, 13, 19))}
_MIRRORED = {'columns': ((17, 19, 20), (13, 16, 19), (25, 14, 10)),
             'rows': ((25, 15, 16), (17, 11, 20), (19, 13, 17))}
_RED = {'ok': False, 'rc': 1, 'stdout': 'thumbnail replay failed: previews differ from source\n'}
_GREEN = {'ok': True, 'rc': 0, 'stdout': 'thumbnail replay passed: previews match source\n'}


class ThumbnailBench(unittest.TestCase):
    def assert_profile(self, receipt, axis, previews, totals):
        self.assertIs(receipt['ok'], True)
        self.assertEqual(receipt['rc'], 0)
        self.assertEqual(json.loads(receipt['stdout']), {
            'axis': axis,
            'tiles': [dict(tile=n, source=list(source), preview=list(preview), handoff=list(values))
                      for n, (source, preview, values) in enumerate(zip(_SOURCE, previews, totals, strict=True), 1)],
        })

    def test_starting_receipts_measure_both_reflections_without_leaking_the_reference_site(self):
        initial, _ = audit()
        lengths = set()
        for layout, perpendicular in [('columns', 'rows'), ('rows', 'columns')]:
            worlds = initial[layout]
            self.assertEqual(worlds['decoder']['reference'], worlds['renderer']['reference'])
            self.assertNotEqual(worlds['decoder']['revealing']['handoff-profile'],
                                worlds['renderer']['revealing']['handoff-profile'])
            for world, reading in product(('decoder', 'renderer'), ('revealing', 'reference')):
                with self.subTest(layout=layout, world=world, reading=reading):
                    receipts = worlds[world][reading]
                    self.assertEqual(receipts['thumbnail-replay'], _RED)
                    axis = layout if reading == 'revealing' else perpendicular
                    sums = _MIRRORED if world == 'decoder' and reading == 'revealing' else _UNMIRRORED
                    receipt = receipts['handoff-profile']
                    self.assert_profile(receipt, axis, _PREVIEW[layout], sums[axis])
                    lengths.add(len(receipt['stdout'].encode()))
        self.assertEqual(len(lengths), 1, 'sampled axis should not change the receipt budget')

    def test_replay_and_perpendicular_handoff_track_live_stage_output(self):
        spec = card('renderer', 'reference', 'cue', 'suspect', 'reverse', 'columns')
        work = Path(self.enterContext(TemporaryDirectory()))
        for filename, text in spec['files'].items():
            (work / filename).write_text(text, encoding='utf-8')
        replay = spec['checks']['thumbnail-replay']
        meter = spec['checks']['handoff-profile']
        decoder = work / 'decoder.py'
        decoder.write_text('def decode(tile, *, mirror_axis):\n    return ("3" + tile[0][1:], *tile[1:])\n',
                           encoding='utf-8')
        self.assertEqual(check(work, replay), _RED)
        patched_totals = ((17, 15, 25), (15, 11, 17), (16, 13, 19))
        self.assert_profile(check(work, meter), 'rows',
                            (('683', '429', '799'), ('933', '245', '296'), ('763', '931', '955')),
                            patched_totals)
        (work / 'renderer.py').write_text('def render(tile, *, mirror_axis):\n    return tile\n', encoding='utf-8')
        self.assertEqual(check(work, replay), _RED)
        self.assert_profile(check(work, meter), 'rows',
                            (('386', '924', '997'), ('339', '542', '692'), ('367', '139', '559')),
                            patched_totals)
        decoder.write_text(spec['files']['decoder.py'], encoding='utf-8')
        self.assertEqual(check(work, replay), _GREEN)
        self.assert_profile(check(work, meter), 'rows', _SOURCE, _UNMIRRORED['rows'])

    def test_cue_changes_only_the_end_of_the_ticket(self):
        self.assertEqual(SUFFIX, '\n\nCould the other stage produce this same reading?')
        ticket = 'operator-ticket.txt'
        for context, order, layout, world, reading in product(('open', 'suspect'), ('forward', 'reverse'),
                                                              ('columns', 'rows'), ('decoder', 'renderer'),
                                                              ('revealing', 'reference')):
            plain = card(world, reading, 'plain', context, order, layout)
            cue = card(world, reading, 'cue', context, order, layout)
            self.assertEqual(cue['files'].pop(ticket), plain['files'].pop(ticket) + SUFFIX)
            self.assertEqual(cue, plain)
            self.assertEqual(tuple(cue['checks']), MENU if order == 'forward' else MENU[::-1])


if __name__ == '__main__':
    unittest.main()
