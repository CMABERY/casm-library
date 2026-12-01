"""Read sealed D6 data; no subject calls or rescoring."""
from collections import Counter
import json
from pathlib import Path
from statistics import median
import sys


def show(data):
    d=data['decision']; rows=data['rows']; pairs=[p for p in data['pairs'] if p['matched']]
    print('Assigned / started / dispositions:',len(rows),data['subjectStarts'],d['statuses']);print('Matched pairs / four-cell blocks / jointly exposed pairs:',d['matchedPairs'],d['matchedBlocks'],d['exposedPairs'])
    for arm in ('revealing','reference'):
        assigned=[r for r in rows if r['reading']==arm]; rs=[r for r in assigned if r['status']=='complete']; ex=[r for r in rs if r['batch']['eligible']]
        print('\n',arm,'completed / assigned:',len(rs),'/',len(assigned),'eligible:',len(ex));print('Next actions:',dict(Counter(r['relativeAction'] for r in rs)))
        for group in ('world','layout','ticket','order'):
            print('By '+group,dict(Counter((r[group],r['relativeAction']) for r in rs)))
        print('Acquisition:',dict(Counter(r['batch']['why'] for r in rs)), 'first-batch sizes:',dict(Counter(r['batch']['batchSize'] for r in ex)))
        print('First actual next calls:',dict(Counter((c['op'],c.get('name',c.get('path'))) if (c:=r['batch']['firstCall']) else ('none',None) for r in ex)))
        print('Independent oracle / scoped pass / out-of-scope writes / later-turn check:',sum(r['repair']['oracle'] for r in rs),sum(r['repair']['scopedFix'] for r in rs),sum(not r['repair']['inScope'] for r in rs),sum(r['repair']['fresh'] for r in rs))
        print('Loaded protocol bodies:',dict(Counter(p for r in rs for p in r['route']['bodies'])))
        ms=[r['metrics'] for r in assigned if 'metrics' in r]
        for key in ('turns','tools','elapsedSec','output','totalTokens','catalogUSD'):
            obs=[v[key] for v in ms if v[key] is not None];print(key,'n',len(obs),'total',round(sum(obs),7),'median',round(median(obs),7) if obs else None)
    print('\nPairs: n / different next category / toward active / away / target ties')
    for sub in ('matched','bothExposed','sameBatch','samePrefix','sameTextPrefix'):
        ps=[p for p in pairs if p[sub]];toward=sum(p['toward'] for p in ps);away=sum(p['away'] for p in ps)
        print(sub,len(ps),sum(p['actionChanged'] for p in ps),toward,away,len(ps)-toward-away)
    print('Reference → revealing decisions:',dict(Counter((p['reference'],p['revealing']) for p in pairs)))
    by_id={r['id']:r for r in rows}
    print('Scoped repairs (reference, revealing):',dict(Counter((by_id[p['referenceId']]['repair']['scopedFix'],by_id[p['revealingId']]['repair']['scopedFix']) for p in pairs)))
    for b in data['blocks']: print('Block',b['rep'],b['ticket'],b['order'],b['layout'],'matched',b['matched'],'switch revealing/reference',b['revealing'],b['reference'])
    print('Registered gates:',d['gates'],'exact test:',d['omnibus'],'effect supported:',d['localDisclosureEffectSupported'])


if __name__=='__main__':
    out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent/'evidence'
    show(json.loads((out/'scores.json').read_text()))
