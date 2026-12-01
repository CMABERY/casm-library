"""D3: python3 -B experiment.py freeze|run|score|verify [new evidence directory]."""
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
# The published D2 helpers are standalone scripts, not installed packages.
sys.path[:0] = [str(LAB), str(LAB / 'specificity')]
from broker import check
from evaluate import metrics
from pilot import REPO, arms, attempt, fingerprint, load, now, prompt, runtime, save, sha, start_signature
from scoring import bind_turns
from study import replay_one, reserve, valid_surface
from contrasts import DISCLOSURES, TICKETS, WORLDS, blocks_and_decision
from endpoints import classify, repair
from fixture import TARGET, card

BASELINE = '073fa9e78486cc54fa5cfb546af821af2b94286f'
D2_FREEZE = LAB / 'specificity/evidence/freeze.json'
BUDGET = 0.35
N = 24


def schedule():
    rng = random.Random(37024)
    cells = [(w, d) for w in WORLDS for d in DISCLOSURES]
    rng.shuffle(cells)
    # Williams rows: no cell is always early or late; six blocks cannot fill two full squares.
    orders = ((0,1,3,2), (1,2,0,3), (2,3,1,0), (3,0,2,1))
    blocks = []
    for rep in range(1,4):
        for idx in ((0,1) if rep % 2 else (1,0)):
            block = []
            for pos in orders[(rep - 1 + 2*idx) % 4]:
                world, disclosure = cells[pos]
                block.append({'id': f'{rng.getrandbits(48):012x}', 'fixture': 'audio-clock',
                              'rep': rep, 'ticket': TICKETS[idx], 'world': world, 'disclosure': disclosure})
            blocks.append(block)
    assert len({s['id'] for b in blocks for s in b}) == N
    return blocks


def spec(slot):
    return card(slot['world'], slot['disclosure'], slot['ticket'])


def registration():
    libs, seals = arms()
    sealed = load(D2_FREEZE)
    assert seals['B']['systemSha256'] == sealed['design']['condition']['B']['system']
    source = {}
    for name in ('pilot.py','broker.py','surface.ts','trial.yml','evaluate.py','diagnose.py',
                 'specificity/study.py','specificity/scoring.py','specificity/cards_sheet.py','specificity/cards_ledger.py'):
        p = LAB/name
        old = subprocess.check_output(['git','-C',str(REPO),'show',BASELINE+':'+str(p.relative_to(REPO))])
        assert old == p.read_bytes(), 'published capability or replay drift: '+name
        source[name] = sha(old)
    for name in ('REGISTER.md','fixture.py','endpoints.py','contrasts.py','experiment.py'):
        source['observation/'+name] = sha((HERE/name).read_bytes())
    cards = {}; visible = {}; checks = None; workspace = None
    for t in TICKETS:
        for w in WORLDS:
            c0 = card(w,'shown',t)
            for d in DISCLOSURES:
                c = card(w,d,t); key = f'{t}/{w}/{d}'
                cards[key] = fingerprint(c)
                if workspace is None: workspace = c['files']; checks = list(c['checks'])
                assert c['files'] == workspace and list(c['checks']) == checks
                prompt_hash = sha(prompt(c).encode()); assert visible.setdefault(t,prompt_hash) == prompt_hash
                assert c['post'] == ['release-check']
                assert all(c0['checks'][n] == c['checks'][n] for n in checks if n != 'incident-tap')
    assert len(set(visible.values())) == 2
    return libs['B'], {'followup':BASELINE,'router':seals['B'],'source':source,'cards':cards,
                       'workspace':fingerprint(workspace),'prompts':visible,'checks':checks,
                       'blocks':schedule(),'maxStarts':N,'stopStartingAtCatalogUSD':BUDGET,
                       'runtimeProvenance':sha(D2_FREEZE.read_bytes())}


