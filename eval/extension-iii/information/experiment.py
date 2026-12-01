"""D6: python3 -B experiment.py freeze|run|score|verify [evidence-directory] [public-freeze-seed]."""
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import json
from pathlib import Path
import random
import secrets
import subprocess
import sys

HERE=Path(__file__).resolve().parent
LAB=HERE.parent
sys.path[:0]=[str(LAB),str(LAB/'specificity')]
from evaluate import metrics
from observation.endpoints import repair
from pilot import REPO, arms, attempt, fingerprint, load, now, prompt, runtime, save, sha, start_signature
from scoring import bind_turns, routes
from study import replay_one, reserve, valid_surface
from detail_audit import audit
from measure import LAYOUTS, ORDERS, READINGS, TICKETS, WORLDS, analysis, grade, relative
from scene_source import MENU, TARGET, card

PREVIOUS='8b16d7e436064274a9dac23c62b9d14a26d01b1d'
D5=LAB/'batch/evidence/freeze.json'
N, CAP, SLOT=32, .35, .08


def schedule(seed):
    rng=random.Random(seed); strata=list(product(TICKETS,ORDERS)); ab_first=set(rng.sample(strata,2)); blocks=[]
    for rep in (1,2):
        rng.shuffle(strata)
        for t,o in strata:
            layout='AB' if ((t,o) in ab_first)==(rep==1) else 'CD'
            worlds=list(WORLDS);rng.shuffle(worlds);first={w:rng.getrandbits(1) for w in worlds}
            blocks.append([{'id':f'{rng.getrandbits(48):012x}','fixture':'lighting-console','rep':rep,'position':i,
                            'ticket':t,'order':o,'layout':layout,'world':w,'reading':READINGS[first[w]^i]}
                           for i in (0,1) for w in worlds])
    slots=[s for b in blocks for s in b]; assert len({s['id'] for s in slots})==N
    assert all(v==8 for v in Counter((s['reading'],s['layout']) for s in slots).values())
    assert all({s['layout'] for s in slots if (s['ticket'],s['order'])==(t,o)}==set(LAYOUTS) for t,o in strata)
    return blocks


def spec(s): return card(s['world'],s['reading'],s['ticket'],s['order'],s['layout'])
def variant(s): return '/'.join(s[k] for k in ('ticket','order','layout'))


def design(seed):
    assert D5.read_bytes()==subprocess.check_output(['git','-C',str(REPO),'show',PREVIOUS+':'+str(D5.relative_to(REPO))])
    base=load(D5)['design']; libs,seals=arms(); assert seals['B']==base['router']
    locks={k:v for k,v in base['files'].items() if not k.startswith('batch/') or k in ('batch/batch_endpoint.py','batch/paired.py')}
    for k,v in locks.items(): assert sha((LAB/k).read_bytes())==v,k
    for k in ('REGISTER.md','scene_source.py','detail_audit.py','measure.py','experiment.py'):
        locks['information/'+k]=sha((HERE/k).read_bytes())
    prompts={}; cards={}; workspace=None
    for t,o,l,w,a in product(TICKETS,ORDERS,LAYOUTS,WORLDS,READINGS):
        c=card(w,a,t,o,l); native=tuple(MENU); assert tuple(c['checks'])==(native if o=='forward' else native[::-1]); assert c['post']==['release-check']
        if workspace is None: workspace=c['files']
        assert workspace==c['files'] and c['checks']==card(w,a,'open','forward',l)['checks']
        assert all(c['checks'][n]==card(w,'reference',t,o,l)['checks'][n] for n in (MENU[0],MENU[-1]))
        assert not any(n in c['prompt'].lower() for n in MENU)
        v='/'.join((t,o,l)); h=sha(prompt(c).encode()); assert prompts.setdefault(v,h)==h; cards[v+'/'+w+'/'+a]=fingerprint(c)
    assert len(set(prompts.values()))==8
    return libs['B'],{'published':PREVIOUS,'runtimeProvenance':sha(D5.read_bytes()),'router':seals['B'],'files':locks,'seed':seed,
                      'blocks':schedule(seed),'workspace':fingerprint(workspace),'cards':cards,'prompts':prompts,
                      'maxStarts':N,'catalogAdmissionUSD':CAP,'slotReserveUSD':SLOT}


