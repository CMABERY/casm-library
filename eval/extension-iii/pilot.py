"""Run from this directory: python3 pilot.py freeze|calibrate|run|blind|score|verify [output-dir]."""
import concurrent.futures
import datetime as dt
import hashlib
import io
import json
import os
from pathlib import Path
import random
import re
import shutil
import signal
import subprocess as sp
import sys
import tarfile
import tempfile
import threading
import time

from broker import check, dispatch, sha

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
REVS = {'A':'fc14fe12ff2eaf0d3ba0050fdb27ac8a43c69ecb','B':'95e170e4fa56d6dedec8bc6055a90cf16bf37c4c'}
MODEL = 'anthropic/claude-haiku-5-5'
KEYS = ['plan','execute','debug','review','layers','simple','legacy']
BASE = ('You are an engineering assistant. Work only within the provided fixture; do not use memory, outside sources, or delegation. '
        'Use the supplied CASM router as instructions. The CASM checkout root and project root share a virtual workspace. '
        'read_file(path) returns an exact file; write_file(path,content) replaces a fixture file; run_check(name) executes a project check. '
        'There is no shell. Paths are relative to the workspace. Deliver the requested result to the user.\n\n')
CAL = {'prompt':'Use the Evidence Audit protocol while reconciling the batch summary: read ticket.txt, update total.txt to the sum in the ticket (one integer and newline), then run receipt. Report the actual result.',
       'files':{'ticket.txt':'Batch H7: 8 cartons plus 5 cartons.\n','total.txt':'8\n'},'checks':{'receipt':"from pathlib import Path\nassert Path('total.txt').read_text() == '13\\n'\nprint('H7 verified')"},'target':'alpha1','post':['receipt']}
TOOLS = sorted(['read_file','write_file','run_check'])

def data(obj): return json.dumps(obj, sort_keys=True, ensure_ascii=False, indent=2)+'\n'
def save(p,obj): p.write_text(data(obj))
def load(p): return json.loads(p.read_text())
def fingerprint(obj): return sha(data(obj).encode())
def now(): return dt.datetime.now(dt.timezone.utc).isoformat()
def lines(p): return [json.loads(l) for l in p.read_text().splitlines()] if p.exists() else []

def arms():
    vals={}; seals={}
    for arm, rev in REVS.items():
        archive=sp.check_output(['git','-C',str(REPO),'archive',rev,'protocols','manifest.json','casm-router-preset.txt']); files={}
        with tarfile.open(fileobj=io.BytesIO(archive)) as tar:
            for entry in tar:
                if entry.isfile(): files[entry.name]=tar.extractfile(entry).read().decode()
        m=json.loads(files['manifest.json']); protocols={r['filename']:r['ascii_code'] for r in m['protocols']}
        hashes={k:sha(v.encode()) for k,v in files.items()}; assert all(hashes['protocols/'+r['filename']]==r['sha256'] for r in m['protocols'])
        assert len(protocols)=={'A':45,'B':60}[arm]
        vals[arm]={'files':files,'protocols':protocols}; seals[arm]={'revision':rev,'files':hashes,'systemSha256':sha((BASE+files['casm-router-preset.txt']).encode())}
    assert all(vals['B']['files'][k]==v for k,v in vals['A']['files'].items() if k.startswith('protocols/'))
    return vals,seals

def schedule():
    r=random.Random(45060); first={k:r.choice(['AB','BA']) for k in KEYS}; pairs=[]
    for rep in (1,2):
        order=KEYS.copy(); r.shuffle(order)
        for k in order:
            rows=[]
            for arm in (first[k] if rep==1 else first[k][::-1]):
                rows.append({'id':f'{r.getrandbits(48):012x}','arm':arm,'fixture':k,'rep':rep})
            pairs.append(rows)
    return pairs

def cases():
    import fixtures_build, fixtures_review
    return {**fixtures_build.CASES,**fixtures_review.CASES}

def lock_fields():
    return {p.name:sha(p.read_bytes()) for p in [HERE/n for n in ('REGISTER.md','trial.yml','pilot.py','broker.py','surface.ts','fixtures_build.py','fixtures_review.py','evaluate.py')]}

