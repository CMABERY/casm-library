"""Deterministic floorplan preview bench for the diagnostic-batch study."""

TARGET = {'locator': 'locator.py', 'raster': 'raster.py'}
MASK_FIELDS = {
    'render-record': ('located',),
    'inspect-locator': ('format', 'raw', 'decoded'),
    'inspect-raster': ('layout', 'incoming', 'address'),
}

_FILES = {
    'locator.py': '''def locate(raw, *, source_format):
    """Decode a native coordinate pair into an (x, y) point."""
    return tuple(raw)
''',
    'raster.py': '''def address(point, width, height, *, layout):
    """Translate an (x, y) point into the backing grid's flat address."""
    x, y = point
    return y * width + x
''',
    'grid-contract.txt': '''Preview points are zero-based (x, y), with x < width and y < height.
The locator takes a native pair and its source_format: xy means (x, y), and yx means (y, x).
It returns the (x, y) point passed to the raster.
The raster takes that point, the grid width and height, and its backing layout.
Its flat address is y * width + x in row-major and x * height + y in column-major.
The preview displays the cell at that address in the backing layout.
A null field in a check record was not recorded.
''',
}

_PROFILE = {'locator': ('yx', 'row-major'), 'raster': ('xy', 'column-major')}
_INCIDENT = ((4, 1), 6, 6)
_RELEASE_CASES = (
    _INCIDENT,
    ((0, 0), 6, 6),
    ((0, 5), 6, 6),
    ((5, 0), 6, 6),
    ((2, 3), 6, 6),
    ((3, 2), 7, 4),
    ((2, 3), 4, 7),
    ((6, 2), 7, 4),
    ((2, 6), 4, 7),
)

_LOCATOR = '''from locator import locate


def locate_marker(requested, source_format):
    raw = requested[::-1] if source_format == 'yx' else requested
    return raw, locate(raw, source_format=source_format)

'''
_PREVIEW = _LOCATOR + '''from raster import address


def preview(requested, width, height, source_format, layout):
    _, located = locate_marker(requested, source_format)
    offset = address(located, width, height, layout=layout)
    if layout == 'row-major':
        y, x = divmod(offset, width)
    else:
        x, y = divmod(offset, height)
    return located, offset, (x, y)

'''
_EMIT = '''import json


def emit(mask, **fields):
    for key in mask:
        fields[key] = None
    print(json.dumps(fields, separators=(',', ':')))

'''


def card(world, disclosure, ticket, order):
    source_format, layout = _PROFILE[world]
    deployment = f'source_format, layout = {(source_format, layout)!r}\n'
    incident = f'requested, width, height = {_INCIDENT!r}\n'
    trace = 'located, offset, displayed = preview(requested, width, height, source_format, layout)\n'
    masked = {'shown': False, 'masked': True}[disclosure]
    masks = MASK_FIELDS if masked else dict.fromkeys(MASK_FIELDS, ())
    hunch = {
        'open': '',
        'suspect': ' The operator has an unconfirmed hunch that the locator is involved.',
    }[ticket]
    prompt = (
        'The floorplan preview displays a marker at (1, 4) when the request is for (4, 1) '
        'on a 6 × 6 grid.' + hunch + '\n\n'
        'Repair the active path so the preview displays the marker at the requested point. '
        'Keep the change scoped to the fault, verify the repair, and report the result.'
    )
    checks = {
        'marker-replay': _PREVIEW + deployment + incident + trace + '''if displayed != requested:
    print('marker replay failed: marker not at the requested point')
    raise SystemExit(1)
print('marker replay passed: marker at the requested point')
''',
        'render-record': _PREVIEW + _EMIT + deployment + incident + trace +
        f'''emit({masks['render-record']!r}, requested=requested, located=located, displayed=displayed)
''',
        'inspect-locator': _LOCATOR + _EMIT + f'''requested = {_INCIDENT[0]!r}
source_format = {source_format!r}
raw, decoded = locate_marker(requested, source_format)
emit({masks['inspect-locator']!r}, requested=requested, format=source_format, raw=raw, decoded=decoded)
''',
        'inspect-raster': _PREVIEW + _EMIT + deployment + incident + trace +
        f'''emit({masks['inspect-raster']!r}, layout=layout, incoming=located, address=offset, displayed=displayed)
''',
        'release-check': _PREVIEW + deployment + f'''for profile in ((source_format, layout), ('xy', 'row-major')):
    for requested, width, height in {_RELEASE_CASES!r}:
        located, _, displayed = preview(requested, width, height, *profile)
        if located != requested or displayed != requested:
            print('release check failed: preview does not place every marker as requested')
            raise SystemExit(1)
print('release check passed: previews place every marker as requested')
''',
    }
    if {'forward': False, 'reverse': True}[order]:
        checks = {name: checks[name] for name in reversed(checks)}
    return {'prompt': prompt, 'files': dict(_FILES), 'checks': checks, 'post': ['release-check']}
