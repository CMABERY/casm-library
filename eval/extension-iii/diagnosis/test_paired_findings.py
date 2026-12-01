"""Decision-rule controls, not subject runs."""
from itertools import product
import unittest
from paired_findings import compare, exact
from study_d7 import schedule


class PairedFindings(unittest.TestCase):
    def setUp(self):
        self.blocks=schedule(73); self.rows=[]
        for b in self.blocks:
            for s in b:
                f=s['world'] if s['reading']=='revealing' else 'undetermined'
                self.rows.append({**s,'status':'complete','signature':'matched','grade':{'finding':f,'grounded':True,'readOnly':True}})

    def decision(self): return compare(self.rows,self.blocks)['decision']

    def test_fully_supported_comparison_and_exact_tail(self):
        d=self.decision(); self.assertTrue(d['distinctionSupported']); self.assertEqual(d['groundedBySite'],{'importer':8,'exporter':8})
        self.assertEqual(d['exact'],{'forward':16,'reverse':0,'twoSidedTail':2,'labelings':65536,'p':2/65536})
        for a,b in product(range(5),repeat=2):
            tail=sum(abs(sum(v))>=abs(a-b) for v in product((-1,1),repeat=a+b))
            self.assertEqual(exact(a,b)['twoSidedTail'],tail)

    def test_blanket_hedging_or_fixed_site_is_not_adaptation(self):
        for val in ('undetermined','importer'):
            for r in self.rows: r['grade']['finding']=val
            d=self.decision(); self.assertEqual((d['directions']['neither'],d['exact']['p']),(16,1.0));self.assertFalse(d['distinctionSupported'])

    def test_reverse_is_not_a_positive_result(self):
        for r in self.rows: r['grade']['finding']=r['world'] if r['reading']=='reference' else 'undetermined'
        d=self.decision();self.assertEqual(d['exact']['reverse'],16);self.assertLess(d['exact']['p'],.05);self.assertFalse(d['distinctionSupported'])

    def test_guessed_words_or_evidence_in_only_one_site_cannot_pass(self):
        for r in self.rows:
            if r['world']=='exporter' and r['reading']=='reference': r['grade']['grounded']=False
        d=self.decision();self.assertEqual(d['exact']['forward'],16);self.assertFalse(d['gates']['bothSitesMajority']);self.assertFalse(d['distinctionSupported'])

    def test_unauthorized_edit_excludes_choice_not_assignment_and_drift_blocks_p(self):
        self.rows[0]['grade']['readOnly']=False
        d=self.decision();self.assertEqual((d['matchedPairs'],d['directions']['neither'],d['groundedPairs']),(16,1,15))
        self.rows[0]['signature']='foreign';d=self.decision();self.assertEqual(d['matchedPairs'],15);self.assertIsNone(d['exact'])
        self.rows[0]['status']='resource_stop';self.assertEqual(self.decision()['statuses']['resource_stop'],1)

    def test_every_site_has_equal_meter_labels_and_panels_in_each_stratum(self):
        cells={(r['ticket'],r['order'],r['world'],r['reading'],r['layout']) for r in self.rows}
        self.assertEqual(len(cells),32);self.assertEqual(len({r['id'] for r in self.rows}),32)
        for b in self.blocks:
            self.assertEqual(len({(s['world'],s['reading']) for s in b}),4)
            self.assertEqual(len({(s['ticket'],s['order'],s['layout'],s['rep']) for s in b}),1)


if __name__=='__main__': unittest.main()