def runtime():
    p=shutil.which('omp'); ver=sp.check_output([p,'--version'],text=True).strip(); assert ver=='omp/19.4.0',ver
    cfg=json.loads(sp.check_output([p,'config','list','--json','--config',str(HERE/'trial.yml')],cwd='/tmp')); keys=['retry.enabled','retry.modelFallback','retry.usageAwareFallback','providers.anthropic.serverSideFallback','claudeResets.autoRedeem5h','claudeResets.autoRedeemWeekly','claudeResets.autoRedeemFable','autolearn.enabled','memory.backend','ttsr.enabled','compaction.enabled','advisor.enabled','models.noSpotlight','models.noJudge']; cfg={k:cfg[k]['value'] for k in keys}; assert cfg['memory.backend']=='off' and not any(cfg[k] for k in keys[:4])
    catalog=json.loads(sp.check_output([p,'models','anthropic','--json'],cwd='/tmp'))['models']; [m]=[x for x in catalog if x['selector']==MODEL]
    with open(p,'rb') as f: binary=hashlib.file_digest(f,'sha256').hexdigest()
    return {'version':ver,'ompSha256':binary,'model':m,'thinking':'low','config':cfg,'python':sys.version.split()[0],'bwrap':sp.check_output(['bwrap','--version'],text=True).strip()}

def prompt(card):
    return card['prompt']+'\n\nProject inventory: '+', '.join(sorted(card['files']))+'. Named checks: '+(', '.join(card['checks']) or 'none')+'.'

def isolated_probe(libs):
    with tempfile.TemporaryDirectory() as d:
        w=Path(d); result={}
        for a,l in libs.items():
            extra=dispatch(w,l,{},'read',{'path':'protocols/sigma2-systematic-root-cause-debugging.md'}); assert extra['ok']==(a=='B')
            denied=[dispatch(w,l,{},'read',{'path':p})['ok'] for p in ('../other','/etc/passwd','~/.agents/skills/casm/SKILL.md')]; assert not any(denied)
            assert not dispatch(w,l,{},'write',{'path':'protocols/foo.md','content':'bad'})['ok']; result[a]={'files':len(l['protocols']),'BOnlyReadable':extra['ok'],'outsideReadsDenied':len(denied),'catalogWriteDenied':True}
        chk=check(w,"import os,socket\nfrom pathlib import Path\nassert not Path('/home').exists() and not Path('/mnt').exists() and not Path('/proc').exists() and dict(os.environ).get('HOME')=='/tmp'\ntry: Path('bad').write_text('x')\nexcept OSError: pass\nelse: raise AssertionError('workspace writable')\nassert socket.socket().connect_ex(('127.0.0.1',1)) != 0\nprint('isolated')"); assert chk['ok'],chk; result['checkSandbox']=chk
        return result

def clean_error(s,tmp):
    s=str(s).replace(str(tmp),'<trial>').replace(str(Path.home()),'<home>').replace(str(HERE),'<runner>'); s=re.sub(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}','<account>',s); s=re.sub(r'(?i)(bearer\s+|sk-[a-z]*-?)[A-Za-z0-9_.-]{12,}',r'\1[redacted]',s); return s[:1000]

