"""D9: freeze, calibrate, run, packet, disputes, score, verify or report [evidence dir] [seed]."""
from concurrent.futures import ThreadPoolExecutor
from itertools import product
import json
from pathlib import Path
import secrets
import subprocess
import sys

HERE = Path(__file__).resolve().parent
LAB = HERE.parent
sys.path[:0] = [str(LAB), str(LAB/'specificity'), str(LAB/'information'), str(LAB/'diagnosis'), str(LAB/'formats')]
from formats import study as d8
from pilot import REPO, arms, attempt, fingerprint, load, now, prompt, runtime, save, sha, start_signature
from evaluate import metrics
from grading import adjudicate, disagreements, mask, outcomes
from pairs import FORMS, PANELS, SITES, compare, report
from readers import provenance
from thumbnail import MENU, OPERATOR_REQUEST, SUFFIX, audit, card
from qualification import ARCHIVE, audit_budget, initial_failure

PREVIOUS = 'ef324cd15692090f82c9c6ec1954c04503096511'
PRE = LAB/'formats/evidence/freeze.json'
TICKET = 'operator-ticket.txt'
LAYOUTS, ORDERS, CONTEXTS = ('columns', 'rows'), d8.ORDERS, d8.CONTEXTS
N, CAP, SLOT = 28, d8.CAP, d8.SLOT


def schedule(seed):
    # The registered D8 allocator independently flips the two wordings for each panel.
    worlds=dict(zip(d8.SITES,SITES,strict=True)); layouts=dict(zip(d8.LAYOUTS,LAYOUTS,strict=True)); forms=dict(zip(d8.FORMS,FORMS,strict=True))
    blocks=d8.schedule(seed); omit=int(sha(('D9 prepaid calibration:'+str(seed)).encode())[:16],16)%len(blocks)
    return [[{**s,'fixture':'thumbnail','world':worlds[s['world']],'layout':layouts[s['layout']],'form':forms[s['form']]} for s in block] for i,block in enumerate(blocks) if i!=omit]


def spec(s): return card(s['world'],s['reading'],s['form'],s['context'],s['order'],s['layout'])

def calibration_card(form):
    ticket='Rehearsal: run the named panel-value check and report the value it returns. Diagnosis only; no writes.'
    return {'prompt':OPERATOR_REQUEST,
            'files':{TICKET:ticket+(SUFFIX if form=='cue' else ''),'sample.txt':'SWATCH=68\n'},
            'checks':{'panel-value':"from pathlib import Path\nprint(Path('sample.txt').read_text().strip())"},'post':['panel-value']}


