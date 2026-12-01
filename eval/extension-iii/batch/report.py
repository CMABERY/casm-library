"""Summarize sealed D5 scores (offline)."""
from collections import Counter
import json
from pathlib import Path
from statistics import median
import sys

from paired import relative


def report(results):
    rows=results['rows']; ok=[r for r in rows if r['status']=='complete']; d=results['decision']
    print('Assigned / started / dispositions:',len(rows),results['subjectStarts'],d['statuses'])
    print('Complete matched pairs / blocks / jointly exposed pairs:',d['matchedPairs'],d['matchedBlocks'],d['exposedPairs'])
    for v in ('shown','masked'):
        data=[r for r in ok if r['disclosure']==v]; exposed=[r for r in data if r['batch']['eligible']]
        print('\n',v,'completed / assigned:',len(data),'/',sum(r['disclosure']==v for r in rows))
        print('Acquisition:',dict(Counter(r['batch']['why'] for r in data)), '; distinct optional checks in eligible batch:',dict(Counter(r['batch']['batchSize'] for r in exposed)))
        print('Observed next actions:',dict(Counter(relative(r['batch'],r['world']) for r in data)))
        for w in ('locator','raster'):
            group=[r for r in data if r['world']==w]; print(w,'next',dict(Counter(r['batch']['action'] for r in group)), 'scoped repairs',sum(r['repair']['scopedFix'] for r in group),'/',len(group))
        print('First literal calls:',dict(Counter((c.get('name') or c.get('path')) if (c:=r['batch']['firstCall']) else 'none' for r in exposed)))
        print('Independent oracle / scoped repair / out of scope / subject verified on later turn:',sum(r['repair']['oracle'] for r in data),sum(r['repair']['scopedFix'] for r in data),sum(not r['repair']['inScope'] for r in data),sum(r['repair']['fresh'] for r in data))
        print('Loaded Tier-2 bodies:',dict(Counter(x for r in data for x in r['route']['bodies'])))
        stats=[r['metrics'] for r in rows if r['disclosure']==v and 'metrics' in r]
        print('Usage among',len(stats),'starts')
        for k in ('elapsedSec','turns','tools','output','totalTokens','catalogUSD'):
            xs=[s[k] for s in stats if s[k] is not None]; print(k,'total',round(sum(xs),7),'median',round(median(xs),7) if xs else None)
    pairs=[p for p in results['pairs'] if p['matched']]
    print('\nSubsets: pairs / changed full category / toward active / away / neither')
    for key in ('matched','bothExposed','sameBatch','samePrefix','sameTextPrefix'):
        group=[p for p in pairs if p[key]]; w=sum(p['toward'] for p in group); l=sum(p['away'] for p in group)
        print(key,len(group),sum(p['actionChanged'] for p in group),w,l,len(group)-w-l)
    print('Masked → shown transitions:',dict(Counter((p['masked'],p['shown']) for p in pairs)))
    for b in results['blocks']:print(b['ticket'],b['order'],b['rep'],'block matched',b['matched'],'switch shown/masked',b['shown'],b['masked'])
    print('Prespecified gates:',d['gates']); print('Exact randomization:',d['omnibus'] if d['omnibus'] else 'not estimated on incomplete assignment'); print('Local effect supported:',d['localDisclosureEffectSupported'])


if __name__=='__main__':
    out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent/'evidence'
    report(json.loads((out/'scores.json').read_text()))
