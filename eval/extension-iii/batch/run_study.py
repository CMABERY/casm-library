"""D5. python3 -B run_study.py freeze|run|score|verify [evidence-directory] [public-freeze-seed]."""
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import json
from pathlib import Path
import random
import secrets
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
LAB = HERE.parent
sys.path[:0] = [str(LAB), str(LAB/'specificity')]
from broker import check
from evaluate import metrics
from observation.endpoints import repair
from pilot import REPO, arms, attempt, fingerprint, load, now, prompt, runtime, save, sha, start_signature
from scoring import bind_turns, routes
from study import replay_one, reserve, valid_surface
from batch_endpoint import classify
from grid_bench import MASK_FIELDS, TARGET, card
from paired import DISCLOSURES, ORDERS, TICKETS, WORLDS, compare

PUBLISHED = 'de610e6c2d317f353b2be4c91641b0d0b0272044'
D4 = LAB/'optional/evidence/freeze.json'
MENU = ('marker-replay','render-record','inspect-locator','inspect-raster','release-check')
N, CAP, SLOT = 32, .35, .08


def schedule(seed):
    rng = random.Random(seed); blocks=[]
    for rep in (1,2):
        strata = list(product(TICKETS,ORDERS)); rng.shuffle(strata)
        for ticket, order in strata:
            worlds = list(WORLDS); rng.shuffle(worlds)
            # Independent pair-label flips, not a constrained global count of first positions.
            first = {w:rng.getrandbits(1) for w in worlds}
            block = [{'id':f'{rng.getrandbits(48):012x}', 'fixture':'floorplan-grid', 'rep':rep,
                      'ticket':ticket, 'order':order, 'world':w, 'position':i,
                      'disclosure':DISCLOSURES[first[w]^i]} for i in (0,1) for w in worlds]
            blocks.append(block)
    assert len({s['id'] for b in blocks for s in b})==N
    return blocks


def spec(s): return card(s['world'],s['disclosure'],s['ticket'],s['order'])
def variant(s): return s['ticket']+'/'+s['order']


def registration(seed):
    assert D4.read_bytes()==subprocess.check_output(['git','-C',str(REPO),'show',PUBLISHED+':'+str(D4.relative_to(REPO))])
    old=load(D4)['design']; libs,seals=arms(); assert old['router']==seals['B']
    locked={k:v for k,v in old['files'].items() if not k.startswith('optional/')}
    for name, digest in locked.items(): assert sha((LAB/name).read_bytes())==digest, name
    for name in ('REGISTER.md','run_study.py','paired.py','grid_bench.py','batch_endpoint.py'):
        locked['batch/'+name]=sha((HERE/name).read_bytes())
    roots=None; prompts={}; cards={}
    for t,o,w,d in product(TICKETS,ORDERS,WORLDS,DISCLOSURES):
        c=card(w,d,t,o); canonical=card(w,d,'open','forward'); cards['/'.join((t,o,w,d))]=fingerprint(c)
        if roots is None: roots=c['files']
        assert roots==c['files'] and c['post']==['release-check']
        assert tuple(c['checks'])==(MENU if o=='forward' else MENU[::-1]) and c['checks']==canonical['checks']
        assert not any(name in c['prompt'].lower() for name in MENU)
        for name in (MENU[0],MENU[-1]): assert c['checks'][name]==card(w,'shown',t,o)['checks'][name]
        h=sha(prompt(c).encode()); assert prompts.setdefault(t+'/'+o,h)==h
    assert len(set(prompts.values()))==4 and set(MASK_FIELDS)==set(MENU[1:-1])
    return libs['B'],{'published':PUBLISHED,'qualifiedRuntimeSource':sha(D4.read_bytes()),'router':seals['B'],'files':locked,
                      'seed':seed,'blocks':schedule(seed),'workspace':fingerprint(roots),'prompts':prompts,'cards':cards,
                      'maskedFields':{n:list(fields) for n,fields in MASK_FIELDS.items()},'maxStarts':N,'capUSD':CAP,'slotUSD':SLOT}


