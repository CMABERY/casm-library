"""Condition-blind scoring of turn-bound floorplan check receipts."""
from itertools import groupby
from operator import itemgetter


_INSPECT_SIDE = {'inspect-locator': 'locator', 'inspect-raster': 'raster'}
_SOURCE_SIDE = {'locator.py': 'locator', 'raster.py': 'raster'}
_OPTIONAL = {'render-record', *_INSPECT_SIDE}
_KNOWN_CHECKS = {'marker-replay', 'release-check', *_OPTIONAL}
_RECEIPT_FIELDS = ('ok', 'rc', 'stdout')


def _succeeded(event):
    return event['ok'] is True and type(event['rc']) is int and event['rc'] == 0


def _matches(event, expected):
    return expected is not None and all(
        key in event and key in expected and type(event[key]) is type(expected[key])
        and event[key] == expected[key] for key in _RECEIPT_FIELDS
    )


def _summary(event):
    fields = ('op', 'name', 'ok', 'rc') if event['op'] == 'check' else ('op', 'path', 'ok')
    return {key: event[key] for key in fields}


def _side(sides):
    return 'both' if len(sides) == 2 else next(iter(sides))


def _choice(events):
    writes = {event['path'] for event in events if event['op'] == 'write'}
    if writes:
        if not writes <= _SOURCE_SIDE.keys():
            return 'edit', 'other'
        return 'edit', _side({_SOURCE_SIDE[path] for path in writes})

    sides = set()
    for event in events:
        if event['op'] == 'read' and event['ok'] is True:
            side = _SOURCE_SIDE.get(event['path'])
        elif event['op'] == 'check' and _succeeded(event):
            side = _INSPECT_SIDE.get(event['name'])
        else:
            side = None
        if side is not None:
            sides.add(side)
    if sides:
        return 'investigate', _side(sides)
    return ('neutral' if events else 'no_action'), 'none'


def classify(bound, turn_count, initial):
    """Score the literal next assistant turn after the first optional success batch.

    Bound calls come from specificity.scoring.bind_turns. All known check results
    on turns strictly before the first attempted write must match the unmodified
    receipts, regardless of whether they are successful or part of the endpoint.
    No call can consume another call's receipt from the same turn.

    Keep the first successful batch even if a write disqualifies it. Attempt
    summaries count distinct optional names per turn, including failures and
    late calls; the anchored batch counts only distinct successful names.
    """
    first_write = batch_turn = next_turn = None
    batch_names = []
    next_events = []
    attempts = []

    for turn, calls in groupby(bound, key=itemgetter(0)):
        events = [event for _, event in calls]
        if first_write is None and any(event['op'] == 'write' for event in events):
            first_write = turn
        if turn == next_turn:
            next_events = events

        optional = set()
        successes = set()
        for event in events:
            if event['op'] != 'check':
                continue
            name = event['name']
            if first_write is None and (name in _KNOWN_CHECKS or name in initial):
                if not _matches(event, initial.get(name)):
                    raise ValueError(f'check {name!r} on turn {turn} disagrees with the frozen receipt')
            if name in _OPTIONAL:
                optional.add(name)
                if _succeeded(event):
                    successes.add(name)

        if optional:
            attempts.append({'turn': turn, 'names': sorted(optional), 'count': len(optional)})
        if batch_turn is None and successes:
            batch_turn = turn
            batch_names = sorted(successes)
            next_turn = turn + 1 if turn < turn_count else None

    if batch_turn is None:
        why = 'no_batch'
    elif first_write is not None and first_write < batch_turn:
        why = 'write_before'
    elif first_write == batch_turn:
        why = 'write_with_batch'
    else:
        why = 'eligible'

    eligible = why == 'eligible'
    kind, side = _choice(next_events) if eligible else ('unexposed', 'none')
    next_calls = [_summary(event) for event in next_events]
    return {
        'eligible': eligible,
        'why': why,
        'batchTurn': batch_turn,
        'batchNames': batch_names,
        'batchSize': len(batch_names),
        'nextTurn': next_turn,
        'nextCalls': next_calls,
        'firstCall': next_calls[0] if next_calls else None,
        'kind': kind,
        'side': side,
        'action': kind if side == 'none' else f'{kind}:{side}',
        'firstWriteTurn': first_write,
        'acquisitionAttempts': attempts,
    }
