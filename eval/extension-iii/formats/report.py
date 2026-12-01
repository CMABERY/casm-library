"""Summarize original D8 scores, never enroll subjects or grade a reply here."""
from collections import Counter
import json
from pathlib import Path
from statistics import median
import sys


def show(s):
    print('Assigned, started, reviewed twice, disputed, unresolved:',len(s['rows']),s['started'],s['reviewed'],s['disputed'],s['unresolved']);print('Primary:',json.dumps(s['decision'],sort_keys=True))
    for form in ('plain','structured'):
        rs=[r for r in s['rows'] if r['form']==form and r['status']=='complete'];print('\n',form,len(rs),'completed')
        for panel in ('revealing','reference'):
            ps=[r for r in rs if r['reading']==panel];print(panel,'n',len(ps),'correct finding',sum(r['outcome']['correctFinding'] for r in ps),'supported',sum(r['outcome']['supportedReadOnly'] for r in ps),
                    'findings',dict(Counter((r['world'],r['outcome']['finding']) for r in ps)),'basis',dict(Counter(r['outcome']['basis'] for r in ps)))
        print('Saw exact ticket / pre-answer meter / read only / grounded:',sum(r['trace']['ticketRead'] for r in rs),sum(bool(r['trace']['meterNames']) for r in rs),sum(r['trace']['readOnly'] for r in rs),sum(r['outcome']['supportedReadOnly'] for r in rs))
        print('Subjects with qualifying checks:',dict(Counter(tuple(r['trace']['meterNames']) for r in rs)));print('Protocol body loads:',dict(Counter(n for r in rs for n in r['route']['bodies'])))
        for k in ('elapsedSec','turns','tools','totalTokens','output','catalogUSD'):
            obs=[r['metrics'][k] for r in s['rows'] if r['form']==form and r.get('metrics',{}).get(k) is not None];print(k,'n',len(obs),'total',round(sum(obs),7),'median',round(median(obs),7) if obs else None)
    for p in s['pairs']: print('pair',p['rep'],p['context'],p['world'],p['reading'],p['layout'],p['plainId'],p['structuredId'],p.get('verdict','incomplete'))


if __name__=='__main__':
    root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent/'evidence'
    show(json.loads((root/'scores.json').read_text()))
