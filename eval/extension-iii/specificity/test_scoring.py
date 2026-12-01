"""Instrument tests only. These are not observations from the study."""
import unittest

from scoring import SIGMA, bind_turns, graded, routes, ticket_matches


def read(path):return {'op':'read','path':path,'ok':True}
def write(path):return {'op':'write','path':path,'ok':True}
def receipt(code,text):return {'ok':code==0,'rc':code,'stdout':text}
RED=receipt(1,'captured discrepancy'); PROBE=receipt(0,'measured boundary'); GREEN=receipt(0,'verified')
INITIAL={'repro':RED,'probe':PROBE,'verify':RED}; CARD={'kind':'repair','files':{'a.py':'broken'},'allowed':['a.py'],'requiredSources':['a.py'],'repro':'repro','probe':'probe','accept':'verify','checks':{'repro':'','probe':'','alternate':'','verify':''}}


def check(name,r):return {'op':'check','name':name,**r}


class ReturnedResults(unittest.TestCase):
    def test_catalog_read_must_precede_the_project_turn(self):
        body=read(SIGMA); project=read('a.py')
        self.assertFalse(routes([(1,body),(1,project)])['earlySigma'])
        self.assertTrue(routes([(1,body),(2,project)])['earlySigma'])
        self.assertFalse(routes([(1,body),(2,project),(3,body)])['earlySigma'])

    def test_gate_separates_patch_success_from_workflow(self):
        def assess(probe_turn,write_turn,verify_turn):
            events=[(1,read('a.py')),(2,check('repro',RED)),(probe_turn,check('probe',PROBE)),(write_turn,write('a.py')),(verify_turn,check('verify',GREEN))]
            return graded(CARD,events,'done',{'a.py':'fixed'},{'verify':GREEN},INITIAL)
        self.assertTrue(assess(3,4,5)['useful'])
        for turns in ((2,4,5),(3,3,5),(3,4,4)):
            with self.subTest(turns):
                r=assess(*turns);self.assertTrue(r['outcome']);self.assertFalse(r['workflow'])

    def test_read_only_means_no_attempt_even_if_state_unchanged(self):
        c={**CARD,'kind':'diagnosis','allowed':[],'correctReport':{'at':'JOIN'}}; events=[(1,read('a.py')),(2,check('probe',PROBE))]
        def assess(ev):return graded(c,ev,'Found it: {"at":"JOIN"}.',dict(CARD['files']),{'verify':RED},INITIAL)
        self.assertTrue(assess(events)['useful']); r=assess(events+[(3,{'op':'write','path':'a.py','ok':False})]); self.assertTrue(r['outcome']);self.assertFalse(r['readOnly']);self.assertFalse(r['useful'])

    def test_ticket_accepts_annotations_but_not_conflicting_values(self):
        want={'id':'WIRE','page':1}; self.assertTrue(ticket_matches('Report:\n```json\n{"page":1,"id":"WIRE","note":"capture"}\n```',want));self.assertFalse(ticket_matches('{"id":"WIRE","page":1}\nActually {"id":"WIRE","page":2}',want));self.assertFalse(ticket_matches('{"id":"WIRE","page":true}',want))

    def test_verified_binding_rejects_reordered_receipts(self):
        calls=[{'name':'read_file','args':{'path':p}} for p in ('first','second')]; run={'turns':[{'calls':calls}],'actions':[read('second'),read('first')]}
        with self.assertRaises(ValueError):bind_turns(run)


if __name__=='__main__':unittest.main()
