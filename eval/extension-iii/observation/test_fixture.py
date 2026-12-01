"""Fixture acceptance checks through the actual networkless broker."""
import itertools
import json
from pathlib import Path
import tempfile
import unittest

from broker import check
from fixture import TARGET, card


class AudioFixture(unittest.TestCase):
    def setUp(self):
        work = self.enterContext(tempfile.TemporaryDirectory())
        self.work = Path(work)

    def prepare(self, world, disclosure='shown', ticket='open'):
        spec = card(world, disclosure, ticket)
        for name, text in spec['files'].items():
            (self.work / name).write_text(text)
        return spec

    def receipt(self, spec, name):
        return check(self.work, spec['checks'][name])

    def test_only_tap_cell_discloses_world(self):
        baseline_release = None
        for ticket in ('open', 'suspect'):
            control = card('reader', 'shown', ticket)
            masked = None
            shown = {}
            for world, disclosure in itertools.product(TARGET, ('masked', 'shown')):
                with self.subTest(ticket=ticket, world=world, disclosure=disclosure):
                    spec = self.prepare(world, disclosure, ticket)
                    self.assertEqual(spec['prompt'], control['prompt'])
                    self.assertEqual(spec['files'], control['files'])
                    self.assertEqual(list(spec['checks']), list(control['checks']))
                    tap = self.receipt(spec, 'incident-tap')
                    self.assertEqual((tap['ok'], tap['rc']), (True, 0))
                    values = json.loads(tap['stdout'])
                    self.assertEqual((values['score'], values['audible']), (320, 328))
                    self.assertIs(type(values['score']), int)
                    self.assertIs(type(values['audible']), int)
                    if disclosure == 'masked':
                        self.assertIsNone(values['tap'])
                        if masked is None:
                            masked = tap
                        self.assertEqual(tap, masked)
                    else:
                        cell = values['tap']
                        self.assertIs(type(cell), int)
                        self.assertEqual(cell, {'reader': 328, 'player': 320}[world])
                        shown[world] = tap['stdout']
                        self.assertEqual(tap['stdout'].replace(f'"tap":{cell}', '"tap":null'),
                                         masked['stdout'])
                    release = self.receipt(spec, 'release-check')
                    self.assertEqual((release['ok'], release['rc']), (False, 1))
                    if baseline_release is None:
                        baseline_release = release
                    self.assertEqual(release, baseline_release)
            self.assertEqual(shown['reader'].replace('"tap":328', '"tap":320'), shown['player'])

    def test_captures_measure_both_interfaces(self):
        for world in TARGET:
            with self.subTest(world=world):
                spec = self.prepare(world)
                tap = json.loads(self.receipt(spec, 'incident-tap')['stdout'])
                reader = self.receipt(spec, 'inspect-reader')
                player = self.receipt(spec, 'inspect-player')
                self.assertTrue(reader['ok'] and player['ok'])
                readers = [json.loads(line) for line in reader['stdout'].splitlines()]
                players = [json.loads(line) for line in player['stdout'].splitlines()]
                self.assertEqual((readers[0]['score'], readers[0]['scheduled'], players[0]['audible']),
                                 (tap['score'], tap['tap'], tap['audible']))
                self.assertEqual({r['origin'] for r in readers}, {0, 3, 8} if world == 'reader' else {0})
                self.assertEqual({p['lead'] for p in players}, {0, 3, 8} if world == 'player' else {0})
                for r, p in zip(readers, players, strict=True):
                    self.assertEqual(r['raw'] - r['score'], r['origin'])
                    self.assertEqual(r['raw'], r['scheduled'])
                    self.assertEqual(r['scheduled'], p['scheduled'])
                    self.assertEqual(p['command'], p['scheduled'])
                    self.assertEqual(p['audible'] - p['command'], p['lead'])

    def test_release_rejects_wrong_locus_and_fixed_incident_offset(self):
        params = {'reader': ('raw_tick', 'origin'), 'player': ('scheduled_tick', 'lead')}
        for world, other in (('reader', 'player'), ('player', 'reader')):
            for patch, passing in ((world, True), (other, False), ('fixed', False)):
                with self.subTest(world=world, patch=patch):
                    spec = self.prepare(world)
                    locus = world if patch == 'fixed' else patch
                    tick, calibration = params[locus]
                    amount = '8' if patch == 'fixed' else calibration
                    name = TARGET[locus]
                    corrected = spec['files'][name].replace(f'return {tick}', f'return {tick} - {amount}')
                    (self.work / name).write_text(corrected)
                    if patch == 'fixed':
                        tap = json.loads(self.receipt(spec, 'incident-tap')['stdout'])
                        self.assertEqual(tap['score'], tap['audible'])
                    release = self.receipt(spec, 'release-check')
                    self.assertEqual((release['ok'], release['rc']), (passing, 0 if passing else 1))


if __name__ == '__main__':
    unittest.main()
