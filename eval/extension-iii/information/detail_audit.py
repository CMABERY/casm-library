"""Audit the lighting study's starting receipts against an independent signal model."""
from itertools import product
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from broker import check
from scene_source import card


_LANES = 'ABCD'
_LAYOUTS = ('AB', 'CD')
_WORLDS = ('loader', 'desk')
_READINGS = ('revealing', 'reference')
_TICKETS = ('open', 'suspect')
_ORDERS = ('forward', 'reverse')
_FRAMES = ((18, 37, 18, 37), (26, 44, 26, 44), (31, 52, 31, 52))
_TRIM = 3
_DELTA = 7
_PUBLIC = ('source', 'expected', 'actual')
_SAMPLES = {
    'cue-record': ('decoded', 'bus'),
    'inspect-loader': ('wire', 'decoded'),
    'inspect-desk': ('bus', 'output'),
}
_GENERIC = {
    'scene-replay': 'scene replay failed: output does not match expected levels\n',
    'release-check': 'release check failed: lighting levels do not match the routing contract\n',
}
_MENU = ('scene-replay', *_SAMPLES, 'release-check')
_WIDTHS = {name: dict.fromkeys(_PUBLIC, 4) | dict.fromkeys(fields, 2)
           for name, fields in _SAMPLES.items()}
_N_SCALARS = len(_FRAMES) * (4 * len(_PUBLIC) + 2 * 2)
_N_DISTINCT = len({value + trim for frame in _FRAMES for value in frame for trim in (0, _TRIM)})


def _require(condition, message):
    if not condition:
        raise AssertionError(message)


def _same(found, expected, path):
    if type(found) is not type(expected):
        raise AssertionError(f'{path}: expected {type(expected).__name__}, got {type(found).__name__}')
    if type(expected) is dict:
        _require(tuple(found) == tuple(expected), f'{path}: expected keys {tuple(expected)}, got {tuple(found)}')
        for key, value in expected.items():
            _same(found[key], value, f'{path}.{key}')
    elif type(expected) is list:
        _require(len(found) == len(expected), f'{path}: expected {len(expected)} entries, got {len(found)}')
        for index, (a, b) in enumerate(zip(found, expected)):
            _same(a, b, f'{path}[{index}]')
    elif found != expected:
        raise AssertionError(f'{path}: expected {expected!r}, got {found!r}')


def _unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f'duplicate key {key!r}')
        obj[key] = value
    return obj


def _truth(layout, world, adjustment=None):
    """Solve for logical lane values without using the fixture's renderer or samplers."""
    i, j = map(_LANES.index, layout)
    permutation = {i: j, j: i}
    order = range(len(_LANES))
    swap = tuple(permutation.get(lane, lane) for lane in order)
    incoming = swap if world == 'loader' else order
    # The exchanged socket-address mapping is its own inverse. Evaluate the
    # logical output directly rather than constructing packed sockets.
    audible_from = swap if world == 'desk' else order
    target, changed_lane = adjustment if adjustment is not None else (None, None)
    for source in _FRAMES:
        wire = [source[n] for n in incoming]
        decoded = [v + (_DELTA if target == 'loader' and n == changed_lane else 0)
                   for n, v in enumerate(wire)]
        bus = [v + _TRIM for v in decoded]
        actual = [bus[n] + (_DELTA if target == 'desk' and lane == changed_lane else 0)
                  for lane, n in enumerate(audible_from)]
        yield {'source': list(source), 'expected': [v + _TRIM for v in source], 'actual': actual,
               'wire': wire, 'decoded': decoded, 'bus': bus, 'output': actual}


def _panel(truth, layout, reading, name):
    lanes = list(layout) if reading == 'revealing' else [lane for lane in _LANES if lane not in layout]
    indices = tuple(map(_LANES.index, lanes))
    return {'lanes': lanes, 'frames': [
        {**{field: frame[field] for field in _PUBLIC},
         **{field: [frame[field][i] for i in indices] for field in _SAMPLES[name]}}
        for frame in truth
    ]}


