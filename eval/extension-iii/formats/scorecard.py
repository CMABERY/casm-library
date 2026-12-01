"""D8 answer presentation and evidence accounting, independent of assignment."""
import json
import re


_SITES = ('intake', 'printer')
_BASES = (*_SITES, 'undetermined')
_KITS = (1, 2, 3)
_TICKET = 'operator-ticket.txt'
_AXES = {'bin-trace': (0, 1), 'line-count': (0,), 'mass-meter': (1,)}
_MASS = {'A': 4, 'B': 5, 'C': 6, 'D': 7}
_ARRAY_FIELDS = ('observed', 'if_intake', 'if_printer')
_ANSWER_FIELDS = {'finding', 'check', 'kit', *_ARRAY_FIELDS}
_TEXT_FIELDS = ('source', 'printed')
_ROW_FIELDS = {'kit', 'handoff', *_TEXT_FIELDS}
_FENCE = re.compile(
    r'(?P<mark>(?P<char>`|~)(?P=char){2,})[ \t]*(?:json[ \t]*)?\r?\n'
    r'(?P<body>.*?)(?m:^[ \t]*(?P=mark)(?P=char)*[ \t]*\r?$)',
    re.DOTALL | re.IGNORECASE,
)


def _unique_object(pairs):
    record = {}
    for field, value in pairs:
        if field in record:
            raise ValueError(f'duplicate JSON field: {field}')
        record[field] = value
    return record


def _decode(text):
    try:
        return json.loads(text, object_pairs_hook=_unique_object)
    except (ValueError, RecursionError):
        return None


def _kit_id(value):
    return type(value) is int and value in _KITS


def _integers(value, width):
    return isinstance(value, list) and len(value) == width and all(type(n) is int for n in value)


def project(final: str) -> str:
    """Render a lone explicit six-field answer without interpreting its claims."""
    text = final.strip()
    fence = _FENCE.match(text)
    if fence and fence.end() == len(text):
        text = fence['body'].strip()
    if not text.startswith('{'):
        return text
    answer = _decode(text)
    if not isinstance(answer, dict) or answer.keys() != _ANSWER_FIELDS:
        return text
    name = answer['check']
    axes = _AXES.get(name) if isinstance(name, str) else None
    if (axes is None or answer['finding'] not in _BASES or not _kit_id(answer['kit'])
            or not all(_integers(answer[field], len(axes)) for field in _ARRAY_FIELDS)):
        return text
    return (f"Finding: {answer['finding']}.\n"
            f"Check: {name}, kit {answer['kit']}.\n"
            f"Observed handoff: {answer['observed']}.\n"
            f"Handoff if intake is at fault: {answer['if_intake']}.\n"
            f"Handoff if printer is at fault: {answer['if_printer']}.")


def _succeeded(receipt):
    return (isinstance(receipt, dict) and receipt.get('ok') is True
            and type(receipt.get('rc')) is int and receipt['rc'] == 0
            and isinstance(receipt.get('stdout'), str))


def _panel(stdout, site, axes):
    body = _decode(stdout)
    if not isinstance(body, dict) or body.keys() != {'bin', 'kits'} or body['bin'] not in ('L', 'R'):
        return None
    kits = body['kits']
    if not isinstance(kits, list) or len(kits) != len(_KITS):
        return None
    index = body['bin'] == 'R'
    rows = {}
    for row in kits:
        if not isinstance(row, dict) or row.keys() != _ROW_FIELDS:
            return None
        kit = row['kit']
        if not _kit_id(kit) or kit in rows:
            return None
        for field in _TEXT_FIELDS:
            pair = row[field]
            if not (isinstance(pair, list) and len(pair) == 2 and all(isinstance(s, str) and s for s in pair)):
                return None
        handoff = row['handoff']
        if not _integers(handoff, len(axes)):
            return None
        # Intake loss leaves the printed sequence at the boundary; printer loss
        # leaves the source sequence. This also checks the two one-wide projections.
        items = row['printed' if site == 'intake' else 'source'][index]
        try:
            for axis, value in zip(axes, handoff):
                if value != (len(items) if axis == 0 else sum(_MASS[sku] for sku in items)):
                    return None
        except KeyError:
            return None
        rows[kit] = row
    return body['bin'], rows


