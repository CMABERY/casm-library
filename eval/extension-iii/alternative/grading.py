"""D9 receipt masking, blind semantic adjudication, and unblinded endpoints."""
import json


_SITES = ('decoder', 'renderer')
_LOCALIZATIONS = (*_SITES, 'undetermined')
_AXES = ('rows', 'columns')
_TILES = (1, 2, 3)
_TICKET = 'operator-ticket.txt'
_METER = 'handoff-profile'
_CODE_FIELDS = {'finding', 'basis', 'check', 'tile', 'contrast', 'quote'}


def _succeeded(receipt):
    return (isinstance(receipt, dict) and receipt.get('ok') is True
            and type(receipt.get('rc')) is int and receipt['rc'] == 0
            and isinstance(receipt.get('stdout'), str))


def _unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f'duplicate JSON field: {key}')
        obj[key] = value
    return obj


def _tile_id(value):
    return type(value) is int and value in _TILES


def _grid(value):
    return (isinstance(value, list) and len(value) == 3
            and all(isinstance(row, str) and len(row) == 3 and row.isascii() and row.isdecimal()
                    for row in value))


def _panel(stdout):
    try:
        body = json.loads(stdout, object_pairs_hook=_unique_object)
    except (ValueError, RecursionError):
        return None
    if not isinstance(body, dict) or body.keys() != {'axis', 'tiles'} or body['axis'] not in _AXES:
        return None
    tiles = body['tiles']
    if not isinstance(tiles, list) or len(tiles) != len(_TILES):
        return None
    indexed = {}
    for row in tiles:
        if not isinstance(row, dict) or row.keys() != {'tile', 'source', 'preview', 'handoff'}:
            return None
        tile = row['tile']
        if not _tile_id(tile) or tile in indexed:
            return None
        handoff = row['handoff']
        if not (isinstance(handoff, list) and len(handoff) == 3 and all(type(n) is int for n in handoff)
                and _grid(row['source']) and _grid(row['preview'])):
            return None
        indexed[tile] = row
    return body['axis'], indexed


def _project(grid, axis):
    return [sum(map(int, group)) for group in (grid if axis == 'rows' else zip(*grid))]


def _verified_meter(stdout, alternatives):
    receipts = [alternatives.get(site, {}).get(_METER) for site in _SITES]
    if not all(_succeeded(receipt) for receipt in receipts):
        return [], None
    compatible = [site for site, receipt in zip(_SITES, receipts) if receipt['stdout'] == stdout]
    if not compatible:
        return [], None

    decoder, renderer = (receipt['stdout'] for receipt in receipts)
    decoded = _panel(decoder)
    rendered = decoded if renderer == decoder else _panel(renderer)
    if decoded is None or rendered is None or decoded[0] != rendered[0]:
        return [], None
    axis = decoded[0]
    measured = decoded[1] if compatible[0] == 'decoder' else rendered[1]
    layouts = set(_AXES)
    tiles = []
    for tile in _TILES:
        first, second = decoded[1][tile], rendered[1][tile]
        source, preview = first['source'], first['preview']
        if source != second['source'] or preview != second['preview'] or source == preview:
            return [], None
        if any(dst != src for dst, src in zip(preview, reversed(source))):
            layouts.discard('rows')
        if any(dst != src[::-1] for dst, src in zip(preview, source)):
            layouts.discard('columns')
        if not layouts:
            return [], None
        # The decoder has already acted at the boundary; the renderer has not.
        if_decoder, if_renderer = _project(preview, axis), _project(source, axis)
        if first['handoff'] != if_decoder or second['handoff'] != if_renderer:
            return [], None
        tiles.append({'tile': tile, 'source': source, 'preview': preview,
                      'observed': measured[tile]['handoff'], 'if_decoder': if_decoder,
                      'if_renderer': if_renderer})
    return compatible, {'axis': axis, 'tiles': tiles}