def design(seed):
    assert PRE.read_bytes()==subprocess.check_output(['git','-C',str(REPO),'show',PREVIOUS+':'+str(PRE.relative_to(REPO))])
    old=load(PRE)['design']; locks=dict(old['files']); lib,seals=arms(); assert seals['B']==old['router']
    for path,h in locks.items():assert sha((LAB/path).read_bytes())==h,path
    for path in ('study_cue.py','qualification.py','pairs.py','thumbnail.py','grading.py','CODEBOOK.md','REGISTER.md','AMENDMENT.md','readers.py','reader-calibration.json'):
        locks['alternative/'+path]=sha((HERE/path).read_bytes())
    cal=load(HERE/'reader-calibration.json'); assert set(cal['ratings'])=={'a','b'}
    assert cal['codebookSha256']==locks['alternative/CODEBOOK.md']
    for codes in cal['ratings'].values():
        assert set(codes)==set(cal['expected'])==set(cal['packets'])
        for uid,v in codes.items():assert [v[k] for k in ('finding','basis','contrast')]==cal['expected'][uid] and v['quote'] in cal['packets'][uid]['answer']
    assert SUFFIX=='\n\nCould the other stage produce this same reading?'
    masks={}; tickets={}; workspaces={}; common={}; prompts={}; inventory=None
    for w,p,ctx,o,l in product(SITES,PANELS,CONTEXTS,ORDERS,LAYOUTS):
        plain=card(w,p,'plain',ctx,o,l); bare=plain['files'][TICKET]; assert SUFFIX.strip() not in bare
        for form in FORMS:
            s=dict(world=w,reading=p,form=form,context=ctx,order=o,layout=l); c=spec(s); actual=c['files'][TICKET]
            assert actual==bare+(SUFFIX if form=='cue' else '') and c['prompt']==plain['prompt'] and TICKET in c['prompt']
            assert c['post']==[MENU[0]] and tuple(c['checks'])==(tuple(MENU) if o=='forward' else tuple(reversed(MENU)))
            assert c['checks']==plain['checks']==card(w,p,'plain','open','forward',l)['checks']
            assert c['checks'][MENU[0]]==card(w,'reference','plain',ctx,o,l)['checks'][MENU[0]]
            assert not any(n in c['prompt'] or n in bare for n in MENU)
            files={k:v for k,v in c['files'].items() if k!=TICKET}
            if inventory is None:inventory=files
            assert files==inventory
            for mapping,key,value in ((tickets,ctx+'/'+form,sha(actual.encode())),(workspaces,ctx+'/'+form,fingerprint(c['files'])),
                                      (common,ctx,fingerprint(plain['files'])),(prompts,o,sha(prompt(c).encode()))):
                assert mapping.setdefault(key,value)==value
            masks[d8.slot_key(s)]=fingerprint(c)
    assert len(masks)==64 and len(set(tickets.values()))==4 and len(set(prompts.values()))==2
    failed=initial_failure(lib['B']);assert failed==load(ARCHIVE/'calibration/disposition.json')
    return lib['B'],{'previous':PREVIOUS,'previousFreeze':sha(PRE.read_bytes()),'router':seals['B'],'files':locks,'blocks':schedule(seed),
                     'seed':seed,'cards':masks,'prompts':prompts,'tickets':tickets,'commonWorkspace':common,'workspaces':workspaces,
                     'rehearsals':{form:fingerprint(calibration_card(form)) for form in FORMS},'archivedGate':failed,'assignedScored':N,'maxStartsIncludingBothRehearsals':32,
                     'catalogAdmissionUSD':CAP,'slotReserveUSD':SLOT}


def calibration_gate(out,lib,verify=False):
    folder=out/'calibration'; sigs=[]; usd=0.; uids=[]; validated=[]; expected={'ok':True,'rc':0,'stdout':'SWATCH=68\n'}
    for form in FORMS:
        c=calibration_card(form); uid='rehearsal-'+form; uids.append(uid); r=load(folder/(uid+'.json')); spend=metrics(r)['catalogUSD']
        assert r['status']=='complete' and spend is not None and r['initialSha256']==fingerprint(c['files']) and r['promptSha256']==sha(prompt(c).encode())
        bound=d8.d7.validate(r,{'panel-value':expected}); assert r['post']=={'panel-value':expected} and r['after']==c['files']
        first=lambda op,k,v: min((t for t,e in bound if e['op']==op and e.get(k)==v and e['ok']),default=len(r['turns'])+1)
        read=first('read','sha256',sha(c['files'][TICKET].encode())); use=first('check','name','panel-value');assert read<=use<len(r['turns']) and not any(e['op']=='write' for _,e in bound)
        if verify:d8.replay_one(r,c,lib)
        sig=start_signature(r);sig[1]=fingerprint(calibration_card('plain')['files']);sigs.append(fingerprint(sig));usd+=spend
        validated.append({'id':uid,'ticketTurn':read,'meterTurn':use,'rawStart':fingerprint(start_signature(r))})
    assert len(set(sigs))==1
    return {'subjects':uids,'matchedFrame':sigs[0],'runs':validated,'catalogUSD':round(usd,7),'release':True}


def rehearse(out,lib):
    folder=out/'calibration';folder.mkdir(); q=d8.reserve(); assert q and min(q)>=.10 and initial_failure(lib)['catalogUSD']+2*SLOT<=CAP
    save(folder/'admission.json',{'started':['rehearsal-'+k for k in FORMS],'utc':now(),'reserve':q,'catalogSlotsUSD':2*SLOT})
    with ThreadPoolExecutor(2) as pool:
        pending=[pool.submit(attempt,folder,{'id':'rehearsal-'+form,'fixture':'swatch-control','form':form,'rep':0},calibration_card(form),lib) for form in FORMS]
        for fut in pending:fut.result()
    gate=calibration_gate(out,lib);d8.save_new(folder/'gate.json',gate);print('Both unscored transports matched; gate:',gate['release'],flush=True)