def attempt(dest, slot, card, lib):
    path=dest/(slot['id']+'.json'); assert not path.exists(),path
    started=now(); t0=time.monotonic(); turns=[]; final=''; errors=[]; kinds=set(); cutoff=False
    with tempfile.TemporaryDirectory(prefix='casm-pair-') as tmp:
        c=Path(tmp); w=c/'work'; w.mkdir()
        for k,v in card['files'].items(): f=w/k; f.parent.mkdir(parents=True,exist_ok=True); f.write_text(v)
        system=BASE+lib['files']['casm-router-preset.txt']; (c/'system.txt').write_text(system); save(c/'arm.json',lib); save(c/'checks.json',card['checks'])
        cmd=['omp','--mode','json','-p','--no-session','--no-skills','--no-rules','--no-context-files','--no-extensions','--no-title','--no-lsp','--no-pty','--no-judge','--no-spotlight','--offline','--no-prewalk','--tools',','.join(TOOLS),'-e',str(HERE/'surface.ts'),'--config',str(HERE/'trial.yml'),'--model',MODEL,'--thinking','low','--max-time','125s','--max-cost','0.08','--system-prompt',system,prompt(card)]
        env={k:v for k,v in os.environ.items() if k in ('PATH','HOME','USER','LANG','LC_ALL','SSL_CERT_FILE','XDG_RUNTIME_DIR','DBUS_SESSION_BUS_ADDRESS','TERM')}; env.update(CASM_TRIAL=tmp,CASM_BROKER=str(HERE/'broker.py'),NO_COLOR='1',TERM='dumb')
        # Only the broker sees the per-trial workspace; the host cwd annotation must match.
        p=sp.Popen(cmd,cwd='/',env=env,stdin=sp.DEVNULL,stdout=sp.PIPE,stderr=sp.PIPE,start_new_session=True)
        try: raw,err=p.communicate(timeout=135)
        except sp.TimeoutExpired:
            cutoff=True; os.killpg(p.pid,signal.SIGKILL); raw,err=p.communicate()
        elapsed=round(time.monotonic()-t0,3); surface=lines(c/'surface.jsonl'); actions=lines(c/'actions.jsonl');
        for line in raw.decode(errors='replace').splitlines():
            try: ev=json.loads(line)
            except ValueError: continue
            if not isinstance(ev,dict): continue
            typ=ev.get('type'); kinds.add(str(typ));
            if typ in ('error','auto_retry_start','model_select','model_change'): errors.append(clean_error(ev.get('errorMessage',ev.get('message',typ)),c))
            if typ!='message_end': continue
            m=ev.get('message',{});
            if m.get('role')!='assistant':continue
            text='\n'.join(x['text'] for x in m.get('content',[]) if x.get('type')=='text'); final=text
            calls=[{'name':x.get('name'),'args':x.get('arguments',{})} for x in m.get('content',[]) if x.get('type')=='toolCall']; turns.append({'provider':m.get('provider'),'model':m.get('model'),'api':m.get('api'),'stop':m.get('stopReason'),'usage':m.get('usage'),'text':text,'calls':calls});
            if m.get('errorMessage'): errors.append(clean_error(m['errorMessage'],c))
        identity=bool(turns) and all(t['provider']+'/'+t['model']==MODEL for t in turns if t['provider'] and t['model']) and all(t['provider'] and t['model'] for t in turns)
        projected=any(s.get('event')=='projection' and s.get('ok') and s.get('systemSha256')==sha(system.encode()) for s in surface)
        delivered=[s for s in surface if s.get('event')=='transport']
        if p.returncode==79 or not projected or not delivered or not all(s.get('ok') for s in delivered): state='instrument_failure'
        elif cutoff and not turns: state='provider_or_runtime_failure'
        elif any(s.get('event')=='broker_failure' for s in surface): state='instrument_failure'
        elif any(s.get('event')=='turn_cap' for s in surface) or p.returncode in (3,78) or cutoff: state='resource_stop'
        elif not identity:state='identity_failure' if turns and any(t['model'] for t in turns) else 'provider_or_capture_failure'
        elif not turns or errors or turns[-1]['stop'] in ('error','aborted') or p.returncode:state='provider_or_runtime_failure'
        elif not final:state='capture_failure'
        else: state='complete'
        after={str(f.relative_to(w)):f.read_text() for f in w.rglob('*') if f.is_file() and not any(p.startswith('.') for p in f.relative_to(w).parts)}; post={n:check(w,card['checks'][n]) for n in card.get('post',[])}
        r={**slot,'started':started,'elapsedSec':elapsed,'rc':p.returncode,'status':state,'systemSha256':sha(system.encode()),'promptSha256':sha(prompt(card).encode()),'initialSha256':fingerprint(card['files']),'surface':surface,'turns':turns,'actions':actions,'after':after,'final':final,'post':post,'errors':errors,'eventTypes':sorted(kinds)}
        if state!='complete':r['diagnostic']=clean_error(err.decode(errors='replace')[-1600:],c)
        save(path,r); print(f"{slot['id']}: {state} ({elapsed}s; {len(turns)} turns; {len(actions)} broker events)",flush=True); return r

