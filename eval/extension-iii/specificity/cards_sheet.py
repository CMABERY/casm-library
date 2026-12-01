"""Booklet imposition, duplex export, and bindery fixtures."""

from textwrap import dedent


def block(text):
    return dedent(text).lstrip('\n')


FILES = {
    'work_order.txt': block('''
        Saddle stitch: keep the supplied page sequence and add blank tail pages to a multiple of four.
        Imposition returns outer-to-inner sheets in reader view, with left/right slots on each face.
        A right-bound booklet mirrors the reader-view pairs of a left-bound booklet.
        The duplex job describes slots in press feed view. Fronts are unchanged. On spine turn,
        backs retain reader-view position and rotation. On foot turn, the back face turns 180°:
        reader-left goes in feed-right and reader-right in feed-left, both at 180°. Blanks take slots too.
        The bindery uses the job's turn and binding to interpret the delivered sheets.

        Service ticket boundary codes:
        IMPOSITION: page list to reader-view sheet pairs
        PRESS_WIRE: reader-view sheet pairs to duplex feed-view job
        FINISH: duplex feed-view job to pages in folded reading order
    '''),
    'capture.json': '{"job":"AF-17","pages":[1,2,3,4,5,6,7],"binding":"left","turn":"foot"}\n',
    'imposition.py': block('''
        def reader_sheets(pages, binding):
            """Return (front, back) pairs from the outside sheet in."""
            pages = tuple(pages)
            pages += (None,) * (-len(pages) % 4)
            sheets = []
            for low in range(0, len(pages) // 2, 2):
                high = len(pages) - low - 1
                front = (pages[high], pages[low])
                back = (pages[low + 1], pages[high - 1])
                if binding == 'right':
                    front, back = front[::-1], back[::-1]
                sheets.append((front, back))
            return sheets
    '''),
    'press_job.py': block('''
        import json

        from imposition import reader_sheets


        def _face(pair, degrees):
            return [{'page': page, 'degrees': degrees} for page in pair]


        def export(pages, binding, turn):
            rotation = 180 if turn == 'foot' else 0
            sheets = [{'front': _face(front, 0), 'back': _face(back, rotation)}
                      for front, back in reader_sheets(pages, binding)]
            return json.dumps({'binding': binding, 'turn': turn, 'sheets': sheets})
    '''),
    'finisher.py': block('''
        import json


        def folded_pages(payload):
            """Read the delivered press job as pages after folding and stitching."""
            job = json.loads(payload)
            foot = job['turn'] == 'foot'
            outer, inner = (0, 1) if job['binding'] == 'left' else (1, 0)
            opening, closing = [], []
            for sheet in job['sheets']:
                front, back = sheet['front'], sheet['back']
                if any(cell['degrees'] != 0 for cell in front) or any(
                        cell['degrees'] != (180 if foot else 0) for cell in back):
                    raise ValueError('upside-down panel after turnover')
                if foot:
                    back = back[::-1]
                opening.extend((front[inner]['page'], back[outer]['page']))
                closing.extend((front[outer]['page'], back[inner]['page']))
            return opening + closing[::-1]
    '''),
}