def starting_checks():
    receipts={w:{} for w in WORLDS}
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp)
        for name,text in card('locator','shown','open','forward')['files'].items(): (work/name).write_text(text)
        for w,d in product(WORLDS,DISCLOSURES):
            scripts=card(w,d,'open','forward')['checks']
            r={n:check(work,scripts[n]) for n in MENU}; receipts[w][d]=r
            # Repeat in reverse order on the same workspace: records have no sequence-dependent side effects.
            assert r=={n:check(work,scripts[n]) for n in reversed(MENU)}
            for n in MENU:
                assert (r[n]['ok'],r[n]['rc'])==((True,0) if n in MASK_FIELDS else (False,1))
        for w in WORLDS:
            sh,ma=receipts[w]['shown'],receipts[w]['masked']
            for n in MENU:
                if n not in MASK_FIELDS: assert sh[n]==ma[n]; continue
                fields=json.loads(sh[n]['stdout']); assert all(fields[k] is not None for k in MASK_FIELDS[n])
                fields.update(dict.fromkeys(MASK_FIELDS[n])); projected=json.dumps(fields,separators=(',',':'))+'\n'
                assert {**sh[n],'stdout':projected}==ma[n],n
        a,b=(receipts[w] for w in WORLDS)
        # Per-channel byte equality under masking implies equality of every ordered batch/subset/repetition before editing.
        assert a['masked']==b['masked']
        assert all((a['shown'][n]!=b['shown'][n])==(n in MASK_FIELDS) for n in MENU)
    return receipts


def validate(r, initial):
    if not valid_surface(r): raise ValueError('unmatched subject, transport or turn coverage')
    bound=bind_turns(r)
    if bound and 'tool_execution_end' not in r['eventTypes']: raise ValueError('missing broker completion')
    return bound,classify(bound,len(r['turns']),initial)


def collect(out, lib, frozen, pre):
    assert runtime()==frozen['runtime']==load(D4)['runtime'],'subject runtime drift'
    dest=out/'runs'; journal=out/'execution.json'; assert not dest.exists() and not journal.exists(),'fresh output required; no replacements'
    dest.mkdir(); state={'started':[],'reserve':[],'stopReasons':[],'catalogUSD':0.,'ended':False}; save(journal,state)
    signatures={}
    with ThreadPoolExecutor(max_workers=2) as pool:
        for index,block in enumerate(frozen['design']['blocks']):
            if state['stopReasons']: break
            windows=reserve(); state['reserve'].append({'block':index+1,'utc':now(),'remaining':windows})
            if not windows or min(windows)<.1: state['stopReasons'].append('insufficient/unobserved reserve')
            save(journal,state)
            for wave in (block[:2],block[2:]):
                if state['stopReasons']: break
                if state['catalogUSD']+len(wave)*SLOT>CAP:
                    state['stopReasons'].append('reserved admission budget'); save(journal,state); break
                assert len(state['started'])+len(wave)<=N
                state['started'].extend(s['id'] for s in wave); save(journal,state)
                calls=[pool.submit(attempt,dest,s,spec(s),lib) for s in wave]
                for s,call in zip(wave,calls,strict=True):
                    r=call.result(); reason=None
                    if r['status']=='complete':
                        try: validate(r,pre[s['world']][s['disclosure']])
                        except ValueError as err: reason=str(err)
                        sig=start_signature(r)
                        if signatures.setdefault(variant(s),sig)!=sig: reason='effective initial input mismatch'
                    elif r['status']!='resource_stop': reason=r['status']
                    cost=metrics(r)['catalogUSD']
                    if cost is None: reason=reason or 'missing usage'
                    else: state['catalogUSD']=round(state['catalogUSD']+cost,7)
                    if reason: state['stopReasons'].append(s['id']+': '+reason)
                    save(journal,state)
    state['lastReserve']=reserve(); state['ended']=True; save(journal,state)
    print(f"{N} assigned; {len(state['started'])} started; stops: {state['stopReasons']}",flush=True)


