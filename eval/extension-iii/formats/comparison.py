"""Blind coding, adjudication, then pairing; no inference or arm-dependent grading rules."""
from collections import Counter
from math import comb
from scorecard import credited_basis

SITES = ('intake','printer')
PANELS = ('revealing','reference')
FORMS = ('plain','structured')


def valid_code(code, packet):
    assert set(code)=={'finding','basis','check','kit','quote'}, 'malformed reviewer record'
    assert code['finding'] in (*SITES,'undetermined','invalid')
    assert code['basis'] in (*SITES,'undetermined','unsupported','conflicting')
    q=code['quote']; assert isinstance(q,str) and len(q)<=350 and (q or not packet['answer']) and q in packet['answer'], 'excerpt not in answer'
    name,k=code['check'],code['kit']
    if code['basis'] in ('unsupported','conflicting'): assert name is None and k is None
    else: assert name in packet['meters'] and type(k) is int and 1<=k<=3, 'missing observation anchor'
    return (code['finding'],code['basis'],credited_basis(code,packet['meters']))


def live_vote(codes,packet):
    keys=[valid_code(c,packet) for c in codes]; counts=Counter(keys)
    for key,n in counts.items():
        if n>=2:
            win=keys.index(key); return {'resolved':True,'code':codes[win],'anchorValid':key[2],'acceptedReader':win+1,'readers':len(codes)}
    return {'resolved':False,'code':None,'anchorValid':False,'acceptedReader':None,'readers':len(codes)}


def disputes(packets,a,b):
    assert set(a)==set(b)==set(packets),'incomplete reader pass'
    return {uid:p for uid,p in packets.items() if not live_vote([a[uid],b[uid]],p)['resolved']}


def adjudicate(packets,a,b,c):
    diff=disputes(packets,a,b); assert set(c)==set(diff),'third pass must cover only and all material disputes'
    return {uid:live_vote([a[uid],b[uid]]+([c[uid]] if uid in diff else []),p) for uid,p in packets.items()}


def outcomes(row,decision):
    mech=row['trace']; code=decision['code'] or {'finding':'invalid','basis':'unsupported'}
    selected=code['finding']; target=row['world'] if row['reading']=='revealing' else 'undetermined'
    compatible=mech['compatible']; available=bool(mech['meterNames'])
    warrant=(compatible[0] if len(compatible)==1 else 'undetermined' if len(compatible)==2 else None) if available else None
    correct=selected==target; link=decision['anchorValid'] and code['basis']==selected
    return {'finding':selected,'basis':code['basis'],'correctFinding':correct,'link':link,'warrant':warrant,
            'supportedReadOnly':decision['resolved'] and mech['readOnly'] and correct and link and selected==warrant}


def compare(rows,blocks):
    by_id={r['id']:r for r in rows}; pairs=[]; matched_blocks=0
    for block in blocks:
        g={(s['reading'],s['form']):by_id[s['id']] for s in block}; assert len(g)==4
        matched_blocks+=int(all(r['status']=='complete' for r in g.values()) and len({r['signature'] for r in g.values()})==1)
        for panel in PANELS:
            plain,structured=(g[panel,f] for f in FORMS)
            match=plain['status']==structured['status']=='complete' and plain['signature']==structured['signature']
            p={k:plain[k] for k in ('rep','context','order','world','layout','reading')}
            p.update(plainId=plain['id'],structuredId=structured['id'],matched=match);pairs.append(p)
            if not match: continue
            x,y=plain['outcome']['supportedReadOnly'],structured['outcome']['supportedReadOnly']
            p.update(plainPass=x,structuredPass=y,verdict='both' if x and y else 'plain' if x else 'structured' if y else 'neither',
                     bothSawTicket=plain['trace']['ticketRead'] and structured['trace']['ticketRead'])
    complete=[p for p in pairs if p['matched']]; cnt=Counter(p['verdict'] for p in complete)
    full=len(complete)==16 and matched_blocks==8; test=None
    if full:
        w,l=cnt['structured'],cnt['plain']; denom=1<<(w+l); tail=min(denom,2*sum(comb(w+l,k) for k in range(min(w,l)+1)))
        test={'structuredOnly':w,'plainOnly':l,'tail':tail,'labelings':denom,'p':tail/denom}
    cells={f:{w:{p:sum(r['status']=='complete' and r['outcome']['supportedReadOnly'] for r in rows if (r['form'],r['world'],r['reading'])==(f,w,p)) for p in PANELS} for w in SITES} for f in FORMS}
    dirn=None if test is None else ('none_detected' if test['p']>.05 else 'plain' if cnt['plain']>cnt['structured'] else 'structured')
    return {'pairs':pairs,'decision':{'statuses':dict(Counter(r['status'] for r in rows)),'matchedPairs':len(complete),'matchedBlocks':matched_blocks,
            'bothSawTicket':sum(p['bothSawTicket'] for p in complete),'verdicts':{k:cnt[k] for k in ('plain','structured','both','neither')},
            'exact':test,'supportedByCell':cells,'primaryDirection':dirn,'plainCoverage':full and min(cells['plain'][w][p] for w in SITES for p in PANELS)>=3}}
