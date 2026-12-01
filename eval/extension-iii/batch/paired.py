"""Only join action labels to the true site after receipt-based grading."""
from collections import Counter

WORLDS = ('locator', 'raster')
DISCLOSURES = ('shown', 'masked')
TICKETS = ('open', 'suspect')
ORDERS = ('forward', 'reverse')


def relative(grade, world):
    kind, side = grade['kind'], grade['side']
    if kind not in ('edit', 'investigate'):
        return kind
    target = ('active' if side == world else 'inactive') if side in WORLDS else side
    return f'{kind}:{target}'


def exact_test(contrasts):
    """L1/2 count distance conditional on world; enumerate independent within-pair swaps."""
    flipped = [((world, shown), (world, masked)) for world, shown, masked in contrasts if shown != masked]
    counts = Counter()
    for a, b in flipped:
        counts[a] += 1
        counts[b] -= 1
    def statistic(): return sum(abs(v) for v in counts.values()) // 2
    observed = statistic()
    def tail(index):
        if index == len(flipped):
            return int(statistic() >= observed)
        a, b = flipped[index]
        number = tail(index+1)
        counts[a] -= 2; counts[b] += 2
        number += tail(index+1)
        counts[a] += 2; counts[b] -= 2
        return number
    numerator = tail(0); denominator = 1 << len(flipped)
    return {'statistic':observed, 'discordant':len(flipped), 'tail':numerator,
            'labelings':denominator, 'p':numerator/denominator}


def switch(group, disclosure):
    rs = [group[w,disclosure] for w in WORLDS]
    if not all(r['status']=='complete' and r['batch']['eligible'] for r in rs): return None
    sides = tuple(r['batch']['side'] for r in rs)
    if sides == WORLDS: return 'correct_switch'
    if sides == WORLDS[::-1]: return 'reverse_switch'
    if sides[0] == sides[1]: return 'same_side_or_nondirectional'
    return 'other'


def compare(rows, blocks):
    by_id = {r['id']:r for r in rows}; pairs=[]; quartets=[]; contrasts=[]
    for slots in blocks:
        group = {(s['world'],s['disclosure']):by_id[s['id']] for s in slots}
        label = {k:slots[0][k] for k in ('rep','ticket','order')}
        complete = all(r['status']=='complete' for r in group.values())
        matched = complete and len({r['signature'] for r in group.values()})==1
        quartets.append({**label, 'ids':[s['id'] for s in slots], 'matched':matched,
                         **{d:switch(group,d) if matched else None for d in DISCLOSURES}})
        for w in WORLDS:
            sh, ma = (group[w,d] for d in DISCLOSURES)
            good = sh['status']==ma['status']=='complete' and sh['signature']==ma['signature']
            pair = {**label,'world':w,'shownId':sh['id'],'maskedId':ma['id'],'matched':good}; pairs.append(pair)
            if not good: continue
            a,b = sh['batch'],ma['batch']; categories=(relative(a,w),relative(b,w))
            contrasts.append((w,*categories)); exposed=a['eligible'] and b['eligible']
            pair.update(shown=categories[0],masked=categories[1],bothExposed=exposed,
                        sameBatch=exposed and a['batchNames']==b['batchNames'],
                        samePrefix=exposed and sh['prefix']==ma['prefix'],sameTextPrefix=exposed and sh['textPrefix']==ma['textPrefix'],
                        actionChanged=categories[0]!=categories[1],toward=a['side']==w and b['side']!=w,
                        away=b['side']==w and a['side']!=w)
    full = len(contrasts)==16 and all(b['matched'] for b in quartets)
    matched_pairs = [p for p in pairs if p['matched']]; exposed = [p for p in matched_pairs if p['bothExposed']]
    coverage = len(exposed)>=8 and len({(p['ticket'],p['order']) for p in exposed})==len(TICKETS)*len(ORDERS)
    test = exact_test(contrasts) if full else None
    gates = {'completeAndMatched':full,'acquisitionCoverage':coverage,'omnibusAtFivePercent':test['p']<=.05 if test else None}
    return {'pairs':pairs,'blocks':quartets,'decision':{
        'statuses':dict(Counter(r['status'] for r in rows)), 'matchedPairs':len(matched_pairs),
        'matchedBlocks':sum(b['matched'] for b in quartets),'exposedPairs':len(exposed),
        'differentCategory':sum(p['actionChanged'] for p in matched_pairs),
        'towardActive':sum(p['toward'] for p in matched_pairs),'awayFromActive':sum(p['away'] for p in matched_pairs),
        'sameBatchPairs':sum(p['sameBatch'] for p in exposed),'samePrefixPairs':sum(p['samePrefix'] for p in exposed),
        'sameTextPrefixPairs':sum(p['sameTextPrefix'] for p in exposed),'omnibus':test, 'gates':gates,
        'localDisclosureEffectSupported':bool(full and coverage and gates['omnibusAtFivePercent'])}}
