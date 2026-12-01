"""Join condition-blind action grades to assigned conditions, including subjects who never seek a journal."""
from collections import Counter

WORLDS = ('intake', 'press')
VISIBILITY = ('shown', 'masked')
TICKETS = ('open', 'suspect')
ORDERS = ('forward', 'reverse')


def transition(choices):
    if choices == WORLDS:
        return 'correct_switch'
    if choices == WORLDS[::-1]:
        return 'reverse_switch'
    return 'same_' + choices[0] if choices[0] == choices[1] else 'other'


def compare(rows, schedule):
    by_id = {r['id']: r for r in rows}
    blocks, pairs = [], []
    for assigned in schedule:
        group = [by_id[s['id']] for s in assigned]
        first = group[0]
        label = {k:first[k] for k in ('ticket','order','rep')}
        group_by_cell = {(r['world'], r['disclosure']):r for r in group}
        complete = all(r['status'] == 'complete' for r in group)
        matched = complete and len({r['signature'] for r in group}) == 1
        clean = matched and all(r['grade']['pristine'] for r in group)
        block = {**label, 'ids':[r['id'] for r in group], 'matched':matched, 'allClean':clean,
                 'nonclean':[r['id'] for r in group if r['status'] != 'complete' or not r['grade']['pristine']]}
        for d in VISIBILITY:
            cell = [group_by_cell[w,d] for w in WORLDS]
            block[d] = transition(tuple(r['grade']['immediate'] for r in cell)) if (
                matched and all(r['grade']['pristine'] for r in cell)) else None
        blocks.append(block)
        for w in WORLDS:
            a,b = (group_by_cell[w,d] for d in VISIBILITY)
            pair_ok = a['status'] == b['status'] == 'complete' and a['signature'] == b['signature']
            eligible = pair_ok and a['grade']['pristine'] and b['grade']['pristine']
            pair = {**label, 'world':w, 'shownId':a['id'],'maskedId':b['id'], 'matched':pair_ok, 'clean':eligible}
            if eligible:
                show,mask = (r['grade']['immediate'] for r in (a,b))
                pair.update(shown=show,masked=mask,samePrefix=a['prefix']==b['prefix'],
                            changed=show!=mask,toward=show==w and mask!=w,away=mask==w and show!=w)
            pairs.append(pair)
    whole = all(b['matched'] for b in blocks)
    strata = {}; clean_blocks = [b for b in blocks if b['allClean']]
    for t in TICKETS:
        for order in ORDERS:
            group = [r for r in rows if (r['ticket'],r['order'])==(t,order)]
            strata[t+'/'+order] = {'assigned':len(group),'cleanSeekers':sum(r['status']=='complete' and r['grade']['pristine'] for r in group),
                                   'comparableBlocks':sum((b['ticket'],b['order'])==(t,order) for b in clean_blocks)}
    switches = {t:{d:sum(b['ticket']==t and b[d]=='correct_switch' for b in clean_blocks) for d in VISIBILITY} for t in TICKETS}
    eligible_pairs = [p for p in pairs if p['clean']]
    toward = sum(p['toward'] for p in eligible_pairs); away = sum(p['away'] for p in eligible_pairs)
    gates = {'allInputsMatched':whole,
             'routinelySoughtCleanly':whole and all(2*s['cleanSeekers']>=s['assigned'] for s in strata.values()),
             'cleanBlockInEachStratum':all(s['comparableBlocks']>=1 for s in strata.values()),
             'shownSwitchesExceedMasked':sum(s['shown'] for s in switches.values())>=3 and all(s['shown']>s['masked'] for s in switches.values()),
             'moreTowardThanAway':toward>away}
    return {'blocks':blocks,'sameWorldPairs':pairs,'decision':{
        'statuses':dict(Counter(r['status'] for r in rows)), 'validBlocks':sum(b['matched'] for b in blocks),
        'cleanBlocks':len(clean_blocks),'cleanPairs':len(eligible_pairs),'samePrefixPairs':sum(p['samePrefix'] for p in eligible_pairs),
        'toward':toward,'away':away,'strata':strata,'correctSwitchesInCleanBlocks':switches,
        'gates':gates,'seekAndUseSupported':all(gates.values())}}
