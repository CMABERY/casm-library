from itertools import product
import unittest

from pairs import compare


def cohort(pass_for):
    blocks=[]; rows=[]
    for i in range(8):
        block=[]; blocks.append(block)
        for panel,form in product(('revealing','reference'),('plain','cue')):
            s=dict(id=f'{i}-{panel}-{form}',rep=i//4+1,context=('open','suspect')[i%2],world=('decoder','renderer')[(i//2)%2],layout='columns',order='forward',form=form,reading=panel)
            block.append(s); passed=pass_for(i,panel,form)
            rows.append({**s,'status':'complete','signature':str(i),'trace':{'readOnly':True,'meterNames':['handoff-profile'],'ticketRead':True},
                         'outcome':{'supportedReadOnly':passed,'correctFinding':passed,'finding':s['world'] if panel=='revealing' else 'undetermined','compared':False,'contrast':'not_compared'}})
    return rows,blocks


class PairedStudy(unittest.TestCase):
    def test_ceiling_does_not_establish_a_cue_effect(self):
        r,b=cohort(lambda *_:True);d=compare(r,b)['decision']
        self.assertEqual((d['exact']['p'],d['verdicts']['both'],d['adoptLocally']),(1.,16,False))

    def test_quiet_reference_benefit_can_clear_but_revealing_harm_blocks_promotion(self):
        r,b=cohort(lambda i,p,f:p=='revealing' or (f=='cue' and i<6));d=compare(r,b)['decision']
        self.assertEqual((d['exact']['p'],d['adoptLocally']),(2/64,True))
        r,b=cohort(lambda i,p,f:(f=='cue' if p=='reference' else f=='plain' or i!=0));d=compare(r,b)['decision']
        self.assertEqual(d['exact']['p'],20/512);self.assertEqual(d['direction'],'cue');self.assertFalse(d['adoptLocally'])

    def test_mismatch_missing_rating_and_unstarted_are_not_negative_subject_results(self):
        for status in ('missing_rating','not_started','different_frame'):
            r,b=cohort(lambda i,p,f:f=='cue')
            if status=='different_frame':r[0]['signature']='other'
            else:r[0]['status']=status
            d=compare(r,b)['decision'];self.assertEqual((d['matchedPairs'],d['exact'],d['direction']),(15,None,None))
            self.assertEqual(sum(d['verdicts'].values()),15)