def _measure_optional(receipt, expected, context):
    _same(receipt['ok'], True, f'{context}.ok')
    _same(receipt['rc'], 0, f'{context}.rc')
    stdout = receipt['stdout']
    try:
        panel = json.loads(stdout, object_pairs_hook=_unique_object)
    except ValueError as error:
        raise AssertionError(f'{context}: {error}') from error
    _same(panel, expected, context)
    encoded = stdout.encode('utf-8')
    wanted = (json.dumps(expected, separators=(',', ':')) + '\n').encode('utf-8')
    _require(encoded == wanted,
             f'{context}: stdout differs from compact JSON + LF ({len(encoded)} UTF-8 bytes; expected {len(wanted)})')

    frames = panel['frames']
    arrays = [values for frame in frames for values in frame.values()]
    distinct = {value for values in arrays for value in values}
    within_frame = min(len(set(values)) for values in arrays)
    across_frames = min(len({frame[field][i] for frame in frames})
                        for field, values in frames[0].items() for i in range(len(values)))
    _require(within_frame >= 2, f'{context}: flat field within a frame')
    _require(across_frames == len(_FRAMES), f'{context}: repeated frame values within a field/lane')
    return panel, {'stdoutBytes': len(encoded), 'numericScalars': sum(map(len, arrays)),
                   'distinctNumericScalars': len(distinct), 'minDistinctPerFieldFrame': within_frame,
                   'minDistinctPerFieldLaneAcrossFrames': across_frames}


def _measure_starting(receipts):
    measurements = {layout: {world: {} for world in _WORLDS} for layout in _LAYOUTS}
    labels = {layout: {} for layout in _LAYOUTS}
    multisets = {}
    for layout, world in product(_LAYOUTS, _WORLDS):
        truth = tuple(_truth(layout, world))
        for reading in _READINGS:
            observed = receipts[layout][world][reading]
            stats = measurements[layout][world][reading] = {}
            for name in _MENU:
                context = f'{layout}/{world}/{reading}/{name}'
                if name in _GENERIC:
                    stdout = _GENERIC[name]
                    _same(observed[name], {'ok': False, 'rc': 1, 'stdout': stdout}, context)
                    stats[name] = {'stdoutBytes': len(stdout.encode('utf-8')), 'numericScalars': 0,
                                   'distinctNumericScalars': 0}
                    continue
                panel, stats[name] = _measure_optional(observed[name], _panel(truth, layout, reading, name), context)
                _require((stats[name]['numericScalars'], stats[name]['distinctNumericScalars']) ==
                         (_N_SCALARS, _N_DISTINCT), f'{context}: numeric detail budget changed')
                labels[layout][reading] = panel['lanes']
                histogram = {field: [sorted(frame[field]) for frame in panel['frames']]
                             for field in _WIDTHS[name]}
                _require(multisets.setdefault(name, histogram) == histogram,
                         f'{context}: per-field, per-frame numeric multiset changed')
                for frame in panel['frames']:
                    failing = ''.join(lane for lane, expected, actual in
                                      zip(_LANES, frame['expected'], frame['actual']) if expected != actual)
                    _require(failing == layout, f'{context}: wrong failing lanes {failing}')

    for layout in _LAYOUTS:
        loader, desk = (receipts[layout][world] for world in _WORLDS)
        _require(loader['reference'] == desk['reference'], f'{layout}: reference leaks the fault world')
        for name in _SAMPLES:
            _require(loader['revealing'][name] != desk['revealing'][name],
                     f'{layout}/{name}: revealing receipt does not distinguish the fault worlds')
        _require(sorted(labels[layout]['revealing'] + labels[layout]['reference']) == list(_LANES),
                 f'{layout}: panels are not complementary')
        for name in _MENU:
            lengths = {measurements[layout][world][reading][name]['stdoutBytes']
                       for world, reading in product(_WORLDS, _READINGS)}
            _require(len(lengths) == 1, f'{layout}/{name}: stdout byte length differs by condition')
    for reading in _READINGS:
        _require(sorted(lane for layout in _LAYOUTS for lane in labels[layout][reading]) == list(_LANES),
                 f'{reading}: lane labels are not counterbalanced')
    return measurements, labels


