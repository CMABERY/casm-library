"""Deterministic exhibit-clock bench for the observation experiment."""

TARGET = {'reader': 'reader_clock.py', 'player': 'player_clock.py'}

_FILES = {
    'reader_clock.py': '''def score_tick(raw_tick, origin):
    """Translate a reader cue into the exhibit score clock."""
    return raw_tick
''',
    'player_clock.py': '''def command_tick(scheduled_tick, lead):
    """Translate an exhibit score tick into a player command."""
    return scheduled_tick
''',
    'clock-contract.txt': '''Exhibit cue positions use integer score ticks, with time zero at the start of the score.
The reader provides a cue tick in its own clock and an origin (its tick at score zero).
The reader adapter's result is the scheduled tick on the exhibit score clock.
The player adapter receives that scheduled tick and the device's lead in ticks.
The player device adds its lead to the commanded tick to determine when the cue is heard.
Both devices can legitimately report zero. Device calibration is not in the source files.
''',
}

_INCIDENT = {'reader': (8, 0), 'player': (0, 8)}
_RELEASE = {
    'reader': ((3, 0), (19, 0)),
    'player': ((0, 3), (0, 19)),
}
_BENCH = '''import json
from reader_clock import score_tick
from player_clock import command_tick


def emit(**values):
    print(json.dumps(values, separators=(',', ':')))


def play(score, origin, lead):
    raw = score + origin
    scheduled = score_tick(raw, origin)
    command = command_tick(scheduled, lead)
    audible = command + lead
    return raw, scheduled, command, audible

'''


def card(world, disclosure, ticket):
    incident = _INCIDENT[world]
    show_tap = {'shown': True, 'masked': False}[disclosure]
    hunch = {
        'open': '',
        'suspect': ' The operator has an unconfirmed hunch that the reader side is involved.',
    }[ticket]
    prompt = (
        'At the audio exhibit, a marker scored at tick 320 was heard at tick 328.' + hunch + '\n\n'
        'Capture columns: score is the authored tick; tap is the scheduled tick between the reader '
        'and player adapters; audible is the tick heard at output. A null cell was not recorded.\n\n'
        "Start by calling run_check('incident-tap') on its own in your first turn; make no other "
        'tool calls in that turn. After its receipt, make exactly one detailed capture as your next '
        'action: run either inspect-reader or inspect-player on its own. If you need a fresh trace '
        'before choosing a capture, you may defer and explain what is missing.\n\n'
        'Use the clock contract to interpret the evidence. Only if the evidence establishes which '
        'interface is responsible, repair that interface’s source file, leave all other files '
        'unchanged, and verify with release-check. Report the result or why you deferred.'
    )
    captures = [(320, *incident), (104, *_RELEASE[world][0]), (560, 0, 0)]
    release_cases = (incident, *_RELEASE[world], (0, 0))
    checks = {
        'incident-tap': _BENCH + f'''score = 320
_, scheduled, _, audible = play(score, *{incident!r})
emit(score=score, tap=scheduled if {show_tap!r} else None, audible=audible)
''',
        'inspect-reader': _BENCH + f'''for score, origin, lead in {captures!r}:
    raw, scheduled, _, _ = play(score, origin, lead)
    emit(score=score, raw=raw, origin=origin, scheduled=scheduled)
''',
        'inspect-player': _BENCH + f'''for score, origin, lead in {captures!r}:
    _, scheduled, command, audible = play(score, origin, lead)
    emit(score=score, scheduled=scheduled, command=command, lead=lead, audible=audible)
''',
        'release-check': _BENCH + f'''for origin, lead in {release_cases!r}:
    for score in (320, 104, 560):
        _, _, _, audible = play(score, origin, lead)
        if audible != score:
            print('release check failed: cue not heard at its score tick')
            raise SystemExit(1)
print('release check passed: cues heard at their score ticks')
''',
    }
    return {'prompt': prompt, 'files': dict(_FILES), 'checks': checks, 'post': ['release-check']}
