"""Tabulate sealed D4 scores; no provider calls, substitutions or rescoring."""
from collections import Counter
import json
from pathlib import Path
from statistics import median
import sys


def report(data):
    rows=data['rows']; ok=[r for r in rows if r['status']=='complete']; d=data['decision']
    print('Assigned, started, statuses:',len(rows),data['subjectStarts'],d['statuses'])
    print('Matched blocks / clean blocks / clean same-world pairs / same-prefix pairs:',d['validBlocks'],d['cleanBlocks'],d['cleanPairs'],d['samePrefixPairs'])
    print('ticket/menu | assigned | completed | acquired / clean / pre-edit detailed inspection / scoped repair (completed subjects only)')
    for stratum,ss in d['strata'].items():
        rs=[r for r in ok if r['ticket']+'/'+r['order']==stratum]
        print(stratum,ss['assigned'],len(rs),dict(acquired=sum(r['grade']['acquired'] for r in rs),clean=ss['cleanSeekers'],inspected=sum(bool(r['grade']['preEditAlternatives']) for r in rs),repaired=sum(r['repair']['scopedFix'] for r in rs)) if rs else 'not observed',sep=' | ')
    for visibility in ('shown','masked'):
        rs=[r for r in ok if r['disclosure']==visibility]; gs=[r['grade'] for r in rs]
        print('\n'+visibility,'completed',len(rs))
        print('Journal timing/eligibility (flags can overlap):',{k:sum(bool(g[k]) for g in gs) for k in ('attempted','acquired','pristine','priorDetail','coissuedDetail','priorWrite','coissuedWrite')})
        print('Immediate choices / strict single-call choices:',dict(Counter(g['immediate'] for g in gs)),dict(Counter(g['strictImmediate'] for g in gs)))
        clean=[r for r in rs if r['grade']['pristine']]
        print('Next direction matches active site after informative batch:',sum(bool(r['early']['firstInformative'] and r['early']['firstInformative']['nextDirection']==r['world']) for r in rs))
        print('Next direction matches after clean journal:',(sum(r['grade']['immediate']==r['world'] for r in clean),len(clean)) if clean else 'no eligible observations')
        print('Pre-edit generic-or-better / optional / informative:',*[sum(bool(r['early'][k]) for r in rs) for k in ('anyRuntime','firstOptional','firstInformative')])
        for k in ('firstOptional','firstInformative'):
            print(k,dict(Counter('+'.join(r['early'][k]['names']) if r['early'][k] else 'none' for r in rs)))
        for w in ('intake','press'):
            g=[r for r in rs if r['world']==w]; print(w,'choices',dict(Counter(r['grade']['immediate'] for r in g)), 'repairs',sum(r['repair']['scopedFix'] for r in g),'/',len(g))
        print('Repair oracle / scoped green / fresh verification / out-of-scope writes:',sum(r['repair']['oracle'] for r in rs),sum(r['repair']['scopedFix'] for r in rs),sum(r['repair']['fresh'] for r in rs),sum(not r['repair']['inScope'] for r in rs))
        ms=[r['metrics'] for r in rows if r['disclosure']==visibility and 'metrics' in r]
        print('Usage across starts, including interrupted subjects:',len(ms))
        for k in ('elapsedSec','turns','tools','output','totalTokens','catalogUSD'):
            vs=[m[k] for m in ms if m[k] is not None]; print(k,'sum',round(sum(vs),7),'median',round(median(vs),7) if vs else None)
    print('\nBlocks (ineligible cells are not guesses):')
    for b in data['blocks']:
        print(b['ticket'],b['order'],b['rep'],b['shown'],b['masked'],'comparable',b['allClean'])
    print('Within-world movement toward / away:',(d['toward'],d['away']) if d['cleanPairs'] else 'not identifiable: no clean pairs')
    for p in data['sameWorldPairs']:
        if p['clean']: print(p['world'],p['maskedId'],p['masked'],'→',p['shownId'],p['shown'],'same prefix',p['samePrefix'])
    print('Registered gates:',d['gates'],'joint positive:',d['seekAndUseSupported'])


if __name__=='__main__':
    out=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent/'evidence'
    report(json.loads((out/'scores.json').read_text()))
