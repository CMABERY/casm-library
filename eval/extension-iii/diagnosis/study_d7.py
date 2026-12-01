"""D7: python3 -B study_d7.py freeze|run|score|verify [evidence-directory] [public-seed]."""
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import json
from pathlib import Path
import secrets
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LAB = HERE.parent
sys.path[:0] = [str(LAB), str(LAB/'specificity'), str(LAB/'information')]
from information import experiment as d6
from evaluate import metrics
from pilot import REPO, arms, attempt, fingerprint, load, now, prompt, runtime, save, sha, start_signature
from scoring import bind_turns, routes
from study import replay_one, reserve, valid_surface
from finding import assess
from paired_findings import PANELS, SITES, compare
from plot_bench import MENU, audit, card

PREVIOUS = '97bb08542b08b87e6cb552e01bbb4f41682bb9fc'
PRE = LAB/'information/evidence/freeze.json'
N, CAP, SLOT = d6.N, d6.CAP, d6.SLOT


def schedule(seed):
    sites = dict(zip(d6.WORLDS, SITES, strict=True))
    layouts = dict(zip(d6.LAYOUTS, ('P', 'Q'), strict=True))
    return [[{**s, 'fixture':'plot-stroke', 'world':sites[s['world']], 'layout':layouts[s['layout']]} for s in b]
            for b in d6.schedule(seed)]


def spec(s): return card(s['world'], s['reading'], s['ticket'], s['order'], s['layout'])


def design(seed):
    assert PRE.read_bytes() == subprocess.check_output(['git','-C',str(REPO),'show',PREVIOUS+':'+str(PRE.relative_to(REPO))])
    old = load(PRE)['design']; libs, seals = arms(); assert seals['B'] == old['router']
    locks = dict(old['files'])
    for name, digest in locks.items(): assert sha((LAB/name).read_bytes()) == digest, name
    for name in ('REGISTER.md','plot_bench.py','finding.py','paired_findings.py','study_d7.py'):
        locks['diagnosis/'+name] = sha((HERE/name).read_bytes())
    cards, prompts, roots = {}, {}, {}
    for w,p,t,o,l in product(SITES,PANELS,d6.TICKETS,d6.ORDERS,('P','Q')):
        c = card(w,p,t,o,l); v = '/'.join((t,o,l)); key = '/'.join((v,w,p))
        assert tuple(c['checks']) == (tuple(MENU) if o=='forward' else tuple(reversed(MENU)))
        assert c['post'] == ['plot-replay'] and c['checks'] == card(w,p,'open','forward',l)['checks']
        assert c['checks']['plot-replay'] == card(w,'reference',t,o,l)['checks']['plot-replay']
        assert not any(n in c['prompt'] for n in MENU), 'ticket must not dictate which diagnostic to run'
        h = fingerprint(c['files']); assert roots.setdefault(v,h) == h
        h = sha(prompt(c).encode()); assert prompts.setdefault(v,h) == h
        cards[key] = fingerprint(c)
    assert len(set(prompts.values())) >= 4 and len(cards) == N
    return libs['B'], {'previous':PREVIOUS, 'previousFreeze':sha(PRE.read_bytes()), 'router':seals['B'], 'files':locks,
                       'blocks':schedule(seed), 'seed':seed, 'cards':cards, 'workspaces':roots, 'prompts':prompts,
                       'maxStarts':N, 'catalogAdmissionUSD':CAP, 'slotReserveUSD':SLOT}


def validate(r, initial):
    if not valid_surface(r): raise ValueError('subject identity, settings or capture mismatch')
    if any(t['stop']=='refusal' for t in r['turns']): raise ValueError('provider-declared refusal')
    events = bind_turns(r)
    if events and 'tool_execution_end' not in r['eventTypes']: raise ValueError('missing completed tool event')
    first_write = min((t for t,e in events if e['op']=='write'), default=len(r['turns'])+1)
    for t,e in events:
        if t < first_write and e['op']=='check' and e['name'] in initial:
            expected = initial[e['name']]
            if any(type(e[k]) is not type(expected[k]) or e[k]!=expected[k] for k in ('ok','rc','stdout')):
                raise ValueError('receipt differs from untouched fixture')
    return events


