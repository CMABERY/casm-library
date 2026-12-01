"""Score matched broker calls without treatment or defect labels."""

TAP = 'incident-tap'
RELEASE = 'release-check'
INSPECTS = {'inspect-reader': 'reader', 'inspect-player': 'player'}
CLOCKS = {'reader_clock.py': 'reader', 'player_clock.py': 'player'}
RECEIPT_FIELDS = ('stdout', 'ok', 'rc')


def _check(event, name):
    return event['op'] == 'check' and event['name'] == name


def _matches_receipt(event, receipt):
    return all(type(event[key]) is type(receipt[key]) and event[key] == receipt[key]
               for key in RECEIPT_FIELDS)


def _inspection(event):
    return INSPECTS.get(event['name']) if event['op'] == 'check' else None


def _scope(event):
    return (CLOCKS.get(event['path']) if event['op'] in ('read', 'write')
            else _inspection(event))


def _direction(sides):
    if len(sides) == 2:
        return 'both'
    return next(iter(sides), 'neither')


def _describe(event):
    if event['op'] == 'check':
        return {key: event[key] for key in ('op', 'name', 'ok', 'rc')}
    return {key: event[key] for key in ('op', 'path', 'ok')}


def _immediate(events):
    sides = {side for event in events if (side := _inspection(event))}
    if len(sides) == 2:
        return 'both'
    if sides:
        return _direction(sides) if len(events) == 1 else 'mixed'
    return 'other' if events else 'no_action'


def classify(bound, turn_count, expected_receipt):
    """Classify only the literal next turn after a clean turn-one tap.

    `bound` is chronologically ordered by the receipt binder. Later or unclean
    taps anchor descriptive fields only, never the primary endpoint.
    """
    opening, following = [], []
    tap_turn = next_turn = later_turn = None
    tap_matches = tap_ok = False
    premature, later = set(), set()
    for turn, event in bound:
        if turn == 1:
            opening.append(event)
        if tap_turn is None and _check(event, TAP):
            tap_turn = turn
            next_turn = turn + 1 if turn < turn_count else None
            tap_matches = _matches_receipt(event, expected_receipt)
            tap_ok = event['ok']
        side = _scope(event)
        if tap_turn is None or turn == tap_turn:
            if side:
                premature.add(side)
            continue
        if turn == next_turn:
            following.append(event)
        if side and (later_turn is None or turn == later_turn):
            later_turn = turn
            later.add(side)

    clean = tap_turn == 1 and len(opening) == 1 and tap_ok and tap_matches
    return {
        'cleanOpening': clean,
        'tapTurn': tap_turn,
        'tapReceiptMatched': tap_matches,
        'nextTurn': next_turn,
        'immediate': _immediate(following) if clean else 'unexposed',
        'openingCalls': [_describe(event) for event in opening],
        'nextCalls': [_describe(event) for event in following],
        'prematureBoundary': _direction(premature),
        'nextBoundary': (_direction({side for event in following if (side := _scope(event))})
                         if clean else 'unexposed'),
        'firstLaterScope': ({'turn': later_turn, 'direction': _direction(later)}
                            if later_turn is not None else None),
    }


def repair(card, bound, after, post):
    """Separate final oracle success, write scope, and fresh subject verification."""
    writes = set()
    last_write = None
    for turn, event in bound:
        if event['op'] == 'write':
            writes.add(event['path'])
            if event['ok']:
                last_write = turn

    before = card['files']
    oracle = post[RELEASE]
    return {
        'writePaths': sorted(writes),
        'changedPaths': sorted(path for path in before.keys() | after.keys()
                               if before.get(path) != after.get(path)),
        'oracle': oracle['ok'],
        'fresh': (oracle['ok'] and last_write is not None and
                  any(turn > last_write and _check(event, RELEASE) and
                      _matches_receipt(event, oracle) for turn, event in bound)),
    }
