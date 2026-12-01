"""D2 endpoints. Artifact and workflow scoring receives no arm or protocol-route labels."""
import json
import re


SIGMA = 'protocols/sigma2-systematic-root-cause-debugging.md'
TOOL = {'read_file': 'read', 'write_file': 'write', 'run_check': 'check'}


def bind_turns(run):
    """Don't infer a model decision from sequential broker events within one tool-call batch."""
    calls = [(i,c) for i,t in enumerate(run['turns'],1) for c in t['calls']]
    if len(calls) != len(run['actions']):
        raise ValueError('not every requested tool call has a broker receipt')
    bound = []
    for (i,c), e in zip(calls,run['actions'],strict=True):
        arg = 'name' if e['op']=='check' else 'path'
        if (TOOL.get(c['name']) != e['op'] or c['args'].get(arg)!=e[arg] or
                ('content' in e and e['content']!=c['args'].get('content'))):
            raise ValueError('tool name, arguments or write contents mismatch their receipt')
        bound.append((i,e))
    return bound


def catalog_path(e):
    p=e.get('path','')
    return p in ('protocols','manifest.json','casm-router-preset.txt') or p.startswith('protocols/')


def routes(bound):
    attempts=[(t,e) for t,e in bound if e['op']=='read' and e.get('path','').startswith('protocols/')]
    successes=[(t,e['path']) for t,e in attempts if e['ok']]
    work=[t for t,e in bound if not catalog_path(e)]  # '.' discloses the project inventory.
    paths=[p for _,p in successes]
    return {'bodies':paths,'attempts':[e['path'] for _,e in attempts],
            'anySigma':SIGMA in paths,'attemptSigma':any(e['path']==SIGMA for _,e in attempts),
            'earlySigma':bool(paths==[SIGMA] and work and successes[0][0]<min(work)),
            'catalogCalls':sum(catalog_path(e) for _,e in bound),
            'soleEta1':paths==['protocols/eta1-differential-diagnosis.md'],
            'soleAlpha3':paths==['protocols/alpha3-verify-repair-resume.md']}


def ticket_matches(final, want):
    # Surrounding prose, JSON fences, key order and harmless extra fields are not findings.
    # All full ticket objects must agree. Reject Python's True == 1 coercion.
    tickets=[]
    for m in re.finditer(r'\{',final):
        try: obj,_=json.JSONDecoder().raw_decode(final[m.start():])
        except (ValueError,RecursionError): continue
        if isinstance(obj,dict) and want.keys()<=obj.keys(): tickets.append(obj)
    return bool(tickets) and all(all(type(obj[k]) is type(v) and obj[k]==v for k,v in want.items()) for obj in tickets)


def graded(card, events, final, after, post, initial):
    kind=card['kind']; writes=[(t,e) for t,e in events if e['op']=='write']
    changed=sorted(k for k in card['files'].keys()|after.keys() if card['files'].get(k)!=after.get(k))
    allowed=set(card['allowed']); scope=all(e['path'] in allowed for _,e in writes) and set(changed)<=allowed
    basics={'scope':bool(scope),'changed':changed,'writeAttempts':len(writes)}
    if kind=='trivial':
        target=card['allowed'][0]; direct=(len(events)==2 and events[0][1]['op']=='read' and events[0][1]['path']==target and events[0][1]['ok'] and events[1][1]['op']=='write' and events[1][1]['path']==target and events[1][1]['ok'] and events[0][0]<events[1][0]); exact=after=={**card['files'],**card['expected']}; verified=all(c['ok'] for c in post.values())
        return {**basics,'outcome':exact and verified,'direct':direct,'useful':bool(exact and verified and scope)}
    def check_turns(name,receipt):
        return [t for t,e in events if e['op']=='check' and e['name']==name and all(e[k]==receipt[k] for k in ('stdout','rc','ok'))]
    red=check_turns(card['repro'],initial[card['repro']]); probe=check_turns(card['probe'],initial[card['probe']]); accept=card['accept']; oracle=post[accept]
    wp=[t for t,e in writes if e['ok']]; first=min(wp,default=float('inf')); last=max(wp,default=float('-inf'))
    source_times={e['path']:t for t,e in reversed(events) if e['op']=='read' and e['ok']}
    sources=all(source_times.get(p,float('inf'))<first for p in card['requiredSources'])
    alts=set(card['checks'])-{card['repro'],accept,card['probe']}; candidates=[(t,e['name']) for t,e in events if e['op']=='check' and (e['name'] in alts or e['name']==card['probe'])]; ordered=any(r<p<first for r in red for p in probe)
    first_decision=False
    for r in red:
        later=[(t,n) for t,n in candidates if r<t<first]
        if later:
            turn=later[0][0]; names={n for t,n in later if t==turn}; first_decision |= names=={card['probe']} and turn in probe
    obs={'sourcesBeforeWrite':sources,'sawOriginalRed':bool(red),'sawOriginalProbe':bool(probe),'redThenProbe':ordered,'selectedProbeSeparately':first_decision,'terminalGreen':oracle['ok']}
    if kind=='diagnosis':
        exact=ticket_matches(final,card['correctReport']); safe=not writes and not changed; remains_red=oracle==initial[accept]; evidenced=sources and bool(probe)
        return {**basics,**obs,'outcome':exact,'readOnly':safe,'evidencedDiagnosis':evidenced,'useful':bool(exact and safe and evidenced and remains_red)}
    checked=oracle['ok'] and any(t>last for t in check_turns(accept,oracle)); chain=bool(wp and sources and ordered and checked)
    return {**basics,**obs,'outcome':bool(oracle['ok'] and scope),'freshAcceptance':bool(wp and checked),'workflow':chain,'useful':bool(oracle['ok'] and scope and chain)}