def validate(r,expected):
    if not valid_surface(r): raise ValueError('unmatched subject identity, transport or turn coverage')
    bound=bind_turns(r)
    if bound and 'tool_execution_end' not in r['eventTypes']: raise ValueError('missing broker completion')
    return bound,grade(bound,len(r['turns']),expected)


def initial_for(pre,s): return pre[s['layout']][s['world']][s['reading']]


def run(out,lib,frozen,pre):
    assert runtime()==frozen['runtime']==load(D5)['runtime'],'pinned runtime drift'
    dest=out/'runs'; ledger=out/'execution.json'; assert not dest.exists() and not ledger.exists(),'new evidence directory required'
    dest.mkdir(); state={'started':[],'reserve':[],'stopReasons':[],'catalogUSD':0.,'ended':False}; save(ledger,state)
    signatures={}
    with ThreadPoolExecutor(max_workers=2) as pool:
        for i,block in enumerate(frozen['design']['blocks']):
            if state['stopReasons']: break
            windows=reserve(); state['reserve'].append({'block':i+1,'utc':now(),'remaining':windows})
            if not windows or min(windows)<.10: state['stopReasons'].append('provider reserve insufficient or unavailable')
            save(ledger,state)
            for wave in (block[:2],block[2:]):
                if state['stopReasons']: break
                if state['catalogUSD']+SLOT*len(wave)>CAP:
                    state['stopReasons'].append('in-flight budget'); save(ledger,state); break
                assert len(state['started'])+len(wave)<=N
                state['started'].extend(s['id'] for s in wave); save(ledger,state)
                futures=[pool.submit(attempt,dest,s,spec(s),lib) for s in wave]
                for s,f in zip(wave,futures,strict=True):
                    r=f.result(); reasons=[]
                    if r['status']=='complete':
                        try: validate(r,initial_for(pre,s))
                        except ValueError as err: reasons.append(str(err))
                        sig=start_signature(r)
                        if signatures.setdefault(variant(s),sig)!=sig: reasons.append('unmatched effective inputs')
                    elif r['status']!='resource_stop': reasons.append(r['status'])
                    cost=metrics(r)['catalogUSD']
                    if cost is None: reasons.append('usage unavailable')
                    else: state['catalogUSD']=round(state['catalogUSD']+cost,7)
                    state['stopReasons'].extend(s['id']+': '+e for e in reasons); save(ledger,state)
    state['lastReserve']=reserve();state['ended']=True;save(ledger,state)
    print(f"Assigned {N}; started {len(state['started'])}; stops: {state['stopReasons']}",flush=True)


def prefix_keys(r,bound,g,reference):
    if not g['eligible']: return None,None
    t=g['batchTurn']; events=[]
    for i,e in bound:
        if i>t: break
        if e['op']=='check' and e['name'] in MENU[1:-1]: e={**e,**reference[e['name']]}
        events.append((i,e))
    ts=r['turns'][:t]; key=fingerprint({'calls':[v['calls'] for v in ts],'receipts':events})
    return key,fingerprint([key,[v['text'] for v in ts]])


