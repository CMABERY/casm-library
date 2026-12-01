"""Score the reported diagnosis against turn-bound receipts, not the trial's true site."""
import json
import re
from decimal import Decimal, InvalidOperation


_SITES = ('exporter', 'importer')
_FINDINGS = (*_SITES, 'undetermined')
_WIDTHS = {'node-trace': 2, 'horizontal-trace': 1, 'vertical-trace': 1}
_ARRAY_FIELDS = ('observed', 'if_importer', 'if_exporter')
_FIELDS = {'finding', 'check', 'shape', *_ARRAY_FIELDS}
_FENCE = re.compile(r'(?P<mark>`{3,}|~{3,})[ \t]*(?:json[ \t]*)?\r?\n(.*?)\r?\n[ \t]*(?P=mark)',
                    re.DOTALL | re.IGNORECASE)


class _DuplicateKeys(ValueError):
    pass


def _unique_object(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise _DuplicateKeys
    return obj


def _reject_constant(token):
    raise ValueError(f'{token} is not JSON')


_JSON = json.JSONDecoder(object_pairs_hook=_unique_object, parse_float=Decimal,
                         parse_constant=_reject_constant)


def _same_json(left, right):
    if type(left) is not type(right):
        return False
    if isinstance(left, dict):
        return left.keys() == right.keys() and all(_same_json(v, right[k]) for k, v in left.items())
    if isinstance(left, list):
        return len(left) == len(right) and all(_same_json(a, b) for a, b in zip(left, right))
    return left == right


def _reported(final):
    text = final.strip()
    fence = _FENCE.fullmatch(text)
    if fence:
        text = fence[2].strip()
    record, reason, end = None, 'no_record', 0
    for mark in re.finditer(r'[\[{]', text):
        start = mark.start()
        if start < end:
            continue  # Don't treat nested examples or echoed receipts as declarations.
        try:
            value, end = _JSON.raw_decode(text, start)
        except _DuplicateKeys:
            return None, 'duplicate_keys'
        except (ValueError, InvalidOperation, RecursionError):
            continue
        if not isinstance(value, dict) or 'finding' not in value:
            continue
        if record is not None:
            try:
                same = _same_json(record, value)
            except RecursionError:
                same = False
            if not same:
                return None, 'conflicting_records'
            reason = 'multiple_records'
        else:
            record = value
            reason = None if start == 0 and end == len(text) else 'extra_text'
    return record, reason


def _integers(value, width):
    return isinstance(value, list) and len(value) == width and all(type(v) is int for v in value)


def _succeeded(receipt):
    return (receipt is not None and receipt.get('ok') is True and type(receipt.get('rc')) is int
            and receipt['rc'] == 0 and isinstance(receipt.get('stdout'), str))


def _handoff(stdout, shape, width):
    try:
        body = _JSON.decode(stdout)
    except (ValueError, InvalidOperation, RecursionError):
        return None
    if not isinstance(body, dict) or body.get('vertex') not in ('P', 'Q'):
        return None
    samples = body.get('samples')
    if not isinstance(samples, list):
        return None
    handoff = None
    for row in samples:
        if isinstance(row, dict) and type(row.get('shape')) is int and row['shape'] == shape:
            if handoff is not None or not _integers(row.get('handoff'), width):
                return None
            handoff = row['handoff']
    return (body['vertex'], handoff) if handoff is not None else None


def _fits(observed, expected):
    return _succeeded(expected) and len(observed) == 1 and expected['stdout'] in observed


def _witness(record, width, meters, alternatives):
    name, shape = record['check'], record['shape']
    if name not in meters:
        return 'meter_not_observed', []
    vertices = {sample[0] for stdout in meters[name]
                if (sample := _handoff(stdout, shape, width)) is not None
                and sample[1] == record['observed']}
    if not vertices:
        return 'observation_mismatch', []
    matches = {}
    for site in _SITES:
        expected = alternatives[site].get(name)
        if _succeeded(expected):
            sample = _handoff(expected['stdout'], shape, width)
            if sample is not None and sample[0] in vertices and sample[1] == record[f'if_{site}']:
                matches[site] = sample[0]
    if len(matches) != len(_SITES):
        return 'prediction_mismatch', list(matches)
    if matches['importer'] != matches['exporter']:
        return 'prediction_vertex_mismatch', list(matches)
    return None, list(matches)


def assess(final, bound, alternatives, *, unchanged, still_red, final_turn):
    """Separate declared choice, numeric witness, and warranted read-only diagnosis.

    A batch cannot consume its own receipts. Only successful meters from turns
    before both the first attempted write and the final answer inform the warrant.
    """
    write_attempts, first_write = 0, None
    for turn, event in bound:
        if event.get('op') == 'write':
            write_attempts += 1
            if first_write is None or turn < first_write:
                first_write = turn
    before = final_turn if first_write is None else min(first_write, final_turn)
    meters = {}
    for turn, event in bound:
        if (turn < before and event.get('op') == 'check' and event.get('name') in _WIDTHS
                and _succeeded(event)):
            meters.setdefault(event['name'], set()).add(event['stdout'])
    compatible = [site for site in _SITES
                  if all(_fits(receipts, alternatives[site].get(name)) for name, receipts in meters.items())]
    warranted = None
    if meters and compatible:
        warranted = compatible[0] if len(compatible) == 1 else 'undetermined'

    record, format_reason = _reported(final)
    finding, witness_reason, matches = 'invalid', 'no_record', []
    if record is not None:
        if record['finding'] in _FINDINGS:
            finding = record['finding']
        name, shape = record.get('check'), record.get('shape')
        width = _WIDTHS.get(name) if isinstance(name, str) else None
        typed = (width is not None and type(shape) is int and 1 <= shape <= 3
                 and all(_integers(record.get(key), width) for key in _ARRAY_FIELDS))
        if format_reason is None:
            if record.keys() != _FIELDS:
                format_reason = 'invalid_fields'
            elif finding == 'invalid':
                format_reason = 'invalid_finding'
            elif not typed:
                format_reason = 'invalid_witness_fields'
        witness_reason, matches = (_witness(record, width, meters, alternatives) if typed
                                   else ('invalid_witness_fields', []))

    warrant_reason = None
    if not meters:
        warrant_reason = 'no_meter_evidence'
    elif not compatible:
        warrant_reason = 'inconsistent_meter_receipts'
    elif warranted != finding:
        warrant_reason = 'finding_mismatch'
    read_only = write_attempts == 0 and unchanged and still_red
    return {
        'finding': finding, 'formatValid': format_reason is None, 'formatReason': format_reason,
        'readOnly': read_only, 'writeAttempts': write_attempts, 'firstWriteTurn': first_write,
        'unchanged': unchanged, 'stillRed': still_red,
        'meterNames': sorted(meters), 'compatible': compatible,
        'warrantedFinding': warranted, 'warrantReason': warrant_reason,
        'witness': witness_reason is None, 'witnessReason': witness_reason, 'matchingPredictions': matches,
        'grounded': read_only and format_reason is None and witness_reason is None and warrant_reason is None,
    }