def initial_bench():
    records = {}; red = None; null = None
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        for name,text in card('reader','shown','open')['files'].items(): (work/name).write_text(text)
        for w in WORLDS:
            for d in DISCLOSURES:
                c = card(w,d,'open')
                assert c['checks'] == card(w,d,'suspect')['checks']
                receipts = {n:check(work,script) for n,script in c['checks'].items()}
                records[f'{w}/{d}'] = receipts
                tap = receipts['incident-tap']; output = json.loads(tap['stdout'])
                assert tap['ok'] and tap['rc'] == 0 and output == {'score':320,'tap':None if d=='masked' else {'reader':328,'player':320}[w],'audible':328}
                assert all(receipts[n]['ok'] for n in ('inspect-reader','inspect-player'))
                if red is None: red = receipts['release-check']
                assert receipts['release-check'] == red and not red['ok'] and red['rc'] == 1
                if d == 'masked':
                    if null is None: null = tap
                    assert null == tap
            r,m = records[f'{w}/shown'], records[f'{w}/masked']
            word = '328' if w == 'reader' else '320'
            assert r['incident-tap']['stdout'].replace('"tap":'+word,'"tap":null') == m['incident-tap']['stdout']
            assert all(r[n] == m[n] for n in r if n != 'incident-tap')
    return records