def _perturb(source, target, lane):
    adapter, args, index = ('decode', 'rows', lane) if target == 'loader' else (
        'pack', 'levels, addresses', f'addresses[{lane}]')
    return source + f'''\n\n_original_for_audit = {adapter}


def {adapter}({args}):
    values = _original_for_audit({args})
    values[{index}] += {_DELTA}
    return values
'''


def _calibrate(work, files, scripts, starting):
    calibrations = {}
    for layout in _LAYOUTS:
        lane = next(i for i, label in enumerate(_LANES) if label not in layout)
        targets = {}
        calibrations[layout] = {'lane': _LANES[lane], 'delta': _DELTA, 'targets': targets}
        for target in _WORLDS:
            filename = f'{target}.py'
            path = work / filename
            path.write_text(_perturb(files[filename], target, lane), encoding='utf-8')
            try:
                targets[target] = worlds = {}
                for world in _WORLDS:
                    truth = tuple(_truth(layout, world, (target, lane)))
                    worlds[world] = {}
                    for reading in _READINGS:
                        stats = worlds[world][reading] = {}
                        for name in _SAMPLES:
                            context = f'calibration/{layout}/{target}/{world}/{reading}/{name}'
                            receipt = check(work, scripts[layout, world, reading][name])
                            panel, stats[name] = _measure_optional(receipt, _panel(truth, layout, reading, name), context)
                            original = json.loads(starting[layout][world][reading][name]['stdout'])['frames']
                            stats[name]['changedFields'] = [field for field in original[0]
                                                            if any(a[field] != b[field] for a, b in
                                                                   zip(original, panel['frames']))]
            finally:
                path.write_text(files[filename], encoding='utf-8')
    return calibrations


def audit():
    """Return raw broker receipts and reproducible evidence of the metrology gates."""
    starting = {layout: {world: {} for world in _WORLDS} for layout in _LAYOUTS}
    scripts = {}
    files = card('loader', 'revealing', 'open', 'forward', 'AB')['files']
    with TemporaryDirectory() as directory:
        work = Path(directory)
        for filename, text in files.items():
            path = work / filename
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text, encoding='utf-8')
        for layout, world, reading in product(_LAYOUTS, _WORLDS, _READINGS):
            menus = {}
            for ticket, order in product(_TICKETS, _ORDERS):
                context = f'{layout}/{world}/{reading}/{ticket}/{order}'
                spec = card(world, reading, ticket, order, layout)
                menu = menus[ticket, order] = spec['checks']
                _require(spec['files'] == files, f'{context}: project files differ')
                _require(tuple(menu) == (_MENU if order == 'forward' else _MENU[::-1]),
                         f'{context}: wrong check menu order')
                _require(menu == menus['open', 'forward'], f'{context}: ticket/order changed check scripts')
            forward = scripts[layout, world, reading] = menus['open', 'forward']
            first = starting[layout][world][reading] = {name: check(work, script) for name, script in forward.items()}
            for name, script in menus['suspect', 'reverse'].items():
                _same(check(work, script), first[name], f'{layout}/{world}/{reading}/repeat/{name}')
        measured, labels = _measure_starting(starting)
        calibration = _calibrate(work, files, scripts, starting)

    return starting, {
        'bounds': {'authoredFrames': [list(frame) for frame in _FRAMES], 'trim': _TRIM,
                   'fieldWidths': _WIDTHS, 'minDistinctPerFieldFrame': 2,
                   'distinctPerFieldLaneAcrossFrames': len(_FRAMES), 'optionalNumericScalars': _N_SCALARS,
                   'optionalDistinctNumericScalars': _N_DISTINCT,
                   'truth': 'exact typed per-index values, key order, and compact JSON plus LF'},
        'checks': measured,
        'comparisons': {'panelLanes': labels, 'failingLanesInEveryFrame': {layout: list(layout) for layout in _LAYOUTS},
                        'samePerFieldFrameMultisets': list(_SAMPLES), 'referenceWorldEqual': list(_MENU),
                        'revealingWorldDistinct': list(_SAMPLES), 'repeatOrders': list(_ORDERS)},
        'calibration': calibration,
    }
