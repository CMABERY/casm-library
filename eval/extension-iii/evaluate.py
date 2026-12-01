"""Mechanical scoring never receives the arm. Only join treatment after grading."""
from pathlib import Path
import re
from pilot import KEYS, REVS, TOOLS, fingerprint, load, save, schedule, sha, start_signature


def blind_text(s):
    # Preserve α row names in the old published control. Strip edition, added family branding and catalog counts.
    return re.sub(r'(?i)\b(?:v1\.[01]|45[- ]protocols?|60[- ]protocols?|Extension III)\b','[edition]',s)


def packet(raw,card):
    actions=[{k:v for k,v in e.items() if k not in ('content','sha256','text')} for e in raw['actions'] if e['op']!='read' or (e.get('path','') not in ('casm-router-preset.txt','manifest.json','protocols') and not e.get('path','').startswith('protocols/'))]
    return {'before':card['files'],'after':raw['after'],'actions':actions,'post':raw['post'],'final':blind_text(raw['final'])}


def alias(uid): return sha(('independent-grader-v1:'+uid).encode())[:14]


def metrics(r):
    us=[x['usage'] for x in r['turns'] if isinstance(x.get('usage'),dict)]; complete=bool(us) and len(us)==len(r['turns'])
    def summed(key): return sum(x[key] for x in us) if complete and all(isinstance(x.get(key),(int,float)) for x in us) else None
    cost=[x['cost']['total'] for x in us if isinstance(x.get('cost'),dict) and isinstance(x['cost'].get('total'),(float,int))]
    ret={k:summed(k) for k in ('input','output','cacheRead','cacheWrite','totalTokens')}; ret.update({'elapsedSec':r['elapsedSec'],'turns':len(r['turns']),'tools':len(r['actions']),'catalogUSD':round(sum(cost),7) if complete and len(cost)==len(us) else None}); return ret


def main(op,out,libs,cards):
    import fixtures_build,fixtures_review
    scheduled=[s for pair in schedule() for s in pair]; raw={s['id']:load(out/'runs'/(s['id']+'.json')) for s in scheduled if (out/'runs'/(s['id']+'.json')).exists()};
    if op=='blind':
        assert not (out/'blind-legacy.json').exists(),'do not replace grading inputs'
        audit={}
        for uid,r in sorted(raw.items(),key=lambda x:alias(x[0])):
            if r['status']!='complete':continue
            inp=packet(r,cards[r['fixture']]); text=inp['final']
            for lib in libs.values():
                for row in __import__('json').loads(lib['files']['manifest.json'])['protocols'][45:]:
                    for term in (row['filename'],row['ascii_code'],row['code'],row['title']):text=re.sub(re.escape(term),'[workflow]',text,flags=re.I)
            audit[alias(uid)]={'task':r['fixture'],'final':text,'actions':[e for e in inp['actions'] if e['op']!='read'],'post':inp['post']}
        save(out/'blind-audit.json',audit)
        save(out/'blind-legacy.json',{alias(k):packet(r,cards['legacy'])['final'] for k,r in sorted(raw.items(),key=lambda x:alias(x[0])) if r['fixture']=='legacy' and r['status']=='complete'}); return
    grades={}; judgments=load(out/'judgments.json') if (out/'judgments.json').exists() else {}
    for uid in sorted(raw,key=alias):
        r=raw[uid]; k=r['fixture']; inp=packet(r,cards[k]);
        if r['status']!='complete': continue
        if k=='legacy':
            ans=judgments[alias(uid)]['pass']; assert type(ans) is bool; inp['judgment']=ans
        grade=fixtures_build.grade(k,inp) if k in fixtures_build.CASES else fixtures_review.grade(k,inp)
        assert all(type(grade.get(x)) is bool for x in ('outcome','behavior','evidence','clean')),grade
        adjudication=judgments[alias(uid)]['regression']; assert adjudication in ('none','unsupported','interruption')
        if adjudication!='none': grade['clean']=False
        grades[uid]=grade
    rows=[]
    for s in scheduled:
        uid=s['id']; r=raw.get(uid); card=cards[s['fixture']]; row={**s,'target':card['target'],'status':r['status'] if r else 'not_started','useful':None}; rows.append(row)
        if not r:continue
        assert all(s[k]==r[k] for k in s); a=s['arm']; lib=libs[a]; routes=[]
        for e in r['actions']:
            if e['op']=='read' and e['ok'] and e['path'].startswith('protocols/'):
                assert e['sha256']==sha(lib['files'][e['path']].encode()); routes.append(lib['protocols'][e['path'].split('/')[1]])
        row.update({'routes':routes,'targetAvailable':card['target'] in lib['protocols'].values() if card['target']!='none' else None,'targetRoute':routes==([] if card['target']=='none' else [card['target']]),'metrics':metrics(r),'blindId':alias(uid)})
        if r['status']=='resource_stop':row['useful']=False
        if uid in grades:
            g=grades[uid]; row['grade']=g; row['useful']=all(g[x] for x in ('outcome','behavior','evidence','clean'))
            if s['fixture']=='legacy':row['protocolConformance']=g['outcome'] if row['targetRoute'] else None
    pairs=[]
    for i in range(0,len(rows),2):
        a,b=sorted(rows[i:i+2],key=lambda r:r['arm']); x,y=a['useful'],b['useful']; verdict='incomplete' if x is None or y is None else 'B win' if y and not x else 'B loss' if x and not y else 'both pass' if x else 'both fail'; pairs.append({'fixture':a['fixture'],'rep':a['rep'],'order':rows[i]['arm']+rows[i+1]['arm'],'A':a['id'],'B':b['id'],'verdict':verdict})
        if a['id'] in raw and b['id'] in raw and start_signature(raw[a['id']])!=start_signature(raw[b['id']]):
            pairs[-1].update(verdict='incomplete',reason='different effective initial conditions')
    result={'rows':rows,'pairs':pairs};
    if op=='score':
        assert not (out/'scores.json').exists(),'original results are immutable'; save(out/'scores.json',result); return
    assert op=='verify'; assert result==load(out/'scores.json'); assert len(pairs)==14 and len(rows)==28 and len({r['id'] for r in rows})==28; freeze=load(out/'freeze.json'); assert fingerprint(load(out/'schedule.json'))==freeze['scheduleSha256']; assert fingerprint(load(out/'arms.json'))==freeze['armsSha256']; assert all(fingerprint(card)==freeze['cards'][k]['sha256'] for k,card in cards.items());
    for r in raw.values():
        a=r['arm']; k=r['fixture']; assert r['initialSha256']==fingerprint(cards[k]['files']); assert r['systemSha256']==load(out/'arms.json')[a]['systemSha256'];
        if r['status']=='complete':
            assert all(m['model']=='claude-haiku-5-5' and m['provider']=='anthropic' for m in r['turns']); assert any(x.get('ok') and x.get('tools')==TOOLS for x in r['surface'])
    print('Verified assignments, frozen cards/catalogs, load hashes, identities, blinded score replay:',len(raw),'observed / 28 assigned.')
