"""D8: python3 -B study.py freeze|run|packet|disputes|score|verify [evidence-directory] [seed]."""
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
# Both this entry point and the historical transport have a study.py. Put its frozen dependencies first.
sys.path[:0]=[str(LAB),str(LAB/'specificity'),str(LAB/'information'),str(LAB/'diagnosis')]
from diagnosis import study_d7 as d7
from comparison import FORMS, PANELS, SITES, adjudicate, compare, disputes, outcomes
from kit_bench import MENU, STRUCTURED_SUFFIX, audit, card
from scorecard import extract, project
from pilot import REPO, arms, attempt, fingerprint, load, now, prompt, runtime, save, sha, start_signature
from evaluate import metrics
from scoring import routes
from study import replay_one, reserve

PREVIOUS='7baba552ab3b7197b9c484cf3c7fd754b6988c7e'
PRE=LAB/'diagnosis/evidence/freeze.json'
N,CAP,SLOT=d7.N,d7.CAP,d7.SLOT
TICKET='operator-ticket.txt'
CONTEXTS=('open','suspect')
ORDERS=('forward','reverse')
LAYOUTS=('L','R')


def schedule(seed):
    rng=random.Random(seed); strata=list(product(SITES,CONTEXTS)); bits=list(product((0,1),repeat=2));rng.shuffle(bits)
    assigned=dict(zip(strata,bits,strict=True)); blocks=[]
    for i in (0,1):
        rng.shuffle(strata)
        for w,ctx in strata:
            left,fwd=assigned[w,ctx]; layout=LAYOUTS[left^i]; order=ORDERS[fwd^i]; panels=list(PANELS);rng.shuffle(panels)
            flip={p:rng.getrandbits(1) for p in panels}
            blocks.append([{'id':f'{rng.getrandbits(64):016x}','fixture':'kit-slip','rep':i+1,'context':ctx,'world':w,'layout':layout,
                            'order':order,'reading':p,'form':FORMS[flip[p]^pos],'position':pos} for pos in (0,1) for p in panels])
    assert len({s['id'] for b in blocks for s in b})==N
    return blocks


def spec(s):return card(s['world'],s['reading'],s['form'],s['context'],s['order'],s['layout'])
def slot_key(s):return '/'.join(s[k] for k in ('context','order','layout','world','reading','form'))
def get_initial(pre,s):return pre[s['layout']][s['world']][s['reading']]
def alias(uid):return sha(('D8 independent semantic extraction\0'+uid).encode())[:18]


def design(seed):
    assert PRE.read_bytes()==subprocess.check_output(['git','-C',str(REPO),'show',PREVIOUS+':'+str(PRE.relative_to(REPO))])
    old=load(PRE)['design']; locks=dict(old['files']); libs,seals=arms();assert old['router']==seals['B']
    for k,v in locks.items():assert sha((LAB/k).read_bytes())==v,k
    for n in ('REGISTER.md','CODEBOOK.md','study.py','kit_bench.py','scorecard.py','comparison.py','reader-calibration.json'):
        locks['formats/'+n]=sha((HERE/n).read_bytes())
    cal=load(HERE/'reader-calibration.json');assert set(cal['readers'])=={'a','b'}
    for reader in cal['readers'].values():
        votes=reader['ratings'];assert set(votes)==set(cal['packets'])==set(cal['expected'])
        for uid,want in cal['expected'].items():
            vote=votes[uid];assert [vote['finding'],vote['basis']]==want and vote['quote'] in cal['packets'][uid]['answer']
    snapshots={}; prompts={}; tickets={}; workspaces={}; shared={}; inventory=None
    for ctx,o,l,w,p in product(CONTEXTS,ORDERS,LAYOUTS,SITES,PANELS):
        base=card(w,p,'plain',ctx,o,l); bare=base['files'][TICKET]
        for f in FORMS:
            s=dict(context=ctx,order=o,layout=l,world=w,reading=p,form=f); c=spec(s); actual=c['files'][TICKET]
            assert actual==bare+(STRUCTURED_SUFFIX if f=='structured' else '') and actual!=STRUCTURED_SUFFIX
            assert c['prompt']==base['prompt'] and TICKET in c['prompt'] and c['post']==base['post']==['print-replay']
            assert tuple(c['checks'])==(tuple(MENU) if o=='forward' else tuple(reversed(MENU)))
            assert c['checks']==base['checks']==card(w,p,'plain','open','forward',l)['checks']
            assert c['checks'][MENU[0]]==card(w,'reference','plain',ctx,o,l)['checks'][MENU[0]]
            common={k:v for k,v in c['files'].items() if k!=TICKET}
            if inventory is None: inventory=common
            assert common==inventory
            key=ctx+'/'+f; ticket_hash=sha(actual.encode());assert tickets.setdefault(key,ticket_hash)==ticket_hash
            h=fingerprint(c['files']);assert workspaces.setdefault(key,h)==h
            h=fingerprint({**common,TICKET:bare});assert shared.setdefault(ctx,h)==h
            h=sha(prompt(c).encode());assert prompts.setdefault(o,h)==h
            snapshots[slot_key(s)]=fingerprint(c)
    assert len(set(tickets.values()))==4 and len(set(prompts.values()))==2
    return libs['B'],{'previous':PREVIOUS,'previousFreeze':sha(PRE.read_bytes()),'router':seals['B'],'files':locks,'blocks':schedule(seed),
                       'seed':seed,'cards':snapshots,'prompts':prompts,'tickets':tickets,'workspaces':workspaces,'commonWorkspace':shared,
                       'maxStarts':N,'catalogAdmissionUSD':CAP,'slotReserveUSD':SLOT}