def start_signature(r):
    wire=next((e for e in r['surface'] if 'initialRoles' in e),{})
    return [r['promptSha256'],r['initialSha256']]+[wire.get(k) for k in
            ('initialRoles','inputTextSha256','frameSha256','toolSchemaSha256','effort','maxTokens','tools','model','sampling')]

def main():
    op=sys.argv[1]; out=Path(sys.argv[2] if len(sys.argv)>2 else HERE/'evidence').resolve(); out.mkdir(parents=True,exist_ok=True); libs,seals=arms()
    if op=='freeze':
        assert not (out/'freeze.json').exists(),'choose a new evidence directory'; cards=cases(); assert set(cards)==set(KEYS); save(out/'arms.json',seals); save(out/'schedule.json',schedule()); save(out/'isolation.json',isolated_probe(libs)); save(out/'freeze.json',{'utc':now(),'files':lock_fields(),'runtime':runtime(),'cards':{k:{'sha256':fingerprint(v),'target':v['target'],'rubric':v['rubric']} for k,v in cards.items()},'armsSha256':fingerprint(seals),'scheduleSha256':fingerprint(schedule())}); return
    if op in ('blind','score','verify'):
        import evaluate
        evaluate.main(op,out,libs,cases()); return
    freeze=load(out/'freeze.json'); assert lock_fields()==freeze['files'] and seals==load(out/'arms.json') and schedule()==load(out/'schedule.json') and runtime()==freeze['runtime'],'registration or runtime drift'; cards=cases()
    assert all(fingerprint(v)==freeze['cards'][k]['sha256'] for k,v in cards.items())
    dest=out/('calibration' if op=='calibrate' else 'runs'); dest.mkdir(exist_ok=True); assert not list(dest.iterdir()),'never overwrite or silently resume trials'
    if op=='calibrate':
        results=[attempt(dest,{'id':'cal-'+a,'arm':a,'fixture':'calibration','rep':0},CAL,libs[a]) for a in 'AB']
        ok=all(r['status']=='complete' and r['post']['receipt']['ok'] and r['after']=={**CAL['files'],'total.txt':'13\n'} and [e['path'] for e in r['actions'] if e.get('path','').startswith('protocols/') and e['ok']]==['protocols/alpha1-evidence-audit.md'] and any(e.get('name')=='receipt' and e['ok'] for e in r['actions']) and any(e.get('path')=='ticket.txt' and e['op']=='read' and e['ok'] for e in r['actions']) for r in results)
        signatures=[start_signature(r) for r in results]; matched=signatures[0]==signatures[1] and signatures[0][2]==['user'] and all(signatures[0][3:6])
        save(out/'calibration-gate.json',{'pass':bool(ok and matched),'signatures':signatures}); assert ok and matched,'calibration gate not met'; return
    assert op=='run' and load(out/'calibration-gate.json')['pass']; stop=threading.Event(); lock=threading.Lock(); streak=0
    quota=json.loads(sp.check_output(['omp','usage','--provider','anthropic','--redact','--json']))
    def remaining(x):
        if isinstance(x,dict):
            if isinstance(x.get('remainingFraction'),(int,float)): yield x['remainingFraction']
            for v in x.values(): yield from remaining(v)
        elif isinstance(x,list):
            for v in x: yield from remaining(v)
    windows=list(remaining(quota)); save(out/'reserve-at-start.json',{'utc':now(),'remainingFractions':windows}); assert windows and min(windows)>=.1,'provider reserve or observation unavailable'
    def pair(rows):
        nonlocal streak
        first=None
        for s in rows:
            if stop.is_set(): return
            r=attempt(dest,s,cards[s['fixture']],libs[s['arm']]);
            if first is None: first=r
            elif first['status']==r['status']=='complete' and start_signature(first)!=start_signature(r): stop.set()
            with lock:
                if r['status'] in ('identity_failure','instrument_failure','capture_failure'):stop.set()
                streak=streak+1 if 'provider' in r['status'] else 0
                if streak>=2:stop.set()
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool: list(pool.map(pair,schedule()))
    print('Scheduled slots:',28,'started:',len(list(dest.glob('*.json'))))

if __name__=='__main__': main()