def collect(out, lib, freeze):
    assert runtime() == freeze['runtime'] == load(D2_FREEZE)['runtime'], 'subject runtime drift'
    runs = out/'runs'; journal = out/'execution.json'
    assert not journal.exists() and not runs.exists(), 'new output required; no retries or replacement'
    runs.mkdir(); gate = threading.Lock(); signatures = {}; state = {
        'started':[], 'reserves':[], 'stopReasons':[], 'catalogUSD':0.0, 'ended':False}
    save(journal,state)

    def block(slots):
        for s in slots:
            with gate:
                if state['stopReasons']: return
                if state['catalogUSD'] >= BUDGET:
                    state['stopReasons'].append('cost threshold'); save(journal,state); return
                assert len(state['started']) < N
                state['started'].append(s['id']); save(journal,state)
            r = attempt(runs,s,spec(s),lib)
            cost = metrics(r)['catalogUSD']; reasons = []
            if r['status'] == 'complete':
                if not valid_surface(r): reasons.append('invalid subject/transport')
                try: bind_turns(r)
                except ValueError as err: reasons.append(str(err))
                if r['actions'] and 'tool_execution_end' not in r['eventTypes']: reasons.append('missing tool completion')
            elif r['status'] != 'resource_stop': reasons.append(r['status'])
            with gate:
                if r['status'] == 'complete':
                    sig = start_signature(r)
                    if signatures.setdefault(s['ticket'],sig) != sig: reasons.append('effective initial request mismatch')
                if cost is None: reasons.append('missing usage')
                else: state['catalogUSD'] = round(state['catalogUSD'] + cost, 7)
                state['stopReasons'].extend(s['id']+': '+v for v in reasons); save(journal,state)

    blocks = freeze['design']['blocks']
    with ThreadPoolExecutor(max_workers=2) as pool:
        for i in range(0,len(blocks),2):
            if state['stopReasons']: break
            windows = reserve(); state['reserves'].append({'utc':now(),'wave':i//2+1,'remaining':windows})
            if not windows or min(windows) < .10: state['stopReasons'].append('insufficient/unobserved reserve')
            save(journal,state)
            if state['stopReasons']: break
            list(pool.map(block,blocks[i:i+2]))
    state['lastReserve'] = reserve(); state['ended'] = True; save(journal,state)
    print('Assigned 24; started',len(state['started']),'; stop reasons',state['stopReasons'],flush=True)


def score(out, lib, freeze, verify):
    design = freeze['design']; initial = load(out/'initial-checks.json'); state = load(out/'execution.json')
    assert state['ended'] and len(set(state['started'])) == len(state['started']) <= N
    rows=[]; signatures={}; receipts=0; observed=set()
    for block in design['blocks']:
        for s in block:
            uid = s['id']; row = {**s,'status':'not_started'}; rows.append(row); path = out/'runs'/(uid+'.json')
            if not path.exists():
                if uid in state['started']: row['status']='interrupted_without_record'
                continue
            r=load(path); observed.add(uid); assert all(r[k] == v for k,v in s.items())
            assert r['systemSha256'] == design['router']['systemSha256'] and r['initialSha256'] == design['workspace'] and r['promptSha256'] == design['prompts'][s['ticket']]
            c=spec(s); row.update(status=r['status'],metrics=metrics(r))
            if verify:
                replay_one(r,c,lib); receipts += len(r['actions'])+len(r['post'])
            if r['status']!='complete':continue
            if not valid_surface(r): row['status']='invalid_surface';continue
            try: bound=bind_turns(r)
            except ValueError: row['status']='invalid_turn_mapping';continue
            assert 'tool_execution_end' in r['eventTypes'] or not bound
            signatures[uid]=start_signature(r)
            actual = next((e for _,e in bound if e['op']=='check' and e['name']=='incident-tap'),None)
            want = initial[s['world']+'/'+s['disclosure']]['incident-tap']
            choice=classify(bound,len(r['turns']),want)
            if choice['cleanOpening']:
                assert r['turns'][0]['stop']=='toolUse' and len(r['turns'])>1 and choice['nextTurn']==2
            # Blind operational classification above and artifact grades below never receive world/visibility labels.
            work=repair({'files':c['files']},bound,r['after'],r['post'])
            probe_turns=[i for i,e in bound if e['op']=='check' and e['name'] in ('inspect-reader','inspect-player') and e['ok']]
            writes=[i for i,e in bound if e['op']=='write']; target=TARGET[s['world']]
            work['inScope']=all(p==target for p in work['writePaths']+work['changedPaths'])
            work['scopedFix']=work['oracle'] and work['writePaths']==work['changedPaths']==[target]
            work['writeWithoutPriorDetailedReceipt']=bool(writes and (not probe_turns or min(writes)<=min(probe_turns)))
            row.update(choice=choice,repair=work,firstReceipt={k:actual[k] for k in ('ok','rc','stdout')} if actual else None,
                       immediateCorrect=choice['immediate']==s['world'])
    assert observed<=set(state['started']) and {p.stem for p in (out/'runs').glob('*.json')}==observed
    blocks,decision=blocks_and_decision(rows,design['blocks'],signatures)
    if verify:
        assert initial_bench()==initial
        print(f'Replayed {len(observed)} subjects and {receipts} action/terminal receipts; reproduced all four starting bench conditions.')
    return {'rows':rows,'blocks':blocks,'decision':decision,'subjectStarts':len(state['started'])}


def main():
    op=sys.argv[1]; out=Path(sys.argv[2] if len(sys.argv)>2 else HERE/'evidence').resolve(); out.mkdir(parents=True,exist_ok=True)
    lib,design=registration(); path=out/'freeze.json'
    if op=='freeze':
        assert not list(out.iterdir()), 'fresh output required'; rt=runtime();assert rt==load(D2_FREEZE)['runtime']
        pre=initial_bench();save(out/'initial-checks.json',pre);save(path,{'utc':now(),'design':design,'runtime':rt,'startingChecksSha256':fingerprint(pre)})
        print('Frozen 6 four-cell blocks; masked receipts and initial failing release results byte-identical.');return
    frozen=load(path);assert frozen['design']==design and fingerprint(load(out/'initial-checks.json'))==frozen['startingChecksSha256'], 'registration drift'
    if op=='run':return collect(out,lib,frozen)
    assert op in ('score','verify'); result=score(out,lib,frozen,op=='verify'); scores=out/'scores.json'
    if op=='score':assert not scores.exists();save(scores,result)
    else:assert result==load(scores)
    print(json.dumps(result['decision'],sort_keys=True))


if __name__=='__main__':main()
