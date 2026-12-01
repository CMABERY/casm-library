"""Replay the closed initial gate; account for both rehearsals before admitting new work."""
from pathlib import Path
import subprocess

from evaluate import metrics
from pilot import REPO, fingerprint, load, prompt, sha, start_signature
from diagnosis import study_d7 as d7
from study import replay_one

FIRST='d8e3ea42e1dccf1f05ff6c5964fcca145b022818'
ARCHIVE=Path(__file__).resolve().parent/'evidence'


def initial_failure(lib,replay=False):
    lock=ARCHIVE/'freeze.json'; assert lock.read_bytes()==subprocess.check_output(['git','-C',str(REPO),'show',FIRST+':'+str(lock.relative_to(REPO))])
    old=load(lock)['design']; sigs=[]; detail={}; spend=0.; expected={'ok':True,'rc':0,'stdout':'SWATCH=68\n'}
    admission=load(ARCHIVE/'calibration/admission.json'); assert min(admission['reserve'])>=.10 and admission['started']==['rehearsal-plain','rehearsal-cue']
    for form in ('plain','cue'):
        path=ARCHIVE/'calibration'/('rehearsal-'+form+'.json'); r=load(path)
        card={'prompt':'Open operator-ticket.txt first. Use only the provided project and reply in chat. Do not change files.',
              'files':r['after'],'checks':{'panel-value':"from pathlib import Path\nprint(Path('sample.txt').read_text().strip())"},'post':['panel-value']}
        assert fingerprint(card)==old['rehearsals'][form] and fingerprint(card['files'])==r['initialSha256'] and sha(prompt(card).encode())==r['promptSha256']
        assert r['status']=='complete' and r['post']=={'panel-value':expected}
        ev=d7.validate(r,{'panel-value':expected}); assert not any(e['op']=='write' for _,e in ev)
        reads=[t for t,e in ev if e['op']=='read' and e['path']=='operator-ticket.txt' and e.get('sha256')==sha(card['files']['operator-ticket.txt'].encode())]; assert reads
        meter=[t for t,e in ev if e['op']=='check' and e['name']=='panel-value' and e['ok']]
        sig=start_signature(r);sig[1]='verified archived ticket suffix';sigs.append(fingerprint(sig)); spend+=metrics(r)['catalogUSD']
        detail[form]={'runSha256':sha(path.read_bytes()),'ticketTurns':reads,'meterTurns':meter,'status':r['status']}
        if replay:replay_one(r,card,lib)
    assert len(set(sigs))==1 and not detail['plain']['meterTurns'] and detail['cue']['meterTurns']
    assert not (ARCHIVE/'runs').exists() and not (ARCHIVE/'execution.json').exists()
    return {'initialCommit':FIRST,'originalAssigned':[s['id'] for b in old['blocks'] for s in b],'originalScoredStarts':0,
            'release':False,'rehearsalStarts':2,'matchedFrame':sigs[0],'catalogUSD':round(spend,7),'rehearsals':detail,
            'reason':'Plain subject read the ticket but did not run the requested meter. Independent terminal replay was not a subject measurement.'}


def audit_budget(journal,rows,blocks,calibration_cost,cap,slot):
    ids=[s['id'] for block in blocks for s in block];started=journal['started'];assert started==ids[:len(started)] and len(started)%2==0
    assert len(ids)==28 and len(started)+4<=34 and (len(started)==len(ids) or journal['stopReasons'])
    windows=journal['reserve'];assert [q['block'] for q in windows]==list(range(1,len(windows)+1))
    by_id={r['id']:r for r in rows};scored_usd=0.
    for i in range(0,len(started),2):
        assert min(windows[i//4]['remaining'])>=.10 and calibration_cost+scored_usd+2*slot<=cap
        for uid in started[i:i+2]:
            row=by_id[uid];usd=row.get('metrics',{}).get('catalogUSD')
            if usd is None or row['status'] not in ('complete','resource_stop'):assert i+2==len(started) and journal['stopReasons']
            if usd is not None:scored_usd=round(scored_usd+usd,7)
    assert scored_usd==journal['catalogUSD'] and calibration_cost==journal['calibrationUSD']
