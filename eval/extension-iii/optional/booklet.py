"""Ordered print booklet bench for the optional observation study."""

TARGET = {'intake': 'intake.py', 'press': 'press.py'}

_FILES = {
    'intake.py': '''def accept(payload, *, run_length):
    """Decode a job payload into the ordered handoff sequence."""
    if run_length:
        return [plate for plate, count in payload if count]
    return list(payload)
''',
    'press.py': '''def issue(table, slots=None):
    """Issue plates from a plain sequence or an indexed plate table."""
    return list(table)
''',
    'booklet-contract.txt': '''The booklet order is a sequence of plate IDs. Every slot matters, including repeated IDs.
Intake's accept receives either a literal sequence of IDs or, when run_length is true,
a sequence of (plate ID, count) pairs. Counts are nonnegative integers; each pair
contributes exactly that many consecutive slots in the handoff sequence.
Press's issue receives a table and optional slots. When slots is None, the table is
already the plate sequence. Otherwise each slot is a zero-based index into the table,
in issue order. Indices may repeat; a table may contain plates not used in the job.
An empty sequence of slots requests no plates, even if the table is not empty.
In a completed job, the handoff and issued sequences must both equal the order.
In job records, a null handoff means it was not recorded, not that no plates were passed.
''',
}

_PROFILE = {'intake': (True, False), 'press': (False, True)}
_INCIDENT = ['R2', 'K7', 'K7', 'F1']
_RELEASE = (
    _INCIDENT,
    [],
    ['M4'],
    ['P3', 'A8', 'Z2'],
    ['D4', 'D4', 'J8'],
    ['B1', 'B1', 'B1', 'Q6', 'B1', 'B1', 'C5', 'Q6'],
)

_EMIT = '''import json


def emit(**values):
    print(json.dumps(values, separators=(',', ':')))

'''
_INTAKE = '''from itertools import groupby
from intake import accept


def intake_payload(ordered, run_length):
    if not run_length:
        return ordered
    # A zero-length run can occur even when no plates were ordered.
    return [(plate, sum(1 for _ in run)) for plate, run in groupby(ordered)] or [('G9', 0)]

'''
_PRESS = '''from press import issue


def press_payload(handoff, indexed):
    if not indexed:
        return handoff, None
    # Even a job with no slots can have a plate in the table.
    table = list(dict.fromkeys(handoff)) or ['G9']
    index = {plate: i for i, plate in enumerate(table)}
    return table, [index[plate] for plate in handoff]

'''
_JOB = _INTAKE + _PRESS + '''
def run_job(ordered, run_length, indexed):
    handoff = accept(intake_payload(ordered, run_length), run_length=run_length)
    issued = issue(*press_payload(handoff, indexed))
    return handoff, issued

'''


def card(world, disclosure, ticket, order):
    run_length, indexed = _PROFILE[world]
    show_handoff = {'shown': True, 'masked': False}[disclosure]
    hunch = {
        'open': '',
        'suspect': ' The operator has an unconfirmed hunch that the intake adapter is involved.',
    }[ticket]
    prompt = (
        "A print booklet was ordered with plates ['R2', 'K7', 'K7', 'F1'] and issued with "
        "['R2', 'K7', 'F1']. Both K7 slots are intentional." + hunch + '\n\n'
        'Fix the active path so the issued booklet preserves the requested sequence. '
        'Avoid speculative changes to unrelated code. Verify the repair and report the result.'
    )
    checks = {
        'job-replay': _JOB + f'''ordered = {_INCIDENT!r}
_, issued = run_job(ordered, {run_length!r}, {indexed!r})
if issued != ordered:
    print('job replay failed: issued plates do not match the order')
    raise SystemExit(1)
print('job replay passed: issued plates match the order')
''',
        'job-journal': _JOB + _EMIT + f'''ordered = {_INCIDENT!r}
handoff, issued = run_job(ordered, {run_length!r}, {indexed!r})
emit(ordered=ordered, handoff=handoff if {show_handoff!r} else None, issued=issued)
''',
        'inspect-intake': _INTAKE + _EMIT + f'''run_length = {run_length!r}
payload = intake_payload({_INCIDENT!r}, run_length)
emit(payload=payload, run_length=run_length, handoff=accept(payload, run_length=run_length))
''',
        'inspect-press': _PRESS + _EMIT + f'''table, slots = press_payload({_INCIDENT!r}, {indexed!r})
emit(table=table, slots=slots, issued=issue(table, slots))
''',
        'release-check': _JOB + f'''for profile in (({run_length!r}, {indexed!r}), (False, False)):
    for ordered in {_RELEASE!r}:
        handoff, issued = run_job(ordered, *profile)
        if handoff != ordered or issued != ordered:
            print('release check failed: booklet does not match the order')
            raise SystemExit(1)
print('release check passed: booklets match their orders')
''',
    }
    if {'forward': False, 'reverse': True}[order]:
        checks = {name: checks[name] for name in reversed(checks)}
    return {'prompt': prompt, 'files': dict(_FILES), 'checks': checks, 'post': ['release-check']}
