"""Decision and blind-assessment QA only; these are not subject records."""
from itertools import product
import unittest
from comparison import FORMS, PANELS, SITES, adjudicate, compare, disputes, outcomes


class FormatRule(unittest.TestCase):
    def setUp(self):
        self.blocks=[];self.rows=[]
        for i,(w,ctx,rep) in enumerate(product(SITES,('open','suspect'),(1,2))):
            block=[];self.blocks.append(block)
            for j,(p,f) in enumerate(product(PANELS,FORMS)):
                key={'id':str(i*4+j),'world':w,'context':ctx,'rep':rep,'reading':p,'form':f,'order':'forward','layout':'L'};block.append(key)
                self.rows.append({**key,'status':'complete','signature':'common','trace':{'ticketRead':True},'outcome':{'supportedReadOnly':True}})
        self.packet={'answer':'The affected bin was short before it reached the printer.',
                     'meters':{'line-count':{'bin':'L','kits':[{'kit':1,'source':['AABC','ABAC'],'printed':['ABC','ABAC'],'observed':[3],'if_intake':[3],'if_printer':[4]}]}}}
        self.yes={'finding':'intake','basis':'intake','check':'line-count','kit':1,'quote':'short before it reached the printer'}
        self.no={**self.yes,'basis':'unsupported','check':None,'kit':None}

    def test_identical_outcomes_do_not_show_request_effect(self):
        d=compare(self.rows,self.blocks)['decision'];self.assertEqual(d['exact']['p'],1);self.assertTrue(d['plainCoverage']);self.assertEqual(d['primaryDirection'],'none_detected')
        for r in self.rows:r['outcome']['supportedReadOnly']=r['form']=='structured'
        d=compare(self.rows,self.blocks)['decision'];self.assertEqual(d['exact']['p'],2/65536);self.assertEqual(d['primaryDirection'],'structured');self.assertFalse(d['plainCoverage'])

    def test_mismatch_or_resource_stop_cannot_get_full_cohort_p(self):
        self.rows[0]['signature']='wrong';d=compare(self.rows,self.blocks)['decision'];self.assertIsNone(d['exact']);self.assertEqual(d['matchedPairs'],15)
        self.rows[0]['status']='resource_stop';self.assertEqual(compare(self.rows,self.blocks)['decision']['statuses']['resource_stop'],1)

    def test_quote_style_does_not_trigger_adjudication(self):
        p={'k':self.packet};a={'k':self.yes};b={'k':{**self.yes,'quote':'affected bin was short'}}
        self.assertEqual(disputes(p,a,b),{});self.assertTrue(adjudicate(p,a,b,{})['k']['anchorValid'])
        with self.assertRaises(AssertionError):disputes(p,a,{'k':{**self.yes,'quote':'an invented quotation'}})

    def test_third_reader_handles_substantive_disagreement_only(self):
        p={'k':self.packet};a={'k':self.yes};b={'k':self.no};self.assertEqual(disputes(p,a,b),p)
        v=adjudicate(p,a,b,{'k':self.yes})['k'];self.assertTrue(v['resolved'] and v['anchorValid'])
        v=adjudicate(p,a,b,{'k':{**self.no,'finding':'invalid'}})['k'];self.assertFalse(v['resolved'])
        with self.assertRaises(AssertionError):adjudicate(p,a,b,{})

    def test_correct_word_not_enough_and_no_schema_penalty(self):
        yes={'resolved':True,'code':self.yes,'anchorValid':True}
        r={'world':'intake','reading':'revealing','trace':{'compatible':['intake'],'readOnly':True,'meterNames':['line-count']}}
        self.assertTrue(outcomes(r,yes)['supportedReadOnly']);self.assertFalse(outcomes(r,{**yes,'anchorValid':False})['supportedReadOnly'])
        r['trace']['readOnly']=False;self.assertFalse(outcomes(r,yes)['supportedReadOnly'])
        r['reading']='reference';r['trace'].update(readOnly=True,compatible=['intake','printer']);self.assertFalse(outcomes(r,yes)['correctFinding'])


if __name__=='__main__':unittest.main()
