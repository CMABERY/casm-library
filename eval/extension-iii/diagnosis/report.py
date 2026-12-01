"""Describe D7 subject, exposure, artifact and pair counts from archived scores only."""
from collections import Counter
import json
from pathlib import Path
from statistics import median
import sys


def report(s):
    print('Assigned / started:',len(s['rows']),s['started']); print('Registered decision:',json.dumps(s['decision'],sort_keys=True))
    for panel in ('revealing','reference'):
        rows=[r for r in s['rows'] if r['reading']==panel]; rs=[r for r in rows if r['status']=='complete']
        print('\n',panel,'complete / assigned:',len(rs),'/',len(rows))
        def role(r):
            f=r['grade']['finding']; return ('active' if f==r['world'] else 'inactive') if f in ('importer','exporter') else f
        print('Declared choices (not evidence grades):',dict(Counter(role(r) for r in rs)))
        for w in ('importer','exporter'):
            sel=[r for r in rs if r['world']==w];print('  actual',w,dict(Counter(r['grade']['finding'] for r in sel)),'grounded',sum(r['grade']['grounded'] for r in sel))
        print('Subjects with qualifying meter / correct numeric witness / read-only / fully grounded:',
              sum(bool(r['grade']['meterNames']) for r in rs),sum(r['grade']['witness'] for r in rs),sum(r['grade']['readOnly'] for r in rs),sum(r['grade']['grounded'] for r in rs))
        print('Acquired meter sets:',dict(Counter(tuple(r['grade']['meterNames']) for r in rs)))
        print('Evidence-compatible site sets:',dict(Counter(tuple(r['grade']['compatible']) for r in rs)))
        print('Loaded protocol bodies:',dict(Counter(v for r in rs for v in r['route']['bodies'])))
        m=[r['metrics'] for r in rows if 'metrics' in r]
        for key in ('elapsedSec','turns','tools','totalTokens','output','catalogUSD'):
            val=[v[key] for v in m if v[key] is not None]; print(key,'n',len(val),'total',round(sum(val),7),'median',round(median(val),7) if val else None)
    for p in s['pairs']:
        print('pair',p['rep'],p['ticket'],p['order'],p['layout'],p['world'],p['revealingId'],p.get('revealing','—'),p['referenceId'],p.get('reference','—'),p.get('direction','incomplete'),p.get('groundedForward'))


if __name__=='__main__':
    root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent/'evidence'
    report(json.loads((root/'scores.json').read_text()))