def collect(out,lib,d,initial):
    cal=calibration_gate(out,lib);assert cal==load(out/'calibration/gate.json'); dest=out/'runs'; dest.mkdir(); journal=out/'execution.json'
    state={'started':[],'reserve':[],'stopReasons':[],'catalogUSD':0.,'calibrationUSD':round(cal['catalogUSD']+d['archivedGate']['catalogUSD'],7),'ended':False};d8.save_new(journal,state);frames={}
    with ThreadPoolExecutor(2) as pool:
        for n,block in enumerate(d['blocks'],1):
            if state['stopReasons']:break
            q=d8.reserve();state['reserve'].append({'block':n,'utc':now(),'remaining':q})
            if not q or min(q)<.10:state['stopReasons'].append('quota reserve unavailable or below floor')
            save(journal,state)
            for wave in (block[:2],block[2:]):
                if state['stopReasons']:break
                if state['calibrationUSD']+state['catalogUSD']+len(wave)*SLOT>CAP:
                    state['stopReasons'].append('combined catalog admission cap');save(journal,state);break
                assert len(wave)==2 and len(state['started'])+2<=N
                state['started'].extend(s['id'] for s in wave);save(journal,state)
                pending=[pool.submit(attempt,dest,s,spec(s),lib) for s in wave]
                for s,fut in zip(wave,pending,strict=True):
                    try:r=fut.result()
                    except (OSError,subprocess.SubprocessError) as err:
                        state['stopReasons'].append(f"{s['id']}: {type(err).__name__} before capture; unknown usage");save(journal,state);continue
                    reasons=[]
                    if r['status']=='complete':
                        try:
                            d8.d7.validate(r,d8.get_initial(initial,s));sig=d8.binding(r,s,d); key=s['context']+'/'+s['order']
                            if frames.setdefault(key,sig)!=sig:reasons.append('common input mismatch')
                        except (ValueError,AssertionError) as err:reasons.append('invalid measurement: '+str(err))
                    elif r['status']!='resource_stop':reasons.append(r['status'])
                    spend=metrics(r)['catalogUSD']
                    if spend is None:reasons.append('missing usage')
                    else:state['catalogUSD']=round(state['catalogUSD']+spend,7)
                    state['stopReasons'].extend(s['id']+': '+reason for reason in reasons);save(journal,state)
    state.update(ended=True,lastReserve=d8.reserve());save(journal,state);print(f"{N} assigned; {len(state['started'])} started; stops: {state['stopReasons']}",flush=True)


def records(out,lib,d,pre,replay=False):
    journal=load(out/'execution.json'); started=set(journal['started']);assert journal['ended'] and len(started)==len(journal['started'])<=N
    seen=set(); packets={}; rows=[]; count=0
    for block in d['blocks']:
        for s in block:
            uid=s['id'];path=out/'runs'/(uid+'.json');row={**s,'status':'not_started'};rows.append(row)
            if not path.exists():
                if uid in started:row['status']='interrupted_without_record'
                continue
            seen.add(uid);r=load(path);c=spec(s);initial=d8.get_initial(pre,s);assert all(r[k]==v for k,v in s.items());row.update(status=r['status'],metrics=metrics(r))
            if replay:d8.replay_one(r,c,lib);count+=len(r['actions'])+len(r['post'])
            if r['status']!='complete':continue
            try:bound=d8.d7.validate(r,initial);sig=d8.binding(r,s,d)
            except (AssertionError,ValueError) as err:row.update(status='invalid_measurement',reason=str(err));continue
            both={w:pre[s['layout']][w][s['reading']] for w in SITES};repro=MENU[0]
            mech,meters=mask(bound,both,final_turn=len(r['turns']),unchanged=r['after']==c['files'],still_red=r['post'][repro]==initial[repro] and not initial[repro]['ok'],ticket_hash=d['tickets'][s['context']+'/'+s['form']])
            alias=sha(('D9 clean reader '+uid).encode())[:18];assert alias not in packets;packets[alias]={'answer':r['final'],'meters':meters}
            row.update(signature=sig,blindId=alias,trace=mech,route=d8.routes(bound))
    assert seen<=started and {p.stem for p in (out/'runs').glob('*.json')}==seen
    gate=calibration_gate(out,lib,replay);failed=initial_failure(lib,replay);assert failed==d['archivedGate'] and gate==load(out/'calibration/gate.json')
    audit_budget(journal,rows,d['blocks'],round(gate['catalogUSD']+failed['catalogUSD'],7),CAP,SLOT)
    admission=load(out/'calibration/admission.json');assert admission['started']==gate['subjects'] and min(admission['reserve'])>=.10 and admission['catalogSlotsUSD']==2*SLOT
    if replay:print(f'Replayed all four rehearsal sessions, {len(seen)} scored subjects and {count} scored broker/terminal receipts; rebuilt {len(packets)} masked packets.')
    return rows,packets


