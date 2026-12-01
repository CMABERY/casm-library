"""One preregistered exact test; secondary behaviors never gate the primary verdict."""
from collections import Counter
from math import comb
from statistics import median


FORMS = ('plain', 'cue')
PANELS = ('revealing', 'reference')
SITES = ('decoder', 'renderer')


def compare(rows, blocks):
    indexed = {r['id']: r for r in rows}
    pairs = []
    matched_blocks = 0
    for block in blocks:
        group = {(s['reading'], s['form']): indexed[s['id']] for s in block}
        assert len(group) == 4
        matched_blocks += int(all(r['status'] == 'complete' for r in group.values()) and len({r['signature'] for r in group.values()}) == 1)
        for panel in PANELS:
            p, c = (group[panel, k] for k in FORMS)
            matched = p['status'] == c['status'] == 'complete' and p['signature'] == c['signature']
            pair = {k: p[k] for k in ('rep', 'context', 'world', 'layout', 'order', 'reading')}
            assert all(pair[k] == c[k] for k in pair)
            pair.update(plain=p['id'], cue=c['id'], matched=matched)
            if matched:
                a, b = (r['outcome']['supportedReadOnly'] for r in (p, c))
                pair.update(verdict='both' if a and b else 'plain' if a else 'cue' if b else 'neither')
            pairs.append(pair)
    wins = Counter(pair['verdict'] for pair in pairs if pair['matched'])
    exact = None
    if blocks and matched_blocks == len(blocks) and sum(wins.values()) == 2*len(blocks):
        a,b = wins['plain'],wins['cue']; denom=2**(a+b)
        tail=min(denom, 2*sum(comb(a+b,k) for k in range(min(a,b)+1)))
        exact={'p':tail/denom,'tail':tail,'labelings':denom}
    panels={}
    for form in FORMS:
        panels[form]={}
        for pan in PANELS:
            selected=[r for r in rows if r['form']==form and r['reading']==pan and r['status']=='complete']
            sums=Counter()
            for r in selected:
                g=r['outcome']; mech=r['trace']; sums.update(n=1, supported=g['supportedReadOnly'], correct=g['correctFinding'],
                    compared=g['compared'], contradictory=g['contrast']=='contradictory',
                    undetermined=g['finding']=='undetermined', namedStage=g['finding'] in SITES,
                    readMeter=bool(mech['meterNames']), ticketRead=mech['ticketRead'], readOnly=mech['readOnly'])
            panels[form][pan]=dict(sums)
    direction=None if not exact else ('none_detected' if exact['p']>.05 else 'cue' if wins['cue']>wins['plain'] else 'plain')
    return {'pairs':pairs,'panels':panels,'decision':{'matchedBlocks':matched_blocks,'matchedPairs':sum(wins.values()),
            'verdicts':{k:wins[k] for k in ('cue','plain','both','neither')},'exact':exact,'direction':direction,
            'adoptLocally':direction=='cue' and panels['cue']['revealing']['supported']>=panels['plain']['revealing']['supported'],
            'statuses':dict(Counter(r['status'] for r in rows))}}


def report(result):
    import json
    print('Assigned / started / reviewed twice / disputed:',len(result['rows']),result['started'],result['reviewed'],result['disputed'])
    print('Decision:',json.dumps(result['decision'],sort_keys=True)); print('Outcomes:',json.dumps(result['panels'],sort_keys=True))
    for f in FORMS:
        rs=[r for r in result['rows'] if r['form']==f and r['status']=='complete']; print(f, 'completed', len(rs))
        print('Body reads',dict(Counter(x for r in rs for x in r['route']['bodies'])))
        for k in ('elapsedSec','turns','tools','totalTokens','output','catalogUSD'):
            vals=[r['metrics'][k] for r in rs if r['metrics'][k] is not None]
            if vals:print(k,'total',round(sum(vals),7),'median',median(vals))
    for p in result['pairs']:print(p['world'],p['context'],p['rep'],p['reading'],p['plain'],p['cue'],p.get('verdict','incomplete'))