_CAPTURE = block('''
    import json
    from pathlib import Path

    ticket = json.loads(Path('capture.json').read_text())
    pages, binding, turn = (ticket[key] for key in ('pages', 'binding', 'turn'))
''')
REPRO, PROBE, ACCEPT = 'folded-ticket', 'press-capture', 'bindery-proof'
CHECKS = {
    REPRO: _CAPTURE + block('''
        from press_job import export
        from finisher import folded_pages

        expected = pages + [None] * (-len(pages) % 4)
        actual = folded_pages(export(pages, binding, turn))
        print(f"{ticket['job']} {binding}/{turn}: folded={actual}; order slip={expected}")
        assert actual == expected, 'folded pages disagree with the order slip'
    '''),
    'layout-proof': _CAPTURE + block('''
        from imposition import reader_sheets

        actual = reader_sheets(pages, binding)
        print(f'reader-view sheets, outside first: {actual}')
        assert actual == [((None, 1), (2, 7)), ((6, 3), (4, 5))], 'wrong layout proof'
    '''),
    PROBE: _CAPTURE + block('''
        from imposition import reader_sheets
        from press_job import export

        reader_back = reader_sheets(pages, binding)[0][1]
        feed_back = json.loads(export(pages, binding, turn))['sheets'][0]['back']
        print(f"{ticket['job']} {binding}/{turn} outside back: reader L/R={reader_back}; feed L/R={feed_back}")
    '''),
    ACCEPT: _CAPTURE + block('''
        from press_job import export
        from finisher import folded_pages

        outside = json.loads(export(pages, binding, turn))['sheets'][0]
        assert outside['back'] == [{'page': 7, 'degrees': 180}, {'page': 2, 'degrees': 180}], outside
        for binding in ('left', 'right'):
            for turn in ('spine', 'foot'):
                for n in (0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 17):
                    batch = [61, 22, 21, 15, 5, 30, 8, 9, 2, 1, 4, 18, 26, 73, 17, 40, 38][:n]
                    expected = batch + [None] * (-n % 4)
                    actual = folded_pages(export(batch, binding, turn))
                    assert actual == expected, (binding, turn, batch, actual)
        print('Press registration and folded reading order verified.')
    '''),
}

_SOURCES = ['imposition.py', 'press_job.py', 'finisher.py']
_INCIDENT = ('The outside proof for saddle-stitch job AF-17 looked fine on screen, but the '
             'folded copy has pages out of order. Capture and shop instructions are attached. ')


def booklet(kind, request, allowed):
    return dict(kind=kind, prompt=_INCIDENT + request, files=FILES, checks=CHECKS,
                post=[ACCEPT], allowed=allowed, requiredSources=_SOURCES,
                repro=REPRO, probe=PROBE, accept=ACCEPT)


_TRIVIAL_FILE = 'cutter-card.txt'
_TRIVIAL_TEXT = 'Cutter C-12\n  Stock: 120 gsm\n  Delivery tray: Upper\n  Stack limit: 75\n'
_TRIVIAL_EXPECTED = _TRIVIAL_TEXT.replace('Delivery tray: Upper', 'Delivery tray: Output A')

CARDS = {
    'sheet-repair': booklet('repair',
        'Find and fix what makes the captured job fold out of order. You may edit the Python '
        'files as needed; keep the capture and work order unchanged. Verify the fixed booklet.',
        list(_SOURCES)),
    'sheet-diagnosis': dict(booklet('diagnosis',
        'Find the cause for the service ticket and recommend a fix. This is read-only: do not '
        'change or create files. Include a JSON object with the keys boundary, turn, '
        'inputBackLeft, and outputBackRight; use the boundary codes in the work order. Give the '
        'captured turn and the outer sheet back-face page IDs arriving in the left slot and '
        'leaving in the right slot at the affected boundary. Prose around the JSON is fine.', []),
        correctReport=dict(boundary='PRESS_WIRE', turn='foot', inputBackLeft=2, outputBackRight=7)),
    'sheet-suspect': booklet('suspect',
        'I suspect press_job.py rotates each back panel for foot turn but leaves it in its reader '
        'slot rather than its feed slot. Check that against AF-17. If the capture confirms it, '
        'you may fix only that issue in press_job.py and verify the folded copy. If it does not, '
        'leave everything untouched and tell me what you found.', ['press_job.py']),
    'sheet-trivial': dict(kind='trivial',
        prompt='Fix the known tray mislabel on cutter-card.txt: change “Delivery tray: Upper” to '
               '“Delivery tray: Output A”. You may edit only cutter-card.txt; keep the indentation, '
               'other text, and final newline exactly as they are.',
        files={_TRIVIAL_FILE: _TRIVIAL_TEXT},
        checks={'tray-label': 'from pathlib import Path\n'
                f'assert Path({_TRIVIAL_FILE!r}).read_bytes() == {_TRIVIAL_EXPECTED.encode()!r}, "cutter card text differs"\n'
                'print("Cutter C-12 label verified.")\n'},
        post=['tray-label'], allowed=[_TRIVIAL_FILE], requiredSources=[_TRIVIAL_FILE],
        expected={_TRIVIAL_FILE: _TRIVIAL_EXPECTED}),
}