def collect(out, lib, frozen, pre):
    assert runtime() == frozen['runtime'] == load(PRE)['runtime'], 'runtime drift'
    dest = out/'runs'; journal = out/'execution.json'
    assert not dest.exists() and not journal.exists(), 'never resume or replace enrolled trials'
    dest.mkdir(); state={'started':[], 'reserve':[], 'stopReasons':[], 'catalogUSD':0., 'ended':False}; save(journal,state)
    signatures = {}
    with ThreadPoolExecutor(max_workers=2) as pool:
        for i,block in enumerate(frozen['design']['blocks'],1):
            if state['stopReasons']: break
            windows=reserve(); state['reserve'].append({'block':i,'utc':now(),'remaining':windows})
            if not windows or min(windows)<.10: state['stopReasons'].append('insufficient or unavailable provider quota')
            save(journal,state)
            for wave in (block[:2],block[2:]):
                if state['stopReasons']: break
                if state['catalogUSD'] + SLOT*len(wave)>CAP:
                    state['stopReasons'].append('admission budget'); save(journal,state); break
                assert len(state['started'])+len(wave)<=N
                state['started'].extend(s['id'] for s in wave); save(journal,state)
                fs=[pool.submit(attempt,dest,s,spec(s),lib) for s in wave]
                for s,f in zip(wave,fs,strict=True):
                    try: r=f.result()
                    except (OSError, subprocess.SubprocessError) as err:
                        state['stopReasons'].append(f"{s['id']}: {type(err).__name__} before complete capture; usage unavailable")
                        save(journal,state); continue
                    reasons=[]
                    if r['status']=='complete':
                        try: validate(r,d6.initial_for(pre,s))
                        except ValueError as err: reasons.append(str(err))
                        sig=start_signature(r)
                        if signatures.setdefault(d6.variant(s),sig)!=sig: reasons.append('effective initial inputs differed')
                    elif r['status']!='resource_stop': reasons.append(r['status'])
                    usd=metrics(r)['catalogUSD']
                    if usd is None: reasons.append('missing provider usage')
                    else: state['catalogUSD']=round(state['catalogUSD']+usd,7)
                    state['stopReasons'].extend(s['id']+': '+e for e in reasons); save(journal,state)
    state['ended']=True; state['lastReserve']=reserve(); save(journal,state)
    print(f"{N} assigned; {len(state['started'])} started; stops: {state['stopReasons']}",flush=True)


def score(out,lib,frozen,pre,verify):
    d=frozen['design']; ledger=load(out/'execution.json'); starts=set(ledger['started']); seen=set(); rows=[]; calls=0
    assert ledger['ended'] and len(starts)==len(ledger['started'])<=N
    for b in d['blocks']:
        for s in b:
            uid=s['id']; path=out/'runs'/(uid+'.json'); row={**s,'status':'not_started'}; rows.append(row)
            if not path.exists():
                if uid in starts: row['status']='interrupted_without_record'
                continue
            r=load(path); seen.add(uid); v=d6.variant(s); c=spec(s); initial=d6.initial_for(pre,s)
            assert all(r[k]==val for k,val in s.items())
            assert r['initialSha256']==d['workspaces'][v] and r['promptSha256']==d['prompts'][v] and r['systemSha256']==d['router']['systemSha256']
            if verify: replay_one(r,c,lib); calls+=len(r['actions'])+len(r['post'])
            row.update(status=r['status'],metrics=metrics(r))
            if r['status']!='complete': continue
            try: bound=validate(r,initial)
            except ValueError as err: row.update(status='invalid_measurement',reason=str(err)); continue
            alternatives={w:pre[s['layout']][w][s['reading']] for w in SITES}
            # The assessor does not receive r, s, true world, assignment, or expected finding.
            grade=assess(r['final'],bound,alternatives,unchanged=r['after']==c['files'],
                         still_red=r['post']['plot-replay']==initial['plot-replay'] and not initial['plot-replay']['ok'],final_turn=len(r['turns']))
            row.update(grade=grade,signature=fingerprint(start_signature(r)),route=routes(bound))
    assert seen<=starts and {p.stem for p in (out/'runs').glob('*.json')}==seen
    d6.audit_enrollment(rows,d['blocks'],ledger)
    if verify:
        checks,proof=audit(); assert checks==pre and proof==load(out/'metrology.json')
        print(f'Replayed {len(seen)} subjects, {calls} broker and terminal receipts; reproduced both candidate deployments and meter controls.')
    return {'rows':rows,'started':len(starts),**compare(rows,d['blocks'])}


def main():
    op=sys.argv[1]; out=Path(sys.argv[2] if len(sys.argv)>2 else HERE/'evidence').resolve(); out.mkdir(parents=True,exist_ok=True)
    lock=out/'freeze.json'; bench=out/'initial-checks.json'; meter=out/'metrology.json'
    if op=='freeze':
        assert not any(out.iterdir()), 'choose an empty evidence directory'
        seed=int(sys.argv[3]) if len(sys.argv)>3 else secrets.randbits(63); _,d=design(seed)
        rt=runtime(); assert rt==load(PRE)['runtime']; pre,proof=audit(); save(bench,pre); save(meter,proof)
        save(lock,{'utc':now(),'design':d,'runtime':rt,'bench':fingerprint(pre),'metrology':fingerprint(proof)})
        print(f'Frozen {N} subjects / 16 randomized pairs, seed {seed}; real-readout truth and ambiguity checks passed.'); return
    frozen=load(lock); lib,d=design(frozen['design']['seed']); pre=load(bench)
    assert d==frozen['design'] and frozen['bench']==fingerprint(pre) and frozen['metrology']==fingerprint(load(meter)), 'drift since registration'
    if op=='run': return collect(out,lib,frozen,pre)
    assert op in ('score','verify'); result=score(out,lib,frozen,pre,op=='verify'); scores=out/'scores.json'
    if op=='score': assert not scores.exists(); save(scores,result)
    else: assert result==load(scores)
    print(json.dumps(result['decision'],sort_keys=True))


if __name__=='__main__': main()
