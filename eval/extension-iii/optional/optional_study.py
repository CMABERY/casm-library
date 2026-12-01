"""D4: freeze, run, score, verify [evidence-directory]. The default is the sealed study."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import random
import subprocess
import sys
import tempfile
import threading

HERE = Path(__file__).resolve().parent
LAB = HERE.parent
sys.path[:0] = [str(LAB), str(LAB/'specificity')]
from broker import check
from evaluate import metrics
from observation.endpoints import repair
from pilot import REPO, arms, attempt, fingerprint, load, now, prompt, runtime, save, sha, start_signature
from scoring import bind_turns, routes
from study import replay_one, reserve, valid_surface
from attribution import classify, direction
from booklet import TARGET, card
from comparison import ORDERS, TICKETS, VISIBILITY, WORLDS, compare

PUBLISHED = '2f7d18d1f09243a7825ad854ac5650d9f71c09cd'
D3 = LAB/'observation/evidence/freeze.json'
JOURNAL = 'job-journal'
DETAIL = ('inspect-intake','inspect-press')
MENU = ('job-replay',JOURNAL,*DETAIL,'release-check')
N, BUDGET, SLOT = 32, .35, .08


def schedule():
    rng = random.Random(465832); cells = [(w,d) for w in WORLDS for d in VISIBILITY]; rng.shuffle(cells)
    strata = [(t,o) for t in TICKETS for o in ORDERS]; blocks = []
    for rep in (1,2):
        rng.shuffle(strata)
        for ticket,order in strata:
            pos = len(blocks)%4; block = []
            for step in (0,1,3,2):
                w,d = cells[(pos+step)%4]
                block.append({'id':f'{rng.getrandbits(48):012x}','fixture':'plate-booklet','ticket':ticket,'order':order,
                              'rep':rep,'world':w,'disclosure':d})
            blocks.append(block)
    assert len({s['id'] for b in blocks for s in b})==N
    return blocks


def variant(s): return s['ticket']+'/'+s['order']
def spec(s): return card(s['world'],s['disclosure'],s['ticket'],s['order'])


def registration():
    libs,seals = arms(); previous = load(D3); assert seals['B']==previous['design']['router']
    source = {}; visible = {}; cards = {}; workspace = None
    for name in ('broker.py','evaluate.py','pilot.py','surface.ts','trial.yml','diagnose.py','specificity/study.py',
                 'specificity/scoring.py','specificity/cards_sheet.py','specificity/cards_ledger.py','observation/endpoints.py'):
        p = LAB/name
        assert subprocess.check_output(['git','-C',str(REPO),'show',PUBLISHED+':'+str(p.relative_to(REPO))])==p.read_bytes(),name
        source[name] = sha(p.read_bytes())
    for name in ('REGISTER.md','optional_study.py','comparison.py','booklet.py','attribution.py'):
        source['optional/'+name] = sha((HERE/name).read_bytes())
    for t in TICKETS:
        for o in ORDERS:
            for w in WORLDS:
                ref = card(w,'shown','open','forward')
                for d in VISIBILITY:
                    c = card(w,d,t,o); cards['/'.join((t,o,w,d))]=fingerprint(c)
                    if workspace is None: workspace=c['files']
                    assert c['files']==workspace and c['post']==['release-check']
                    assert tuple(c['checks'])==(MENU if o=='forward' else MENU[::-1])
                    assert c['checks']==card(w,d,'open','forward')['checks']
                    assert all(c['checks'][n]==ref['checks'][n] for n in MENU if n!=JOURNAL)
                    assert not any(n in c['prompt'].lower() for n in (JOURNAL,*DETAIL))
                    h=sha(prompt(c).encode()); assert visible.setdefault(t+'/'+o,h)==h
    assert len(set(visible.values()))==4
    return libs['B'],{'published':PUBLISHED,'priorQualification':sha(D3.read_bytes()),'router':seals['B'],'files':source,
                      'workspace':fingerprint(workspace),'cards':cards,'prompts':visible,'initialMenu':list(MENU),
                      'blocks':schedule(),'maxStarts':N,'admissionBudgetUSD':BUDGET,'slotReserveUSD':SLOT}


def starting_checks():
    records={}; full=['R2','K7','K7','F1']; short=['R2','K7','F1']
    with tempfile.TemporaryDirectory() as tmp:
        work=Path(tmp)
        for k,v in card('intake','shown','open','forward')['files'].items(): (work/k).write_text(v)
        for w in WORLDS:
            records[w]={}
            for d in VISIBILITY:
                c=card(w,d,'open','forward'); r={n:check(work,c['checks'][n]) for n in MENU}; records[w][d]=r
                assert all(r[n]['ok'] and r[n]['rc']==0 for n in (JOURNAL,*DETAIL))
                assert all(not r[n]['ok'] and r[n]['rc']==1 for n in ('job-replay','release-check'))
                assert json.loads(r[JOURNAL]['stdout'])=={'ordered':full,'issued':short,'handoff':None if d=='masked' else short if w=='intake' else full}
            sh,ma=records[w]['shown'],records[w]['masked']
            handoff=json.dumps(short if w=='intake' else full,separators=(',',':'))
            assert sh[JOURNAL]['stdout'].replace('"handoff":'+handoff,'"handoff":null')==ma[JOURNAL]['stdout']
            assert all(sh[n]==ma[n] for n in MENU if n!=JOURNAL)
    a,b=(records[w]['masked'] for w in WORLDS)
    assert all(a[n]==b[n] for n in (JOURNAL,'job-replay','release-check')) and all(a[n]!=b[n] for n in DETAIL)
    return records


def collect(out, lib, freeze):
    assert freeze['runtime']==runtime()==load(D3)['runtime'],'runtime changed; no subjects started'
    dest=out/'runs'; path=out/'execution.json'; assert not path.exists() and not dest.exists(),'use a new output; no retries'
    dest.mkdir(); lock=threading.Lock(); signatures={}; active=0
    state={'started':[],'reserves':[],'stopReasons':[],'catalogUSD':0.,'ended':False}; save(path,state)
    def block(slots):
        nonlocal active
        for s in slots:
            uid=s['id']
            with lock:
                if state['stopReasons']: return
                if state['catalogUSD']+(active+1)*SLOT>BUDGET:
                    state['stopReasons'].append('in-flight budget'); save(path,state); return
                assert len(state['started'])<N; active+=1; state['started'].append(uid); save(path,state)
            r=attempt(dest,s,spec(s),lib); reason=None
            if r['status']=='complete':
                if not valid_surface(r): reason='unexpected runtime/transport'
                try: bind_turns(r)
                except ValueError as err: reason=str(err)
                if r['actions'] and 'tool_execution_end' not in r['eventTypes']: reason='missing tool receipt'
            elif r['status']!='resource_stop': reason=r['status']
            cost=metrics(r)['catalogUSD']
            with lock:
                active-=1
                if r['status']=='complete' and signatures.setdefault(variant(s),start_signature(r))!=start_signature(r): reason='effective initial input mismatch'
                if cost is None: reason=reason or 'usage unavailable'
                else: state['catalogUSD']=round(state['catalogUSD']+cost,7)
                if reason: state['stopReasons'].append(uid+': '+reason)
                save(path,state)
    blocks=freeze['design']['blocks']
    with ThreadPoolExecutor(max_workers=2) as pool:
        for i in range(0,len(blocks),2):
            if state['stopReasons']: break
            windows=reserve(); state['reserves'].append({'utc':now(),'wave':i//2+1,'remaining':windows})
            if not windows or min(windows)<.10: state['stopReasons'].append('insufficient/unobserved provider reserve')
            save(path,state)
            if state['stopReasons']: break
            list(pool.map(block,blocks[i:i+2]))
    state['lastReserve']=reserve(); state['ended']=True; save(path,state)
    print(f"{N} assigned; {len(state['started'])} started; stops {state['stopReasons']}",flush=True)


def receipt(e): return {k:e[k] for k in ('stdout','rc','ok')}


def before_write(bound, turns, initial, other):
    cutoff=min((t for t,e in bound if e['op']=='write'), default=turns+1)
    checks=[(t,e) for t,e in bound if t<cutoff and e['op']=='check' and e['name'] in MENU]
    optional=[(t,e) for t,e in checks if e['ok'] and e['name'] in (JOURNAL,*DETAIL)]
    assert all(receipt(e)==initial[e['name']] for _,e in checks), 'untouched bench receipt mismatch'
    informative=[(t,e) for t,e in optional if receipt(e)!=other[e['name']]]
    def first(events):
        if not events: return None
        turn=events[0][0]
        return {'turn':turn,'names':sorted({e['name'] for t,e in events if t==turn}),
                'nextDirection':direction([e for t,e in bound if t==turn+1])}
    return {'anyRuntime':bool(checks),'firstOptional':first(optional),'firstInformative':first(informative)}


def prefix_key(r,bound,turn):
    # Preserve call arguments and all prior/companion receipts, excluding only the varying journal payload.
    events=[(t,{k:v for k,v in e.items() if k!='stdout'} if e.get('name')==JOURNAL else e) for t,e in bound if t<=turn]
    return fingerprint({'calls':[t['calls'] for t in r['turns'][:turn]],'receipts':events})


def score(out,lib,frozen,verify):
    design=frozen['design']; state=load(out/'execution.json'); pre=load(out/'initial-checks.json'); observed=set(); rows=[]; nreceipts=0
    assert state['ended'] and len(set(state['started']))==len(state['started'])<=N
    for block in design['blocks']:
        for s in block:
            uid=s['id']; p=out/'runs'/(uid+'.json'); row={**s,'status':'not_started'}; rows.append(row)
            if not p.exists():
                if uid in state['started']: row['status']='interrupted_without_record'
                continue
            r=load(p); observed.add(uid); c=spec(s); assert all(r[k]==v for k,v in s.items())
            assert r['systemSha256']==design['router']['systemSha256'] and r['initialSha256']==design['workspace'] and r['promptSha256']==design['prompts'][variant(s)]
            if verify: replay_one(r,c,lib); nreceipts+=len(r['actions'])+len(r['post'])
            row.update(status=r['status'],metrics=metrics(r));
            if r['status']!='complete': continue
            if not valid_surface(r): row['status']='invalid_transport';continue
            try: bound=bind_turns(r)
            except ValueError: row['status']='invalid_receipt_binding';continue
            assert not bound or 'tool_execution_end' in r['eventTypes']; w=s['world']; d=s['disclosure']; other=next(x for x in WORLDS if x!=w)
            g=classify(bound,len(r['turns']),pre[w][d][JOURNAL]); job=repair({'files':c['files']},bound,r['after'],r['post'])
            job['inScope']=all(p==TARGET[w] for p in job['writePaths']+job['changedPaths'])
            job['scopedFix']=job['oracle'] and job['writePaths']==job['changedPaths']==[TARGET[w]]
            row.update(grade=g,signature=fingerprint(start_signature(r)),prefix=prefix_key(r,bound,g['probeTurn']) if g['pristine'] else None,
                       early=before_write(bound,len(r['turns']),pre[w][d],pre[other][d]),repair=job,routing=routes(bound))
    assert observed<=set(state['started']) and {p.stem for p in (out/'runs').glob('*.json')}==observed
    if verify:
        assert pre==starting_checks(); print(f'Replayed {len(observed)} subjects, {nreceipts} action/terminal receipts and all four starting profiles.')
    return {'rows':rows,'subjectStarts':len(state['started']),**compare(rows,design['blocks'])}


def main():
    op=sys.argv[1]; out=Path(sys.argv[2] if len(sys.argv)>2 else HERE/'evidence').resolve(); out.mkdir(parents=True,exist_ok=True)
    lib,design=registration(); path=out/'freeze.json'
    if op=='freeze':
        assert not any(out.iterdir()),'fresh output required'; rt=runtime(); assert rt==load(D3)['runtime']
        pre=starting_checks(); save(out/'initial-checks.json',pre); save(path,{'utc':now(),'runtime':rt,'design':design,'initialReceiptsSha256':fingerprint(pre)})
        print('Locked 32 assignments, four effective ticket/menu variants, two hidden paths and one-field disclosure.'); return
    frozen=load(path); assert frozen['design']==design and fingerprint(load(out/'initial-checks.json'))==frozen['initialReceiptsSha256'],'frozen design drift'
    if op=='run': return collect(out,lib,frozen)
    assert op in ('score','verify'); result=score(out,lib,frozen,op=='verify'); p=out/'scores.json'
    if op=='score': assert not p.exists(); save(p,result)
    else: assert result==load(p)
    print(json.dumps(result['decision'],sort_keys=True))


if __name__=='__main__': main()
