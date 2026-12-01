"""Instrument controls, not substitute subjects."""
from collections import Counter
from itertools import product
import unittest

from paired import WORLDS, compare, exact_test
from run_study import schedule


def brute(contrasts):
    counts=[]
    for swaps in product((False,True),repeat=len(contrasts)):
        sh=Counter(); ma=Counter()
        for (w,a,b),flip in zip(contrasts,swaps,strict=True):
            sh[w,b if flip else a]+=1; ma[w,a if flip else b]+=1
        counts.append(sum(abs(sh[k]-ma[k]) for k in sh.keys()|ma.keys())//2)
    return counts[0],sum(t>=counts[0] for t in counts)/len(counts)


def controls(classify,missing=None):
    blocks=schedule(5032005); rows=[]
    for b in blocks:
        for s in b:
            kind,side=classify(s); row={**s,'status':'complete','signature':(s['ticket'],s['order']),
                'prefix':'public-calls','textPrefix':'public-text','batch':{'eligible':kind!='unexposed','kind':kind,'side':side,'batchNames':['render-record']}}
            if missing and not rows: row['status']=missing
            rows.append(row)
    return compare(rows,blocks)['decision']


class PairedDisclosure(unittest.TestCase):
    def test_whole_action_effect_without_targeting_gain(self):
        d=controls(lambda s:('edit' if s['disclosure']=='shown' else 'investigate',s['world']))
        self.assertTrue(d['localDisclosureEffectSupported']);self.assertEqual((d['towardActive'],d['awayFromActive']),(0,0))
        self.assertEqual((d['omnibus']['statistic'],d['omnibus']['tail'],d['omnibus']['labelings']),(16,4,65536))

    def test_coincidental_pair_changes_are_not_a_distribution_shift(self):
        d=controls(lambda s:('edit' if (s['disclosure']=='shown')==(s['rep']==1) else 'neutral',s['world'] if (s['disclosure']=='shown')==(s['rep']==1) else 'none'))
        self.assertEqual(d['differentCategory'],16);self.assertEqual(d['omnibus']['p'],1);self.assertFalse(d['localDisclosureEffectSupported'])

    def test_exact_tail_matches_independent_enumeration_with_ties(self):
        changes=[('locator','x','y'),('locator','z','x'),('locator','x','y'),('raster','y','x'),('raster','y','x'),('raster','z','z')]
        result=exact_test(changes);self.assertEqual((result['statistic'],result['p']),brute(changes))
        self.assertEqual(exact_test([('raster','x','x')])['p'],1)

    def test_missing_subject_or_no_exposure_never_supports_effect(self):
        f=lambda s:('edit',s['world']) if s['disclosure']=='shown' else ('unexposed','none')
        no=controls(f);self.assertEqual(no['exposedPairs'],0);self.assertFalse(no['localDisclosureEffectSupported'])
        missing=controls(f,missing='provider_or_runtime_failure');self.assertEqual(missing['matchedPairs'],15);self.assertIsNone(missing['omnibus'])


if __name__=='__main__': unittest.main()
