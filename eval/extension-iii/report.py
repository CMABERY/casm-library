"""Tabulate the sealed scores; does not see prompts, change grades, or run subjects."""
import collections
import json
from pathlib import Path
from statistics import median
import sys


def main():
    root=Path(sys.argv[1]); scores=json.loads((root/'scores.json').read_text()); rows=scores['rows']; pairs=scores['pairs']
    print('fixture | A / B outcome | A / B useful | B intended sole route | pair outcomes (rep 1; rep 2)')
    def counts(ls,k): return tuple(sum(bool(r.get('grade',{}).get(k)) if k!='useful' else r['useful'] is True for r in ls if r['arm']==a) for a in 'AB')
    for name in ('plan','execute','debug','review','layers','simple','legacy'):
        rs=[r for r in rows if r['fixture']==name]; eligible=[r for r in rs if r['arm']=='B' and 'routes' in r]; print(name,counts(rs,'outcome'),counts(rs,'useful'),[r['targetRoute'] for r in eligible],'; '.join(p['verdict'] for p in pairs if p['fixture']==name),sep=' | ')
    print('Pair dispositions:',dict(collections.Counter(p['verdict'] for p in pairs)))
    for a in 'AB':
        rr=[r for r in rows if r['arm']==a]; print(a,'status',dict(collections.Counter(r['status'] for r in rr))); print('task/behavior/evidence/clean/useful',[sum(r.get('grade',{}).get(k) is True for r in rr) for k in ('outcome','behavior','evidence','clean')]+[sum(r['useful'] is True for r in rr)])
        for k in ('elapsedSec','turns','tools','input','output','cacheRead','cacheWrite','totalTokens','catalogUSD'):
            vals=[r['metrics'][k] for r in rr if r.get('metrics',{}).get(k) is not None]; print(a,k, 'sum',round(sum(vals),6),'median',round(median(vals),6) if vals else None,'n',len(vals))
    for r in rows:print(r['fixture'],r['rep'],r['arm'],r['status'],r.get('routes'),r.get('grade'),r.get('protocolConformance','-'))


if __name__=='__main__':main()
