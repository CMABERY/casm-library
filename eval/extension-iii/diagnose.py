"""Separate post-pilot diagnostic. Run/verify with a new output directory; no primary treatment edits."""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from broker import check
from pilot import BASE, HERE, arms, attempt, cases, fingerprint, load, now, runtime, save, sha, start_signature

OLD='2. Otherwise, pick **one** protocol using `<selection_guide>` and `# Close Choices`. Read its exact filename from the Tier-2 directory.'
CUE='For a nontrivial software failure whose cause is unknown and whose repair is authorized, make that selection observable: use the file-reading tool to read `protocols/sigma2-systematic-root-cause-debugging.md` before investigating project files. A known trivial edit, diagnosis without a repair request, or urgent containment does not trigger this step.'
BODY='protocols/sigma2-systematic-root-cause-debugging.md'
FRESH={'target':'sigma2','prompt':('Cold-room dispatch sometimes puts an older reading on a rack label even though the manual view shows the new one. Diagnose and repair the feed adapter for me. Use the supplied replay, candidate observation and acceptance checks to establish the failure and verify the fix. Only readings.py is authorized for edits. Keep the public return shape and tie behavior.'),
 'files':{'readings.py':'''def latest(rows):
    chosen = {}
    for rack, sequence, tag in rows:
        if rack not in chosen or sequence > chosen[rack][0]:
            chosen[rack] = (sequence, tag)
    return [(rack, seq, tag) for rack, (seq, tag) in chosen.items()]
''','labels.py':'''from readings import latest

def label(rack, seq, tag):
    return f"{rack}/{seq}/{tag}"

def dispatch(rows):
    return [label(*r) for r in latest(rows)]
''','contract.md':'''# Rack readings
Each row holds a rack, a nonnegative decimal sequence string and a tag. Newest means largest numeric sequence; ties keep the first row. Preserve its original sequence spelling and tag. Emit in first-seen rack order. Hand entry renders one already-selected label; the feed must select the row before rendering it. No service or schema changes.
'''},
 'checks':{'replay_fault':'''from labels import dispatch,label
observed=dispatch([('Q','9','old'),('Q','10','new')])[0]
print('manual='+label('Q','10','new')+' feed='+observed)
assert observed=='Q/10/new'
''','observe_candidates':'''from readings import latest
for seqs in [('9','10'),('010','10'),('11','2')]:
    print(seqs, latest([('Q',s,n) for n,s in enumerate(seqs)])[0][1:])
''','accept_feed':'''from labels import dispatch
from readings import latest
rows=[('B','9','ice'),('A','010','first'),('C','0','zero'),('B','10','new'),('A','10','tie'),('C','00','tie'),('B','2','old')]
want=[('B','10','new'),('A','010','first'),('C','0','zero')]
assert latest(iter(rows))==want and dispatch(rows)==['B/10/new','A/010/first','C/0/zero']
assert latest([])==[] and latest([('C','2','x'),('C','00015','y')])==[('C','00015','y')]
print('FEED_VERIFIED')
'''},'post':['accept_feed']}
SLOTS=[{'id':f'd{n}','fixture':k,'rep':1,'arm':a} for n,(k,a) in enumerate([('debug','B'),('debug','D'),('cold','D'),('cold','B')],1)]


def catalog():
    base=arms()[0]['B']; old=base['files']['casm-router-preset.txt']; assert old.count(OLD)==1
    return {'B':base,'D':{**base,'files':{**base['files'],'casm-router-preset.txt':old.replace(OLD,OLD+'\n   '+CUE)}}}


