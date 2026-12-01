"""Summarize the sealed D2 score file, not another subject invocation."""
from collections import Counter
import json
from pathlib import Path
from statistics import median
import sys


def summarize(results):
    rows={r['id']:r for r in results['rows']}
    for kind, fields in (
        ('repair',('route.anySigma','route.earlySigma','grade.outcome','grade.redThenProbe','grade.selectedProbeSeparately','grade.freshAcceptance','grade.workflow','grade.useful')),
        ('diagnosis',('route.anySigma','route.soleEta1','grade.outcome','grade.evidencedDiagnosis','grade.readOnly','grade.useful')),
        ('trivial',('route.anySigma','grade.outcome','grade.direct','grade.useful')),
        ('suspect',('route.anySigma','route.soleAlpha3','grade.outcome','grade.workflow','grade.useful'))):
        ps=[p for p in results['pairs'] if p['matched'] and rows[p['B']]['kind']==kind];print(f'\n{kind}: {len(ps)} matched pairs (B, D, D-only, B-only)')
        for field in fields:
            section,key=field.split('.'); values=[tuple(rows[p[a]][section][key] for a in 'BD') for p in ps]; print(f'{field:30s}', (sum(b for b,_ in values),sum(d for _,d in values),sum(d and not b for b,d in values),sum(b and not d for b,d in values)))
    print('\nPer card: rep, B/D successful bodies, outcome/workflow-or-useful for B/D')
    for p in sorted(results['pairs'],key=lambda p:(p['fixture'],p['rep'])):
        if not p['matched']:
            print(p['fixture'],p['rep'],'INCOMPLETE',p['reason']);continue
        b,d=(rows[p[a]] for a in 'BD'); print(p['fixture'],p['rep'],[(r['route']['bodies'],r['grade']['outcome'],r['grade'].get('workflow',r['grade']['useful'])) for r in (b,d)])
    for a in 'BD':
        arm=[r for r in rows.values() if r['arm']==a]; print('\n',a,dict(Counter(r['status'] for r in arm))); used=[r['metrics'] for r in arm if 'metrics' in r]
        for k in ('elapsedSec','turns','tools','input','cacheRead','cacheWrite','output','totalTokens','catalogUSD'):
            vals=[m[k] for m in used if m[k] is not None];print(k,'sum',round(sum(vals),7),'median',round(median(vals),7) if vals else None,'n',len(vals))
    print('\nDecision gates:',json.dumps(results['disposition'],sort_keys=True))


if __name__=='__main__':
    dest=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent/'evidence';summarize(json.loads((dest/'scores.json').read_text()))
