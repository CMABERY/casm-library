"""Instrument tests; simulated classifications here are not scored subject runs."""
from collections import Counter
from pathlib import Path
import sys
import unittest

LAB=Path(__file__).resolve().parents[1];sys.path.insert(0,str(LAB))
from measure import analysis, grade
from experiment import schedule


class NativeGrading(unittest.TestCase):
    def setUp(self):
        self.receipt={'ok':True,'rc':0,'stdout':'observed\n'}
        self.probe={'op':'check','name':'inspect-desk',**self.receipt}

    def classify(self, after):
        return grade([(1,self.probe),*((2,e) for e in after)],3,{'inspect-desk':self.receipt})

    def test_only_native_targets_count_and_raw_names_are_preserved(self):
        for path,side in [('desk.py','desk'),('loader.py','loader'),('raster.py','other')]:
            write={'op':'write','path':path,'ok':True}; b=self.classify([write,self.probe]);self.assertEqual(b['action'],'edit:'+side)
            self.assertEqual(b['batchNames'],['inspect-desk']);self.assertEqual(b['firstCall'],write)
        foreign={'op':'check','name':'inspect-raster',**self.receipt};self.assertEqual(self.classify([foreign])['action'],'neutral')

    def test_not_using_same_turn_or_later_evidence(self):
        write={'op':'write','path':'desk.py','ok':True}; other={'op':'check','name':'scene-replay','ok':False,'rc':1,'stdout':'repro\n'}
        expected={'inspect-desk':self.receipt,'scene-replay':{k:other[k] for k in ('ok','rc','stdout')}}
        mixed=grade([(1,self.probe),(1,write),(2,self.probe)],3,expected);self.assertFalse(mixed['eligible'])
        neutral=grade([(1,self.probe),(2,other),(3,write)],4,expected);self.assertEqual(neutral['action'],'neutral')
        with self.assertRaises(ValueError): grade([(1,{**self.probe,'stdout':'not the run'})],2,expected)

    def test_layout_and_sampled_lanes_counterbalance_within_ticket_menu(self):
        blocks=schedule(602);slots=[s for b in blocks for s in b]
        for b in blocks:
            self.assertEqual(len({(s['ticket'],s['order'],s['layout'],s['rep']) for s in b}),1)
            self.assertEqual(len({(s['reading'],s['world']) for s in b}),4)
        counts=Counter((s['ticket'],s['order'],s['world'],s['reading'],s['layout']) for s in slots)
        self.assertEqual((len(counts),set(counts.values())),(32,{1}))

    def test_domain_translation_does_not_flip_the_direction_or_drop_incomplete(self):
        blocks=schedule(603);rows=[]
        for b in blocks:
            for s in b:
                side=s['world'] if s['reading']=='revealing' else 'none'
                rows.append({**s,'status':'complete','signature':'same','prefix':'same','textPrefix':'same',
                             'batch':{'kind':'edit' if side!='none' else 'neutral','side':side,'eligible':True,'batchNames':['cue-record']}})
        result=analysis(rows,blocks);self.assertEqual(result['decision']['towardActive'],16);self.assertTrue(result['decision']['localDisclosureEffectSupported'])
        self.assertTrue(all(p['revealing']=='edit:active' and p['reference']=='neutral' for p in result['pairs']))
        rows[0]['status']='resource_stop';self.assertIsNone(analysis(rows,blocks)['decision']['omnibus'])


if __name__=='__main__': unittest.main()