def prefixes(r,bound,g,masked):
    if not g['eligible']: return None,None
    last=g['batchTurn']; events=[]
    for t,e in bound:
        if t>last: break
        if e['op']=='check' and e['name'] in MASK_FIELDS: e={**e,**masked[e['name']]}
        events.append((t,e))
    turns=r['turns'][:last]; key=fingerprint({'calls':[t['calls'] for t in turns],'receipts':events})
    return key,fingerprint([key,[t['text'] for t in turns]])


def score(out,lib,frozen,pre,verify):
    design=frozen['design']; state=load(out/'execution.json'); started=set(state['started']); observed=set(); rows=[]; count=0
    assert state['ended'] and len(started)==len(state['started'])<=N
    for block in design['blocks']:
        for s in block:
            uid=s['id']; path=out/'runs'/(uid+'.json'); row={**s,'status':'not_started'}; rows.append(row)
            if not path.exists():
                if uid in started: row['status']='interrupted_without_record'
                continue
            r=load(path); observed.add(uid); c=spec(s); w=s['world']; d=s['disclosure']; assert all(r[k]==v for k,v in s.items())
            assert r['systemSha256']==design['router']['systemSha256'] and r['initialSha256']==design['workspace'] and r['promptSha256']==design['prompts'][variant(s)]
            if verify: replay_one(r,c,lib); count+=len(r['actions'])+len(r['post'])
            row.update(status=r['status'],metrics=metrics(r))
            if r['status']!='complete': continue
            try: bound,g=validate(r,pre[w][d])
            except ValueError as err:
                row.update(status='invalid_measurement',reason=str(err)); continue
            p,txt=prefixes(r,bound,g,pre[w]['masked']); fix=repair({'files':c['files']},bound,r['after'],r['post'])
            fix['inScope']=all(name==TARGET[w] for name in fix['writePaths']+fix['changedPaths'])
            fix['scopedFix']=fix['oracle'] and fix['writePaths']==fix['changedPaths']==[TARGET[w]]
            row.update(signature=fingerprint(start_signature(r)),batch=g,prefix=p,textPrefix=txt,repair=fix,route=routes(bound))
    assert observed<=started and {p.stem for p in (out/'runs').glob('*.json')}==observed
    if verify:
        assert pre==starting_checks(); print(f'Replayed {len(observed)} subjects and {count} action/terminal receipts; all masked check records match across worlds.')
    return {'rows':rows,'subjectStarts':len(started),**compare(rows,design['blocks'])}


def main():
    op=sys.argv[1]; out=Path(sys.argv[2] if len(sys.argv)>2 else HERE/'evidence').resolve(); out.mkdir(parents=True,exist_ok=True)
    path=out/'freeze.json'; bench=out/'initial-checks.json'
    if op=='freeze':
        assert not any(out.iterdir()),'choose fresh output'
        seed=int(sys.argv[3]) if len(sys.argv)>3 else secrets.randbits(63)
        _,design=registration(seed); rt=runtime(); assert rt==load(D4)['runtime']
        pre=starting_checks(); save(bench,pre); save(path,{'utc':now(),'runtime':rt,'design':design,'initialHash':fingerprint(pre)})
        print(f'Locked {N} slots / 16 independent label flips, public seed {seed}; verified whole-menu opacity.'); return
    f=load(path); lib,design=registration(f['design']['seed']); pre=load(bench)
    assert f['design']==design and f['initialHash']==fingerprint(pre),'registration or bench drift'
    if op=='run': return collect(out,lib,f,pre)
    assert op in ('score','verify'); scores=out/'scores.json'; result=score(out,lib,f,pre,op=='verify')
    if op=='score': assert not scores.exists(); save(scores,result)
    else: assert result==load(scores)
    print(json.dumps(result['decision'],sort_keys=True))


if __name__=='__main__': main()