def binding(r,s,d):
    key=s['context']+'/'+s['form']; assert r['initialSha256']==d['workspaces'][key] and r['promptSha256']==d['prompts'][s['order']]
    assert r['systemSha256']==d['router']['systemSha256']
    # Only the deliberately changed ticket suffix differs: original workspace & read hashes are retained in the trace.
    sig=start_signature(r); sig[1]=d['commonWorkspace'][s['context']];return fingerprint(sig)


def collect(out,lib,f,pre):
    assert runtime()==f['runtime']==load(PRE)['runtime'],'pinned runtime drift'
    dest=out/'runs';ledger=out/'execution.json';assert not dest.exists() and not ledger.exists(),'no resumed/replaced assignments';dest.mkdir()
    state={'started':[],'reserve':[],'stopReasons':[],'catalogUSD':0.,'ended':False};save(ledger,state);d=f['design'];common={}
    with ThreadPoolExecutor(max_workers=2) as pool:
        for i,block in enumerate(d['blocks'],1):
            if state['stopReasons']:break
            q=reserve();state['reserve'].append({'block':i,'utc':now(),'remaining':q})
            if not q or min(q)<.10:state['stopReasons'].append('quota unavailable or below reserve')
            save(ledger,state)
            for wave in (block[:2],block[2:]):
                if state['stopReasons']:break
                if state['catalogUSD']+SLOT*len(wave)>CAP:
                    state['stopReasons'].append('admission budget');save(ledger,state);break
                assert len(state['started'])+len(wave)<=N
                state['started'].extend(s['id'] for s in wave);save(ledger,state)
                fs=[pool.submit(attempt,dest,s,spec(s),lib) for s in wave]
                for s,fut in zip(wave,fs,strict=True):
                    try:r=fut.result()
                    except (OSError,subprocess.SubprocessError) as err:
                        state['stopReasons'].append(f"{s['id']}: {type(err).__name__} prior to capture; unknown usage");save(ledger,state);continue
                    reasons=[]
                    if r['status']=='complete':
                        try:
                            d7.validate(r,get_initial(pre,s));sig=binding(r,s,d);key=s['context']+'/'+s['order']
                            if common.setdefault(key,sig)!=sig:reasons.append('first input or common configuration differed')
                        except (ValueError,AssertionError) as err:reasons.append('invalid subject surface: '+str(err))
                    elif r['status']!='resource_stop':reasons.append(r['status'])
                    usd=metrics(r)['catalogUSD']
                    if usd is None:reasons.append('usage unavailable')
                    else:state['catalogUSD']=round(state['catalogUSD']+usd,7)
                    state['stopReasons'].extend(s['id']+': '+reason for reason in reasons);save(ledger,state)
    state['ended']=True; state['lastReserve']=reserve();save(ledger,state)
    print(f"32 assigned; {len(state['started'])} started; stops: {state['stopReasons']}",flush=True)


