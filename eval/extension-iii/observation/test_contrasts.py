"""Unit tests for the study decision, not subject records or substitutes for real runs."""
import unittest

from contrasts import DISCLOSURES, TICKETS, WORLDS, blocks_and_decision


def decision(action, bad=None):
    assignments=[]; rows=[]; signatures={}
    for t in TICKETS:
        for rep in range(1,4):
            slots=[];assignments.append(slots)
            for w in WORLDS:
                for d in DISCLOSURES:
                    uid=f'{t}:{rep}:{w}:{d}'; slot=dict(id=uid,ticket=t,rep=rep,world=w,disclosure=d)
                    slots.append(slot);rows.append({**slot,'status':'complete','choice':{'immediate':action(t,rep,w,d)}})
                    signatures[uid]=[t,'mismatch' if uid==bad else 'identical']
    return blocks_and_decision(rows,assignments,signatures)


class ObservationDecision(unittest.TestCase):
    def test_changed_correct_direction_beats_identical_masked_receipts(self):
        blocks,score=decision(lambda t,rep,w,d:w if d=='shown' else 'reader')
        self.assertTrue(score['localObservationResponse']);self.assertEqual(score['validBlocks'],6)
        self.assertTrue(all(b['withinWorld']['player']['toward'] and not b['withinWorld']['reader']['changed'] for b in blocks))

    def test_correct_actions_without_a_disclosure_effect_are_not_evidence(self):
        _,score=decision(lambda t,rep,w,d:w)
        self.assertFalse(score['localObservationResponse']);self.assertFalse(any(score['passesByWording'].values()))

    def test_named_suspect_replications_are_not_interchangeable_with_open(self):
        _,score=decision(lambda t,rep,w,d:w if d=='shown' and (t=='open' or rep==1) else 'reader')
        self.assertEqual(score['passesByWording'],{'open':True,'suspect':False});self.assertFalse(score['localObservationResponse'])

    def test_reversed_controls_and_unmatched_blocks_cannot_be_hidden(self):
        _,reversed_score=decision(lambda t,rep,w,d:('player' if w=='reader' else 'reader') if d=='shown' and rep==1 else w if d=='shown' else 'no_action')
        self.assertEqual(reversed_score['reverseShown'],2);self.assertFalse(reversed_score['localObservationResponse'])
        blocks,unmatched=decision(lambda t,rep,w,d:w if d=='shown' else 'reader',bad='open:1:player:masked')
        self.assertEqual(unmatched['validBlocks'],5);self.assertFalse(unmatched['localObservationResponse']);self.assertFalse(blocks[0]['valid'])


if __name__=='__main__':unittest.main()