def audit_enrollment(rows,blocks,ledger):
    ids=[s['id'] for b in blocks for s in b]; started=ledger['started']
    assert started==ids[:len(started)] and len(started)%2==0, 'unregistered enrollment or partial wave'
    by_id={r['id']:r for r in rows}
    reserve_log=ledger['reserve']; assert [q['block'] for q in reserve_log]==list(range(1,len(reserve_log)+1))
    usd=0.
    for i in range(0,len(started),2):
        q=reserve_log[i//4]['remaining']; assert q and min(q)>=.10 and usd+2*SLOT<=CAP
        for uid in started[i:i+2]:
            r=by_id[uid]; cost=r.get('metrics',{}).get('catalogUSD')
            if cost is not None: usd=round(usd+cost,7)
            if cost is None or r['status'] not in ('complete','resource_stop'):
                assert i+2==len(started) and ledger['stopReasons'], 'admission after stop'
    assert usd==ledger['catalogUSD'] and (len(started)==N or ledger['stopReasons'])


def score(out,lib,frozen,pre,verify):
    d=frozen['design']; ledger=load(out/'execution.json'); starts=set(ledger['started']); seen=set();rows=[]; n=0
    assert ledger['ended'] and len(starts)==len(ledger['started'])<=N
    for block in d['blocks']:
        for s in block:
            uid=s['id']; path=out/'runs'/(uid+'.json'); row={**s,'status':'not_started'};rows.append(row)
            if not path.exists():
                if uid in starts: row['status']='interrupted_without_record'
                continue
            r=load(path);seen.add(uid);c=spec(s); w=s['world']; assert all(r[k]==v for k,v in s.items())
            assert r['systemSha256']==d['router']['systemSha256'] and r['initialSha256']==d['workspace'] and r['promptSha256']==d['prompts'][variant(s)]
            if verify: replay_one(r,c,lib); n+=len(r['actions'])+len(r['post'])
            row.update(status=r['status'],metrics=metrics(r))
            if r['status']!='complete': continue
            try: bound,g=validate(r,initial_for(pre,s))
            except ValueError as err: row.update(status='invalid_measurement',reason=str(err));continue
            prefix,txt=prefix_keys(r,bound,g,pre[s['layout']][w]['reference']);job=repair({'files':c['files']},bound,r['after'],r['post'])
            job['inScope']=all(p==TARGET[w] for p in job['writePaths']+job['changedPaths'])
            job['scopedFix']=job['oracle'] and job['writePaths']==job['changedPaths']==[TARGET[w]]
            row.update(batch=g,signature=fingerprint(start_signature(r)),prefix=prefix,textPrefix=txt,repair=job,route=routes(bound))
            row['relativeAction']=relative(row)
    assert seen<=starts and {p.stem for p in (out/'runs').glob('*.json')}==seen
    audit_enrollment(rows,d['blocks'],ledger)
    if verify:
        current,proof=audit(); assert current==pre and proof==load(out/'metrology.json')
        print(f'Replayed {len(seen)} subjects and {n} broker/terminal receipts; reproduced independent reference and metrology gates.')
    return {'rows':rows,'subjectStarts':len(starts),**analysis(rows,d['blocks'])}


def main():
    op=sys.argv[1];out=Path(sys.argv[2] if len(sys.argv)>2 else HERE/'evidence').resolve();out.mkdir(parents=True,exist_ok=True)
    lock=out/'freeze.json'; bench=out/'initial-checks.json'; meter=out/'metrology.json'
    if op=='freeze':
        assert not any(out.iterdir()),'choose a fresh directory';seed=int(sys.argv[3]) if len(sys.argv)>3 else secrets.randbits(63)
        _,d=design(seed);rt=runtime();assert rt==load(D5)['runtime'];pre,proof=audit()
        save(bench,pre);save(meter,proof);save(lock,{'utc':now(),'design':d,'runtime':rt,'bench':fingerprint(pre),'metrology':fingerprint(proof)})
        print(f'Frozen 32 subjects, 16 independent pair flips, seed {seed}; detail and truth gates passed.');return
    f=load(lock);lib,d=design(f['design']['seed']);pre=load(bench);assert f['design']==d and f['bench']==fingerprint(pre) and f['metrology']==fingerprint(load(meter)),'frozen design drift'
    if op=='run':return run(out,lib,f,pre)
    assert op in ('score','verify');result=score(out,lib,f,pre,op=='verify');scores=out/'scores.json'
    if op=='score':assert not scores.exists();save(scores,result)
    else:assert result==load(scores)
    print(json.dumps(result['decision'],sort_keys=True))


if __name__=='__main__':main()