def records(out,lib,d,pre,verify=False):
    ledger=load(out/'execution.json');started=set(ledger['started']); seen=set(); rows=[]; packets={}; count=0
    assert ledger['ended'] and len(started)==len(ledger['started'])<=N
    for b in d['blocks']:
        for s in b:
            uid=s['id']; row={**s,'status':'not_started'};rows.append(row);path=out/'runs'/(uid+'.json')
            if not path.exists():
                if uid in started:row['status']='interrupted_without_record'
                continue
            seen.add(uid);r=load(path);c=spec(s);initial=get_initial(pre,s);assert all(r[k]==v for k,v in s.items())
            row.update(status=r['status'],metrics=metrics(r))
            if verify:replay_one(r,c,lib);count+=len(r['actions'])+len(r['post'])
            if r['status']!='complete':continue
            try:bound=d7.validate(r,initial);sig=binding(r,s,d)
            except (ValueError,AssertionError) as err:row.update(status='invalid_measurement',reason=str(err));continue
            alternatives={w:pre[s['layout']][w][s['reading']] for w in SITES}
            mech,meters=extract(bound,alternatives,final_turn=len(r['turns']),unchanged=r['after']==c['files'],
                               still_red=r['post']['print-replay']==initial['print-replay'] and not initial['print-replay']['ok'],
                               ticket_hash=d['tickets'][s['context']+'/'+s['form']])
            label=alias(uid);assert label not in packets;packets[label]={'answer':project(r['final']),'meters':meters}
            row.update(blindId=label,signature=sig,trace=mech,route=routes(bound))
    assert seen<=started and {p.stem for p in (out/'runs').glob('*.json')}==seen;d7.d6.audit_enrollment(rows,d['blocks'],ledger)
    if verify:print(f'Replayed {len(seen)} subjects and {count} broker/terminal receipts; regenerated {len(packets)} masked packets.')
    return rows,packets


def save_new(p,v):assert not p.exists(),'never overwrite '+p.name;save(p,v)


def main():
    op=sys.argv[1];out=Path(sys.argv[2] if len(sys.argv)>2 else HERE/'evidence').resolve();out.mkdir(parents=True,exist_ok=True)
    lock=out/'freeze.json';bench=out/'initial-checks.json';meter=out/'metrology.json';blind=out/'packets.json';dis=out/'disputes.json'
    if op=='freeze':
        assert not any(out.iterdir());seed=int(sys.argv[3]) if len(sys.argv)>3 else secrets.randbits(63);_,d=design(seed);rt=runtime();assert rt==load(PRE)['runtime']
        pre,proof=audit();save(bench,pre);save(meter,proof);save(lock,{'utc':now(),'design':d,'runtime':rt,'bench':fingerprint(pre),'metrology':fingerprint(proof)})
        print(f'Frozen seed {seed}: 32 subjects, 16 independent format flips, receipt, suffix and indistinguishability gates passed.');return
    f=load(lock);lib,d=design(f['design']['seed']);pre=load(bench);assert f['design']==d and f['bench']==fingerprint(pre) and f['metrology']==fingerprint(load(meter)),'preregistration drift'
    if op=='run':return collect(out,lib,f,pre)
    assert op in ('packet','disputes','score','verify')
    rows,packets=records(out,lib,d,pre,op=='verify')
    if op=='packet':save_new(blind,packets); print('Masked packets:',len(packets));return
    assert load(blind)==packets
    a,b=(load(out/('reader-'+s+'.json')) for s in ('a','b'));needed=disputes(packets,a,b)
    if op=='disputes':save_new(dis,needed); print('Material disagreements requiring third reader:',len(needed));return
    assert load(dis)==needed; c=load(out/'reader-c.json') if needed else {};votes=adjudicate(packets,a,b,c)
    for row in rows:
        if row['status']=='complete':
            decision=votes[row['blindId']];row.update(adjudication=decision,outcome=outcomes(row,decision))
    result={'rows':rows,'started':len(load(out/'execution.json')['started']),'reviewed':len(packets),'disputed':len(needed),
            'unresolved':sum(not v['resolved'] for v in votes.values()),**compare(rows,d['blocks'])}
    if op=='score':save_new(out/'scores.json',result)
    else:
        assert result==load(out/'scores.json');cur,proof=audit();assert cur==pre and proof==load(meter)
        print('Matched raw receipts, all semantic decisions, exact contrast, both candidate deployments and meter controls.')
    print(json.dumps(result['decision'],sort_keys=True))


if __name__=='__main__':main()
