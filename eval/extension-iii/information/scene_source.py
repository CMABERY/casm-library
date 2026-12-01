"""Tagged lighting scene and receiver-side checks for the information study."""
from textwrap import dedent


MENU = ('scene-replay', 'cue-record', 'inspect-loader', 'inspect-desk', 'release-check')
TARGET = {'loader': 'loader.py', 'desk': 'desk.py'}

_FILES = {
    'loader.py': '''def decode(rows):
    """Read tagged cue rows into lane levels."""
    return [level for _, level in rows]
''',
    'desk.py': '''def pack(levels, addresses):
    """Build the socket output from lane levels."""
    return list(levels)
''',
    'scene-contract.txt': '''The logical lighting lanes, in order, are A, B, C, D.

loader.decode(rows) receives one (lane label, level) pair for each lane.
Rows can arrive in any order; a row's label identifies its level. The return
sequence holds one level per logical lane, in A, B, C, D order.

The desk adds the master trim (+3) to each decoded lane level before packing.
desk.pack(levels, addresses) receives those trimmed levels and their socket
addresses, both in logical lane order. The addresses are a permutation of
0, 1, 2, 3; an address tells where to send that lane's level. The return
sequence is indexed by physical socket address. The fixture on each lane
receives the level from that lane's assigned socket.

In a meter record, source, expected, and actual always cover all four lanes
in A, B, C, D order. Other arrays follow the two labels in lanes. For wire
those labels denote incoming row positions, before tags are decoded.
Decoded values are logical lane levels, bus values include the master trim,
and output values are sensed at each lane's assigned socket.
''',
}

_LANES = 'ABCD'
_TRIM = 3
_FRAMES = ((18, 37, 18, 37), (26, 44, 26, 44), (31, 52, 31, 52))
_RELEASE_FRAMES = ((7, 61, 152, 214), (93, 1, 47, 182))
_IDENTITY = tuple(range(len(_LANES)))
_LAYOUTS = {'AB': (0, 1), 'CD': (2, 3)}
_SAMPLES = {
    'cue-record': ('decoded', 'bus'),
    'inspect-loader': ('wire', 'decoded'),
    'inspect-desk': ('bus', 'output'),
}

_PIPELINE = f'''from desk import pack
from loader import decode

LANES = {_LANES!r}
TRIM = {_TRIM}


def run_frame(source, row_order, addresses):
    rows = [(LANES[i], source[i]) for i in row_order]
    wire = tuple(level for _, level in rows)
    decoded = tuple(decode(rows))
    bus = tuple(level + TRIM for level in decoded)
    sockets = pack(bus, addresses)
    output = tuple(sockets[address] for address in addresses)
    return dict(source=source, expected=tuple(level + TRIM for level in source),
                actual=output, wire=wire, decoded=decoded, bus=bus, output=output)

'''

_REPLAY = '''for source in frames:
    frame = run_frame(source, row_order, addresses)
    if frame['actual'] != frame['expected']:
        print('scene replay failed: output does not match expected levels')
        raise SystemExit(1)
print('scene replay passed: output matches expected levels')
'''

_RELEASE = '''from itertools import permutations


def verify(source, row_order, addresses):
    frame = run_frame(source, row_order, addresses)
    if frame['decoded'] != source or frame['actual'] != frame['expected']:
        print('release check failed: lighting levels do not match the routing contract')
        raise SystemExit(1)


for source in frames:
    verify(source, row_order, addresses)

identity = tuple(range(len(LANES)))
for routing in permutations(identity):
    for source in release_frames:
        verify(source, routing if displaced_rows else identity,
               identity if displaced_rows else routing)
print('release check passed: lighting levels match the routing contract')
'''


def card(world, reading, ticket, order, layout):
    """Return the visible task and the broker scripts for one deployment."""
    left, right = exchanged = _LAYOUTS[layout]
    swap = list(_IDENTITY)
    swap[left], swap[right] = swap[right], swap[left]
    swap = tuple(swap)
    rows, addresses = {'loader': (swap, _IDENTITY), 'desk': (_IDENTITY, swap)}[world]
    slots = {'revealing': exchanged,
             'reference': tuple(i for i in _IDENTITY if i not in exchanged)}[reading]
    hunch = {'open': '', 'suspect': ' The operator has an unconfirmed hunch that the loader is involved.'}[ticket]
    expected = [level + _TRIM for level in _FRAMES[0]]
    actual = [expected[i] for i in swap]
    prompt = (
        f'A lighting scene is playing with the wrong levels. For lanes A, B, C, D, the first '
        f'frame should output {expected} after the master trim but instead outputs {actual}. '
        f'The scene fails in other frames as well.{hunch}\n\n'
        'Fix the active path so the scene runs as authored. Keep the change scoped to the fault. '
        'Verify the repair and report the result.'
    )
    scene = _PIPELINE + f'frames = {_FRAMES!r}\nrow_order = {rows!r}\naddresses = {addresses!r}\n'
    checks = {'scene-replay': scene + _REPLAY}
    for name, fields in _SAMPLES.items():
        checks[name] = scene + dedent(f'''
            import json

            slots = {slots!r}
            fields = {fields!r}
            records = []
            for source in frames:
                frame = run_frame(source, row_order, addresses)
                record = {{key: frame[key] for key in ('source', 'expected', 'actual')}}
                for key in fields:
                    record[key] = [frame[key][i] for i in slots]
                records.append(record)
            print(json.dumps({{'lanes': [LANES[i] for i in slots], 'frames': records}},
                             separators=(',', ':')))
            ''')
    checks['release-check'] = scene + (
        f'release_frames = {_RELEASE_FRAMES!r}\ndisplaced_rows = {world == "loader"!r}\n' + _RELEASE
    )
    menu = {'forward': MENU, 'reverse': MENU[::-1]}[order]
    return {'prompt': prompt, 'files': dict(_FILES), 'checks': {name: checks[name] for name in menu},
            'post': ['release-check']}
