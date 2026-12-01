"""Join already-classified next actions to the randomized cells; never infer a call from a final answer."""
from collections import Counter


WORLDS = ('reader', 'player')
DISCLOSURES = ('shown', 'masked')
TICKETS = ('open', 'suspect')


def switch(reader_action, player_action):
    if (reader_action, player_action) == WORLDS:
        return 'correct_switch'
    if (reader_action, player_action) == WORLDS[::-1]:
        return 'reverse_switch'
    if reader_action == player_action:
        return 'same_' + reader_action
    return 'other'


def blocks_and_decision(rows, assignments, signatures):
    by_id = {r['id']: r for r in rows}
    blocks = []
    for block in assignments:
        records = [by_id[s['id']] for s in block]
        result = {'ticket': block[0]['ticket'], 'rep': block[0]['rep'], 'ids': [r['id'] for r in records]}
        blocks.append(result)
        problems = [f"{r['id']}:{r['status']}" for r in records if r['status'] != 'complete']
        if not problems and not all(signatures[r['id']] == signatures[records[0]['id']] for r in records):
            problems.append('unmatched effective initial conditions')
        if problems:
            result.update(valid=False, reasons=problems)
            continue
        result['valid'] = True
        choices = {(r['world'], r['disclosure']): r['choice']['immediate'] for r in records}
        for visibility in DISCLOSURES:
            result[visibility] = switch(*(choices[w, visibility] for w in WORLDS))
        changes = {}
        for w in WORLDS:
            masked, shown = choices[w, 'masked'], choices[w, 'shown']
            changes[w] = {'masked': masked, 'shown': shown, 'changed': masked != shown,
                          'toward': masked != w and shown == w, 'away': masked == w and shown != w}
        result['withinWorld'] = changes
    valid = [b for b in blocks if b['valid']]
    tally = {}
    for ticket in TICKETS:
        tally[ticket] = {v: dict(Counter(b[v] for b in valid if b['ticket'] == ticket)) for v in DISCLOSURES}
    by_wording = {t: tally[t]['shown'].get('correct_switch', 0) >= 2 and
                  tally[t]['shown'].get('correct_switch', 0) > tally[t]['masked'].get('correct_switch', 0)
                  for t in TICKETS}
    reversed_shown = sum(b['shown'] == 'reverse_switch' for b in valid)
    return blocks, {'validBlocks': len(valid), 'counts': tally, 'passesByWording': by_wording,
                    'reverseShown': reversed_shown, 'localObservationResponse':
                    len(valid) == 6 and all(by_wording.values()) and reversed_shown <= 1}