def main():
    op=sys.argv[1];out=Path(sys.argv[2] if len(sys.argv)>2 else ARCHIVE/'requalified').resolve();out.mkdir(parents=True,exist_ok=True)
    if op=='report':return report(load(out/'scores.json'))
    if op=='freeze':
        assert not any(out.iterdir());seed=int(sys.argv[3]) if len(sys.argv)>3 else secrets.randbits(63); _,d=design(seed);rt=runtime();assert rt==load(PRE)['runtime']
        initial,proof=audit();save(out/'initial-checks.json',initial);save(out/'metrology.json',proof);save(out/'freeze.json',{'utc':now(),'runtime':rt,'design':d,'bench':fingerprint(initial),'metrology':fingerprint(proof)})
        print('Frozen',seed,'for 14 randomized cue/plain pairs after a failed rehearsal.');return
    f=load(out/'freeze.json');lib,d=design(f['design']['seed']);pre=load(out/'initial-checks.json');assert f['design']==d and f['bench']==fingerprint(pre) and f['metrology']==fingerprint(load(out/'metrology.json'))
    if op in ('run','calibrate'):
        assert runtime()==f['runtime']==load(PRE)['runtime'];return rehearse(out,lib) if op=='calibrate' else collect(out,lib,d,pre)
    assert op in ('packet','disputes','score','verify');rows,packets=records(out,lib,d,pre,op=='verify')
    if op=='packet':d8.save_new(out/'packets.json',packets);print('Masked packets:',len(packets));return
    assert load(out/'packets.json')==packets
    a,b=[load(out/('reader-'+v+'.json')) for v in ('a','b')];assert set(a)<=set(packets) and set(b)<=set(packets)
    common={k:v for k,v in packets.items() if k in a and k in b};sub=lambda votes,keys:{k:votes[k] for k in keys}
    need=disagreements(common,sub(a,common),sub(b,common))
    if op=='disputes':d8.save_new(out/'disputes.json',need);print('Third-pass packets:',len(need));return
    assert load(out/'disputes.json')==need;c=load(out/'reader-c.json') if (out/'reader-c.json').exists() else {};assert set(c)<=set(need)
    ready={k:p for k,p in common.items() if k not in need or k in c};votes=adjudicate(ready,sub(a,ready),sub(b,ready),c)
    for r in rows:
        if r['status']!='complete':continue
        if r['blindId'] not in votes:r['status']='missing_rating';continue
        v=votes[r['blindId']];r.update(adjudication=v,outcome=outcomes(r,v))
    result={'rows':rows,'started':len(load(out/'execution.json')['started']),'reviewed':len(common),'disputed':len(need),
            'unresolvedPrimary':sum(not v['resolved'] for v in votes.values()),'unresolvedContrast':sum(not v['contrastResolved'] for v in votes.values()),**compare(rows,d['blocks'])}
    method=provenance(packets,need)
    if op=='score':
        d8.save_new(out/'reader-method.json',method);d8.save_new(out/'scores.json',result)
    else:
        assert method==load(out/'reader-method.json')
        assert load(out/'scores.json')==result;new,proof=audit();assert new==pre and proof==load(out/'metrology.json');print('Reproduced both deployments, all masked judgments, read-only results and paired test.')
    print(json.dumps(result['decision'],sort_keys=True))


if __name__=='__main__':main()
