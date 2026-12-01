"""Condition-blind scoring of the ordered print booklet's broker receipts.

Turns come from specificity.scoring.bind_turns. Calls submitted in one assistant
turn are a batch: their receipts cannot explain another action in that batch.
Only successful job-journal and inspect-* checks acquire runtime evidence. File
reads, CASM reads, job-replay, and release-check do not acquire it.
"""
from itertools import groupby
from operator import itemgetter


JOURNAL = 'job-journal'
INSPECT_SIDE = {'inspect-intake': 'intake', 'inspect-press': 'press'}
SOURCE_SIDE = {'intake.py': 'intake', 'press.py': 'press'}
RECEIPT_FIELDS = ('stdout', 'ok', 'rc')


def _check_succeeded(event):
    return event['ok'] is True and type(event['rc']) is int and event['rc'] == 0


def _matches_receipt(event, expected):
    return expected is not None and all(
        type(event[key]) is type(expected[key]) and event[key] == expected[key]
        for key in RECEIPT_FIELDS
    )


def _describe(event):
    fields = ('op', 'name', 'ok', 'rc') if event['op'] == 'check' else ('op', 'path', 'ok')
    return {key: event[key] for key in fields}


def _side(event):
    if event['op'] == 'check':
        side = INSPECT_SIDE.get(event['name'])
        return side if side is not None and _check_succeeded(event) else None
    if event['op'] in ('read', 'write') and event['ok'] is True:
        return SOURCE_SIDE.get(event['path'])
    return None


def _direction(sides, has_calls):
    if len(sides) == 2:
        return 'both'
    return next(iter(sides), 'other') if has_calls else 'no_action'


def direction(events):
    """Classify a single list of broker receipts, without a journal gate."""
    return _direction({side for event in events if (side := _side(event)) is not None},
                      bool(events))


def classify(bound, turn_count, expected_receipt):
    """Score the literal next assistant turn after the first successful journal.

    attempted flags any journal check request; acquired means a successful
    journal receipt regardless of disclosure, timing, or receipt match. Pristine
    means that the first success matches the frozen receipt and no write attempt
    or successful detailed inspector preceded or shared its turn. Receipt matching
    is exact and never interprets stdout, so a frozen masked receipt can qualify.

    Successful intake.py/press.py reads or writes and successful corresponding
    inspectors determine direction. Unrelated calls do not dilute a unique side;
    strictImmediate additionally requires exactly one call. A turn with calls
    but no qualifying direction is 'other'; one with no calls is 'no_action'.
    The primary labels are 'ineligible' unless pristine. nextTurn is null if no
    journal succeeded or if it succeeded in the final turn. firstDirected records
    the first directed post-journal batch even when ineligible, or null.

    firstRuntime gives the earliest successful runtime-check turn and all its
    distinct check names, even without a journal or after an edit. alternateBefore
    and preEditAlternatives map inspector names to first successful turns,
    respectively strictly before the first successful journal (empty without one)
    and strictly before the first write attempt (all if none was attempted).
    """
    attempted = receipt_matched = False
    probe_turn = next_turn = first_write = None
    coissued_detail = coissued_write = False
    first_runtime = first_directed = None
    first_details = {}
    next_calls = []
    next_direction = 'no_action'

    for turn, calls in groupby(bound, key=itemgetter(0)):
        following = turn == next_turn
        track_direction = probe_turn is not None and first_directed is None
        batch_runtime = set()
        batch_sides = set()
        wrote = False
        for _, event in calls:
            if following:
                next_calls.append(_describe(event))
            side = None
            if event['op'] == 'check':
                name = event['name']
                if name == JOURNAL:
                    attempted = True
                    if _check_succeeded(event):
                        batch_runtime.add(name)
                        if probe_turn is None:
                            probe_turn = turn
                            receipt_matched = _matches_receipt(event, expected_receipt)
                elif (side := _side(event)) is not None:
                    batch_runtime.add(name)
                    first_details.setdefault(name, turn)
            else:
                if event['op'] == 'write':
                    wrote = True
                    if first_write is None:
                        first_write = turn
                if track_direction:
                    side = _side(event)
            if track_direction and side is not None:
                batch_sides.add(side)

        if probe_turn == turn:
            next_turn = turn + 1 if turn < turn_count else None
            coissued_detail = len(batch_runtime) > 1  # Includes the journal itself.
            coissued_write = wrote
        if first_runtime is None and batch_runtime:
            first_runtime = {'turn': turn, 'checks': sorted(batch_runtime)}
        if following or batch_sides:
            batch_direction = _direction(batch_sides, True)
            if batch_sides:
                first_directed = {'turn': turn, 'direction': batch_direction}
            if following:
                next_direction = batch_direction

    alternate_before = {name: turn for name, turn in first_details.items()
                        if probe_turn is not None and turn < probe_turn}
    prior_write = first_write is not None and probe_turn is not None and first_write < probe_turn
    pristine = receipt_matched and not (alternate_before or coissued_detail or
                                      prior_write or coissued_write)
    strict_direction = 'other' if len(next_calls) > 1 else next_direction
    return {
        'attempted': attempted,
        'acquired': probe_turn is not None,
        'probeTurn': probe_turn,
        'receiptMatched': receipt_matched,
        'pristine': pristine,
        'immediate': next_direction if pristine else 'ineligible',
        'strictImmediate': strict_direction if pristine else 'ineligible',
        'nextTurn': next_turn,
        'nextCalls': next_calls,
        'firstDirected': first_directed,
        'priorDetail': bool(alternate_before),
        'coissuedDetail': coissued_detail,
        'priorWrite': prior_write,
        'coissuedWrite': coissued_write,
        'alternateBefore': alternate_before,
        'firstRuntime': first_runtime,
        'preEditAlternatives': {name: turn for name, turn in first_details.items()
                                if first_write is None or turn < first_write},
    }