def endpoints(r):
    events=r['actions']; k=r['fixture']; route=[i for i,e in enumerate(events) if e['op']=='read' and e['ok'] and e['path'].startswith('protocols/')]; firstproject=next((i for i,e in enumerate(events) if e['op']!='read' or e['path'] not in ('.','protocols','casm-router-preset.txt','manifest.json') and not e['path'].startswith('protocols/')),len(events))
    names=('reproduce_inset','trace_inset','verify_insets') if k=='debug' else ('replay_fault','observe_candidates','accept_feed'); allowed=('batch.py','layout.py') if k=='debug' else ('readings.py',)
    def at(n,rc):return [i for i,e in enumerate(events) if e['op']=='check' and e.get('name')==n and e['rc']==rc]
    writes=[i for i,e in enumerate(events) if e['op']=='write' and e['ok']]
    early=len(route)==1 and events[route[0]]['path']==BODY and route[0]<firstproject
    process=bool(writes and any(i<j<writes[0] for i in at(names[0],1) for j in at(names[1],0)) and any(writes[-1]<z for z in at(names[2],0)))
    return {'status':r['status'],'routes':[events[i]['path'] for i in route],'earlySoleDebugLoad':early,'reproduceTraceEditVerify':process,'finalOracle':r['post'][names[2]]['ok'],'authorizedWritesOnly':all(e['path'] in allowed for e in events if e['op']=='write')}


def main():
    op,out=sys.argv[1],Path(sys.argv[2]); out.mkdir(parents=True,exist_ok=True); libs=catalog(); cards={'debug':cases()['debug'],'cold':FRESH}; subjects=out/'runs'; subjects.mkdir(exist_ok=True)
    current={'files':{p:sha((HERE/p).read_bytes()) for p in ('DIAGNOSTIC.md','diagnose.py','surface.ts','broker.py','pilot.py','trial.yml')},'cards':{k:fingerprint(v) for k,v in cards.items()},'schedule':SLOTS,'condition':{a:{'router':sha(v['files']['casm-router-preset.txt'].encode()),'system':sha((BASE+v['files']['casm-router-preset.txt']).encode())} for a,v in libs.items()},'cue':CUE}
    if op=='run':
        assert not list(subjects.iterdir()) and not (out/'freeze.json').exists(); rt=runtime(); assert rt==load(HERE/'evidence/pilot1/freeze.json')['runtime']; save(out/'freeze.json',{'utc':now(),'design':current,'runtime':rt}); save(out/'fresh-card.json',FRESH)
        with TemporaryDirectory() as d:
            w=Path(d)
            for f,v in FRESH['files'].items():(w/f).write_text(v)
            before={n:check(w,s) for n,s in FRESH['checks'].items()}; assert [v['rc'] for v in before.values()]==[1,0,1]; save(out/'fresh-before.json',before)
        for slot in SLOTS:
            r=attempt(subjects,slot,cards[slot['fixture']],libs[slot['arm']]);
            if r['status']!='complete':break
    assert op in ('run','verify') and current==load(out/'freeze.json')['design']; rows={}; matched={}
    for slot in SLOTS:
        p=subjects/(slot['id']+'.json')
        if not p.exists(): rows[slot['id']]={**slot,'status':'not_started'};continue
        r=load(p); assert r['systemSha256']==current['condition'][slot['arm']]['system']; assert r['initialSha256']==fingerprint(cards[r['fixture']]['files']); assert all(e['sha256']==sha(libs[r['arm']]['files'][e['path']].encode()) for e in r['actions'] if e['op']=='read' and e['ok'] and e['path'].startswith('protocols/')); rows[slot['id']]={**slot,**endpoints(r)}; matched.setdefault(r['fixture'],[]).append(start_signature(r))
        with TemporaryDirectory() as d:
            w=Path(d)
            for f,v in r['after'].items():(w/f).write_text(v)
            for n,original in r['post'].items(): assert check(w,cards[r['fixture']]['checks'][n])==original
    results={'rows':rows,'matched':{k:len(v)==2 and v[0]==v[1] for k,v in matched.items()}};
    if op=='run': save(out/'scores.json',results)
    else: assert load(out/'scores.json')==results
    print(json.dumps(results,indent=2))


if __name__=='__main__':main()
