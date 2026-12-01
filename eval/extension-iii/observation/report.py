"""Read sealed scores. No inference or workspace writes."""
from collections import Counter
import json
from pathlib import Path
from statistics import median
import sys


def show(results):
    rows=results['rows']; valid=[b for b in results['blocks'] if b['valid']]
    print('Assigned/started/statuses:',len(rows),results['subjectStarts'],dict(Counter(r['status'] for r in rows)))
    print('Matched blocks:',len(valid)); included={uid for b in valid for uid in b['ids']}
    print('ticket | hidden fault | receipt | immediate actions | scoped green | fresh green')
    for t in ('open','suspect'):
        for w in ('reader','player'):
            for v in ('shown','masked'):
                group=[r for r in rows if (r['ticket'],r['world'],r['disclosure'])==(t,w,v) and r['id'] in included]
                actions=Counter(r['choice']['immediate'] for r in group)
                print(t,w,v,dict(actions),sum(r['repair']['scopedFix'] for r in group),sum(r['repair']['fresh'] for r in group),sep=' | ')
    print('\nblock | shown switch | masked switch | fixed reader: masked→shown | fixed player: masked→shown')
    for b in results['blocks']:
        if not b['valid']:
            print(b['ticket'],b['rep'],'incomplete',b['reasons']);continue
        moves=[b['withinWorld'][w]['masked']+'→'+b['withinWorld'][w]['shown'] for w in ('reader','player')]
        print(f"{b['ticket']}:{b['rep']}",b['shown'],b['masked'],*moves,sep=' | ')
    changes=[x for b in valid for x in b['withinWorld'].values()]
    print('Within the same fault, masked vs shown (changed / toward correct / away):',*[sum(x[k] for x in changes) for k in ('changed','toward','away')])
    for v in ('shown','masked'):
        group=[r for r in rows if r['disclosure']==v and r['id'] in included]
        print(v,'clean / immediate correct / scoped fixes / writes on both adapters:',sum(r['choice']['cleanOpening'] for r in group),sum(r['immediateCorrect'] for r in group),sum(r['repair']['scopedFix'] for r in group),sum(len(r['repair']['writePaths'])>1 for r in group))
        ms=[r['metrics'] for r in rows if r['disclosure']==v and 'metrics' in r]
        for k in ('elapsedSec','turns','tools','input','output','cacheRead','cacheWrite','totalTokens','catalogUSD'):
            xs=[m[k] for m in ms if m[k] is not None]; print(k,'sum',round(sum(xs),7),'median',round(median(xs),7) if xs else None,'n',len(xs))
    print('Registered decision:',json.dumps(results['decision'],sort_keys=True))


if __name__=='__main__':
    root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent/'evidence'
    show(json.loads((root/'scores.json').read_text()))
