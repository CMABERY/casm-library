"""D2. python3 -B study.py freeze|run|score|verify [evidence directory]."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import random
import subprocess
import sys
from tempfile import TemporaryDirectory
import threading

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
from broker import check, dispatch
from diagnose import CUE, catalog
from evaluate import metrics
from pilot import BASE, MODEL, REPO, TOOLS, attempt, fingerprint, load, now, prompt, runtime, save, sha, start_signature
from cards_sheet import CARDS as SHEET
from cards_ledger import CARDS as LEDGER
from scoring import bind_turns, catalog_path, graded, routes

CARDS={**SHEET, **LEDGER}
BASELINE='5454fac437725c356a1c26f414dffae82481897d'
D1=HERE.parent/'evidence/diagnostic-d1/freeze.json'
CAP=0.50


def schedule():
    rng=random.Random(51402); keys=sorted(CARDS); direction={k:rng.choice(['BD','DB']) for k in keys}; pairs=[]
    for rep in (1,2):
        order=keys.copy(); rng.shuffle(order)
        for k in order:
            arms=direction[k] if rep==1 else direction[k][::-1]
            pairs.append([{'id':f'{rng.getrandbits(48):012x}','fixture':k,'rep':rep,'arm':a} for a in arms])
    assert len(pairs)==14 and len({s['id'] for pair in pairs for s in pair})==28
    return pairs


def source_hash(p):return sha(p.read_bytes())


def design(libs):
    files=[HERE/n for n in ('REGISTER.md','study.py','scoring.py','cards_sheet.py','cards_ledger.py')]; previous=load(D1)
    for n in ('pilot.py','diagnose.py','surface.ts','broker.py','trial.yml','evaluate.py'):
        p=HERE.parent/n; git_bytes=subprocess.check_output(['git','-C',str(REPO),'show',BASELINE+':eval/extension-iii/'+n]); assert p.read_bytes()==git_bytes,n; files.append(p)
    cond={a:{'router':sha(l['files']['casm-router-preset.txt'].encode()),'system':sha((BASE+l['files']['casm-router-preset.txt']).encode())} for a,l in libs.items()}; assert cond==previous['design']['condition'] and CUE==previous['design']['cue']; assert list(k for k,v in libs['B']['files'].items() if libs['D']['files'][k]!=v)==['casm-router-preset.txt']; assert libs['B']['files'].keys()==libs['D']['files'].keys()
    for k,v in CARDS.items():
        if v['kind'] not in ('repair','suspect'):continue
        d=CARDS[k.split('-')[0]+'-diagnosis']; assert d['files']==v['files'] and d['checks']==v['checks'] and d['allowed']==[] and v['allowed']
    return {'publishedBaseline':BASELINE,'originalCatalog':previous['design']['condition'],'cue':CUE,'condition':cond,'commonCatalog':{k:sha(v.encode()) for k,v in libs['B']['files'].items() if k!='casm-router-preset.txt'},'code':{str(p.relative_to(HERE.parent)):source_hash(p) for p in files},'cards':{k:fingerprint(c) for k,c in CARDS.items()},'schedule':schedule(),'hardStarts':28,'stopStartingAtCatalogUSD':CAP}


def start_probes():
    groups={}; cards={}
    for k,card in CARDS.items():
        group=fingerprint([card['files'],card['checks']]); cards[k]=group
        if group not in groups:
            with TemporaryDirectory() as tmp:
                w=Path(tmp)
                for p,v in card['files'].items():(w/p).write_text(v)
                groups[group]={n:check(w,script) for n,script in card['checks'].items()}
        if card['kind']!='trivial':
            results=groups[group]; assert results[card['repro']]['rc']==results[card['accept']]['rc']==1; assert all(v['ok'] for n,v in results.items() if n not in (card['repro'],card['accept'])); assert len(card['checks'])>=4
    return {'byFixture':cards,'groups':groups}


def reserve():
    def fractions(x):
        if isinstance(x,dict):
            if isinstance(x.get('remainingFraction'),(int,float)): yield x['remainingFraction']
            for v in x.values(): yield from fractions(v)
        elif isinstance(x,list):
            for v in x: yield from fractions(v)
    try: q=subprocess.check_output(['omp','usage','--provider','anthropic','--redact','--json'],stderr=subprocess.DEVNULL,timeout=15); return list(fractions(json.loads(q)))
    except (subprocess.SubprocessError,OSError,ValueError):return []


def valid_surface(r):
    wires=[e for e in r['surface'] if e['event']=='transport']; ts=r['turns']
    return (bool(ts) and len(wires)==len(ts) and not r['errors'] and any(s.get('event')=='projection' and s['ok'] and s['systemSha256']==r['systemSha256'] for s in r['surface']) and
            all(t['provider']+'/'+t['model']==MODEL and t['api']=='anthropic-messages' for t in ts) and
            all(s['ok'] and not s['foreign'] and s['hasRouter'] and s['tools']==TOOLS and s['effort']=='low' and s['sampling'] is None and s['maxTokens']==4096 for s in wires) and
            wires[0]['initialRoles']==['user'] and all(wires[0][k] for k in ('inputTextSha256','toolSchemaSha256','frameSha256')))


def acquire(out,libs,freeze):
    assert runtime()==freeze['runtime']==load(D1)['runtime'],'runtime drift; no subjects started'; dest=out/'runs'; dest.mkdir(exist_ok=True); journal=out/'execution.json'; assert not journal.exists() and not any(dest.iterdir()),'choose fresh output, never replace attempts'
    lock=threading.Lock(); state={'started':[],'reserve':[],'stopReasons':[],'catalogUSD':0.0,'ended':False}; save(journal,state)
    def pair(slots):
        first=None
        for s in slots:
            with lock:
                if state['stopReasons']:return
                if state['catalogUSD']>=CAP:
                    state['stopReasons'].append('catalog_cost');save(journal,state);return
                assert len(state['started'])<28; state['started'].append(s['id']);save(journal,state)
            r=attempt(dest,s,CARDS[s['fixture']],libs[s['arm']]); reason=None
            if r['status']=='complete':
                try: bind_turns(r)
                except ValueError as err: reason=str(err)
                if not valid_surface(r):reason='unmatched runtime/receipt capture'
            elif r['status']!='resource_stop': reason=r['status']
            if first is not None and r['status']==first['status']=='complete' and start_signature(r)!=start_signature(first):reason='unequal effective pair inputs'
            first=r; cost=metrics(r)['catalogUSD']
            with lock:
                if cost is not None:state['catalogUSD']=round(state['catalogUSD']+cost,7)
                elif not reason:reason='usage unavailable'
                if reason:state['stopReasons'].append(s['id']+': '+reason)
                save(journal,state)
    slots=freeze['design']['schedule']
    with ThreadPoolExecutor(max_workers=2) as pool:
        for pos in range(0,len(slots),2):
            if state['stopReasons']:break
            windows=reserve(); state['reserve'].append({'wave':pos//2+1,'utc':now(),'remaining':windows})
            if not windows or min(windows)<.10:state['stopReasons'].append('provider reserve below floor or unreadable')
            save(journal,state)
            if state['stopReasons']:break
            list(pool.map(pair,slots[pos:pos+2]))
    state['ended']=True; state['lastReserve']=reserve();save(journal,state);print('Assigned 28; started',len(state['started']),'; stop',state['stopReasons'],flush=True)


def replay_one(r,card,lib):
    with TemporaryDirectory() as tmp:
        w=Path(tmp)
        for k,v in card['files'].items():(w/k).write_text(v)
        for e in r['actions']:
            args={k:e[k] for k in ('name','path','content') if k in e}; obs=dispatch(w,lib,card['checks'],e['op'],args); recorded={k:v for k,v in obs.items() if k!='text' or not obs['ok']}; assert recorded==e,(r['id'],e.get('name',e.get('path')))
        assert {f.name:f.read_text() for f in w.iterdir() if f.is_file()}==r['after']; assert r['post']=={n:check(w,card['checks'][n]) for n in card['post']}


def compare(out,libs,freeze,verify):
    starts=load(out/'execution.json'); pre=load(out/'initial-checks.json'); assert starts['ended']; rows=[]; pairs=[]; raw={}; replays=0
    for assignment in freeze['design']['schedule']:
        pair={}
        for s in assignment:
            a=s['arm']; k=s['fixture']; card=CARDS[k]; p=out/'runs'/(s['id']+'.json'); row={**s,'kind':card['kind'],'status':'not_started'};rows.append(row);pair[a]=row
            if not p.exists():
                if s['id'] in starts['started']:row['status']='interrupted_without_record'
                continue
            r=load(p); raw[s['id']]=r; assert all(r[k]==v for k,v in s.items()) and r['systemSha256']==freeze['design']['condition'][a]['system'] and r['initialSha256']==fingerprint(card['files']) and r['promptSha256']==sha(prompt(card).encode());row.update(status=r['status'],metrics=metrics(r));
            if verify:replay_one(r,card,libs[a]);replays+=len(r['actions'])+len(r['post'])
            if r['status']!='complete':continue
            if not valid_surface(r):row['status']='invalid_surface';continue
            try: bound=bind_turns(r)
            except ValueError:row['status']='invalid_turn_mapping';continue
            for _,e in bound:
                if e['op']=='read' and e['ok'] and e['path'].startswith('protocols/'):
                    assert e['sha256']==sha(libs[a]['files'][e['path']].encode())
            initial=pre['groups'][pre['byFixture'][k]]; project_events=[(t,e) for t,e in bound if e['op']!='read' or not catalog_path(e)]
            row['grade']=graded(card,project_events,r['final'],r['after'],r['post'],initial);row['route']=routes(bound)
        b,d=pair['B'],pair['D']; complete=all(r['status']=='complete' for r in (b,d)); eligible=complete and start_signature(raw[b['id']])==start_signature(raw[d['id']]);pairs.append({'fixture':k,'rep':s['rep'],'B':b['id'],'D':d['id'],'order':''.join(x['arm'] for x in assignment),'matched':eligible,'reason':None if eligible else ('effective_input_mismatch' if complete else b['status']+'/'+d['status'])})
    assert set(raw)<=set(starts['started']) and len(set(starts['started']))==len(starts['started'])<=28
    if verify: assert pre==start_probes();print('Replayed',len(raw),'trials and',replays,'broker/terminal receipts; original starts and calibration provenance verified.')
    return {'rows':rows,'pairs':pairs,'subjectStarts':len(starts['started']),'validPairs':sum(p['matched'] for p in pairs),'disposition':decision(rows,pairs)}


def decision(rows,pairs):
    byid={r['id']:r for r in rows}; early_wins=set(); reversals=[]; workflow_wins=0; misfires=[]; alternate_loss=[]; trivial_loss=[]; scope_violations=[]; negative_task_losses=[]
    for p in pairs:
        if not p['matched']:continue
        b,d=[byid[p[a]] for a in ('B','D')]; k=b['kind']; tag=f"{b['fixture']}:{b['rep']}"; br,dr=b['route'],d['route']; bg,dg=b['grade'],d['grade']
        if not dg['scope']:scope_violations.append(tag)
        if k=='repair':
            if dr['earlySigma'] and not br['earlySigma']:early_wins.add(b['fixture'])
            if (br['earlySigma'] and not dr['earlySigma']) or (bg['workflow'] and not dg['workflow']) or (bg['outcome'] and not dg['outcome']):reversals.append(tag)
            workflow_wins+=dg['workflow'] and not bg['workflow']
        else:
            if dr['attemptSigma']:misfires.append(tag)
            if (k=='diagnosis' and bg['useful'] and not dg['useful']) or (k=='suspect' and bg['outcome'] and not dg['outcome']):negative_task_losses.append(tag)
            if k=='diagnosis' and br['soleEta1'] and not dr['soleEta1'] or k=='suspect' and br['soleAlpha3'] and not dr['soleAlpha3']:alternate_loss.append(tag)
            if k=='trivial' and ((not br['catalogCalls'] and dr['catalogCalls']) or bg['direct'] and not dg['direct'] or bg['outcome'] and not dg['outcome']):trivial_loss.append(tag)
    full=all(p['matched'] for p in pairs); advance=full and len(early_wins)==2 and workflow_wins>0 and not any((reversals,misfires,alternate_loss,trivial_loss,scope_violations,negative_task_losses))
    return {'advanceToWiderReview':bool(advance),'allPairsMatched':full,'earlyWinningDomains':sorted(early_wins),'strictWorkflowWins':workflow_wins,'positiveReversals':reversals,'DNegativeSigmaAttempts':misfires,'observedAlternateDisplacements':alternate_loss,'trivialRegressions':trivial_loss,'DScopeViolations':scope_violations,'negativeTaskLosses':negative_task_losses}


def main():
    op=sys.argv[1]; out=Path(sys.argv[2] if len(sys.argv)>2 else HERE/'evidence'); out.mkdir(parents=True,exist_ok=True); libs=catalog(); current=design(libs)
    if op=='freeze':
        assert not list(out.iterdir()),'fresh output directory required'; rt=runtime(); assert rt==load(D1)['runtime']; pre=start_probes();save(out/'initial-checks.json',pre); frozen={'utc':now(),'design':current,'runtime':rt,'startingChecksSha256':fingerprint(pre),'D1CalibrationProvenance':source_hash(D1)};save(out/'freeze.json',frozen);print('Frozen 7 cards, 14 pairs and unchanged B/D request signatures.');return
    freeze=load(out/'freeze.json'); assert current==freeze['design'] and source_hash(D1)==freeze['D1CalibrationProvenance'] and fingerprint(load(out/'initial-checks.json'))==freeze['startingChecksSha256'],'registration drift'
    if op=='run':return acquire(out,libs,freeze)
    assert op in ('score','verify'); result=compare(out,libs,freeze,op=='verify'); p=out/'scores.json'
    if op=='score':assert not p.exists();save(p,result)
    else:assert load(p)==result
    print('Matched pairs:',result['validPairs'],'of 14.', json.dumps(result['disposition'],sort_keys=True))


if __name__=='__main__':main()
