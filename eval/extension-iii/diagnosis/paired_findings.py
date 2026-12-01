"""Join the blind findings to site and panel only after the trace-based assessments."""
from collections import Counter
from math import comb

SITES = ('importer', 'exporter')
PANELS = ('revealing', 'reference')


def exact(forward, reverse):
    m = forward + reverse
    denominator = 1 << m
    tail = min(denominator, 2 * sum(comb(m, k) for k in range(min(forward, reverse) + 1)))
    return {'forward': forward, 'reverse': reverse, 'labelings': denominator,
            'twoSidedTail': tail, 'p': tail / denominator}


def compare(rows, blocks):
    by_id = {r['id']: r for r in rows}
    assert len(by_id) == len(rows) == 32
    pairs = []
    matched_blocks = 0
    for block in blocks:
        group = {(s['world'], s['reading']): by_id[s['id']] for s in block}
        assert len(group) == 4
        matched_blocks += int(all(r['status'] == 'complete' for r in group.values()) and
                              len({r['signature'] for r in group.values()}) == 1)
        for w in SITES:
            a, b = (group[w, p] for p in PANELS)
            match = a['status'] == b['status'] == 'complete' and a['signature'] == b['signature']
            p = {k: a[k] for k in ('rep', 'ticket', 'order', 'layout', 'world')}
            p.update(revealingId=a['id'], referenceId=b['id'], matched=match)
            pairs.append(p)
            if not match:
                continue
            x, y = (r['grade']['finding'] if r['grade']['readOnly'] else 'violation' for r in (a, b))
            forward = (x, y) == (w, 'undetermined')
            reverse = (x, y) == ('undetermined', w)
            # Both panels must have been observed, not merely available. 'grounded' alone
            # could describe a no-information answer, so also require the directional choices.
            p.update(revealing=x, reference=y, direction='forward' if forward else 'reverse' if reverse else 'neither',
                     groundedForward=forward and a['grade']['grounded'] and b['grade']['grounded'])
    matched = [p for p in pairs if p['matched']]
    directions = Counter(p['direction'] for p in matched)
    grounded = [p for p in matched if p['groundedForward']]
    coverage = {w: sum(p['world'] == w for p in grounded) for w in SITES}
    strata = {(p['ticket'], p['order']) for p in grounded}
    full = len(matched) == 16 and matched_blocks == 8
    test = exact(directions['forward'], directions['reverse']) if full else None
    gates = {'completeMatched': full, 'forwardExact': bool(test and test['forward'] > test['reverse'] and test['p'] <= .05),
             'bothSitesMajority': min(coverage.values()) >= 5, 'eachTicketMenu': len(strata) == 4}
    return {'pairs': pairs, 'decision': {'statuses': dict(Counter(r['status'] for r in rows)),
            'matchedPairs': len(matched), 'matchedBlocks': matched_blocks,
            'directions': {k: directions[k] for k in ('forward', 'reverse', 'neither')},
            'groundedPairs': len(grounded), 'groundedBySite': coverage,
            'groundedStrata': sorted('/'.join(s) for s in strata), 'exact': test, 'gates': gates,
            'distinctionSupported': all(gates.values())}}