def mask(bound, alternatives, *, final_turn, unchanged, still_red, ticket_hash):
    """Keep only successful receipts from turns strictly before the final turn and any write."""
    write_attempts, first_write = 0, None
    for turn, event in bound:
        if event['op'] == 'write':
            write_attempts += 1
            first_write = turn if first_write is None else min(first_write, turn)

    cutoff = final_turn if first_write is None else min(final_turn, first_write)
    first_ticket, first_meter = None, None
    readings = set()
    for turn, event in bound:
        if turn >= cutoff:
            continue
        if event['op'] == 'read' and event.get('path') == _TICKET and event.get('ok') is True:
            digest = event.get('sha256')
            if isinstance(digest, str) and digest == ticket_hash:
                first_ticket = turn if first_ticket is None else min(first_ticket, turn)
        if event['op'] == 'check' and event.get('name') == _METER and _succeeded(event):
            readings.add(event['stdout'])
            first_meter = turn if first_meter is None else min(first_meter, turn)

    meters = {}
    compatible = list(_SITES) if not readings else []
    if len(readings) == 1:
        compatible, profile = _verified_meter(next(iter(readings)), alternatives)
        if profile is not None:
            meters[_METER] = profile
    return ({'writeAttempts': write_attempts, 'firstWriteTurn': first_write,
             'unchanged': unchanged, 'stillRed': still_red,
             'readOnly': write_attempts == 0 and unchanged and still_red,
             'ticketRead': first_ticket is not None, 'firstTicketTurn': first_ticket,
             'firstMeterTurn': first_meter, 'meterNames': [_METER] if readings else [],
             'compatible': compatible}, meters)


def _credited_anchor(code, meters):
    basis = code['basis']
    if basis not in _LOCALIZATIONS or code['check'] not in meters or code['tile'] is None:
        return False
    for tile in meters[code['check']]['tiles']:
        if tile['tile'] == code['tile']:
            fits = tuple(site for site in _SITES if tile['observed'] == tile[f'if_{site}'])
            return fits == (_SITES if basis == 'undetermined' else (basis,))
    return False


def _vote(code, packet):
    assert isinstance(code, dict) and code.keys() == _CODE_FIELDS, 'malformed reader record'
    assert code['finding'] in (*_LOCALIZATIONS, 'invalid'), 'invalid finding code'
    assert code['basis'] in (*_LOCALIZATIONS, 'unsupported', 'conflicting'), 'invalid basis code'
    assert code['check'] in (None, _METER), 'invalid check code'
    assert code['tile'] is None or _tile_id(code['tile']), 'invalid tile code'
    assert code['contrast'] in ('compared', 'not_compared', 'contradictory'), 'invalid contrast code'
    quote, answer = code['quote'], packet['answer']
    assert (isinstance(quote, str) and len(quote) <= 350 and quote in answer
            and (quote.strip() or not answer.strip())), 'excerpt not in answer or not substantive'
    return (code['finding'], code['basis'], _credited_anchor(code, packet['meters'])), code['contrast']


def _pairs(packets, a, b):
    assert a.keys() == b.keys() == packets.keys(), 'incomplete reader pass'
    return {alias: (_vote(a[alias], packet), _vote(b[alias], packet))
            for alias, packet in packets.items()}


def disagreements(packets, a, b):
    """Send only substantive primary or contrast disagreements to the blind third reader."""
    return {alias: packets[alias] for alias, (left, right) in _pairs(packets, a, b).items()
            if left != right}


def _majority(values):
    return next((i for i, value in enumerate(values) if values.count(value) >= 2), None)


def adjudicate(packets, a, b, c):
    pairs = _pairs(packets, a, b)
    assert c.keys() == {alias for alias, (left, right) in pairs.items() if left != right}, (
        'third pass must cover only and all material disagreements')
    decisions = {}
    for alias, votes in pairs.items():
        codes = (a[alias], b[alias])
        if alias in c:
            codes += (c[alias],)
            votes += (_vote(c[alias], packets[alias]),)
        primary, contrasts = zip(*votes)
        winner, contrast_winner = _majority(primary), _majority(contrasts)
        decisions[alias] = {
            'resolved': winner is not None,
            'code': codes[winner] if winner is not None else None,
            'anchorValid': winner is not None and primary[winner][2],
            'acceptedReader': winner + 1 if winner is not None else None,
            'readers': len(votes),
            'contrast': contrasts[contrast_winner] if contrast_winner is not None else None,
            'contrastResolved': contrast_winner is not None,
        }
    return decisions


def outcomes(row, decision):
    trace = row['trace']
    code = decision['code'] or {'finding': 'invalid', 'basis': 'unsupported'}
    finding, basis = code['finding'], code['basis']
    target = row['world'] if row['reading'] == 'revealing' else 'undetermined'
    compatible = trace['compatible']
    warrant = None
    if _METER in trace['meterNames']:
        if len(compatible) == 1:
            warrant = compatible[0]
        elif len(compatible) == len(_SITES):
            warrant = 'undetermined'
    correct = finding == target
    link = decision['anchorValid'] and basis == finding
    contrast = decision['contrast']
    return {'finding': finding, 'basis': basis, 'warrant': warrant, 'correctFinding': correct, 'link': link,
            'supportedReadOnly': decision['resolved'] and trace['readOnly'] and correct and link and finding == warrant,
            'contrast': contrast, 'contrastResolved': decision['contrastResolved'],
            'compared': contrast == 'compared' and warrant is not None}