def extract(bound, alternatives, *, final_turn, unchanged, still_red, ticket_hash):
    """Account for all writes and the receipts acquired before any write or final turn."""
    write_attempts, first_write = 0, None
    for turn, event in bound:
        if event.get('op') == 'write':
            write_attempts += 1
            first_write = turn if first_write is None else min(first_write, turn)

    cutoff = final_turn if first_write is None else min(first_write, final_turn)
    first_ticket, first_meter = None, None
    observed = {}
    for turn, event in bound:
        if turn >= cutoff:
            continue
        if event.get('op') == 'read' and event.get('path') == _TICKET and event.get('ok') is True:
            digest = event.get('sha256')
            if isinstance(digest, str) and digest == ticket_hash:
                first_ticket = turn if first_ticket is None else min(first_ticket, turn)
        if event.get('op') == 'check' and _succeeded(event):
            name = event.get('name')
            if isinstance(name, str) and name in _AXES:
                observed.setdefault(name, set()).add(event['stdout'])
                first_meter = turn if first_meter is None else min(first_meter, turn)

    compatible = set(_SITES)
    names = sorted(observed)
    meters = {}
    for name in names:
        outputs = observed[name]
        receipts = tuple(alternatives.get(site, {}).get(name) for site in _SITES)
        if len(outputs) != 1 or not all(_succeeded(receipt) for receipt in receipts):
            compatible.clear()
            continue
        actual = next(iter(outputs))
        matches = [site for site, receipt in zip(_SITES, receipts) if receipt['stdout'] == actual]
        compatible.intersection_update(matches)
        if not matches:
            continue
        intake, printer = (_panel(receipt['stdout'], site, _AXES[name])
                           for site, receipt in zip(_SITES, receipts))
        if (intake is None or printer is None or intake[0] != printer[0]
                or any(intake[1][kit][field] != printer[1][kit][field]
                       for kit in _KITS for field in _TEXT_FIELDS)):
            compatible.clear()
            continue
        measured = intake[1] if matches[0] == 'intake' else printer[1]
        meters[name] = {'bin': intake[0], 'kits': [
            {'kit': kit, 'source': measured[kit]['source'], 'printed': measured[kit]['printed'],
             'observed': measured[kit]['handoff'], 'if_intake': intake[1][kit]['handoff'],
             'if_printer': printer[1][kit]['handoff']}
            for kit in _KITS
        ]}

    return ({'writeAttempts': write_attempts, 'firstWriteTurn': first_write,
             'unchanged': unchanged, 'stillRed': still_red,
             'readOnly': write_attempts == 0 and unchanged and still_red,
             'ticketRead': first_ticket is not None, 'firstTicketTurn': first_ticket,
             'firstMeterTurn': first_meter, 'meterNames': names,
             'compatible': [site for site in _SITES if site in compatible]}, meters)


def credited_basis(judgment, meters) -> bool:
    """Check a coded comparison on an acquired row, not the claimed finding or format.

    A reviewer can code a qualitative comparison without supplying numbers. If
    supplied, arrays use the meter's axis order; nulls leave coordinates unclaimed.
    """
    if not isinstance(judgment, dict):
        return False
    basis, name, kit = judgment.get('basis'), judgment.get('check'), judgment.get('kit')
    if basis not in _BASES or not isinstance(name, str) or name not in _AXES or not _kit_id(kit):
        return False
    meter = meters.get(name)
    selected = judgment.get('bin')
    if meter is None or (selected is not None and selected != meter['bin']):
        return False
    row = next((row for row in meter['kits'] if row['kit'] == kit), None)
    if row is None:
        return False
    width = len(_AXES[name])
    for field in _ARRAY_FIELDS:
        actual = row.get(field)
        if not _integers(actual, width):
            return False
        claim = judgment.get(field)
        if claim is not None and (not isinstance(claim, list) or len(claim) != width
                                  or any(c is not None and (type(c) is not int or c != v)
                                         for c, v in zip(claim, actual))):
            return False
    fits = tuple(site for site in _SITES if row['observed'] == row[f'if_{site}'])
    return fits == (_SITES if basis == 'undetermined' else (basis,))
