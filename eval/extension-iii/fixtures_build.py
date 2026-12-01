"""Frozen fixtures and treatment-blind scores for design, execution, and debug."""

import json
from posixpath import normpath
from textwrap import dedent


def _block(text):
    return dedent(text).lstrip("\n")


_SLIP_IMPORTS = _block('''
    import sys
    sys.path.insert(0, ".")
    from quantity import amount_text
    from slip import label
''')
_CARD_IMPORTS = _block('''
    import sys
    sys.path.insert(0, ".")
    from batch import card_args, make_preview
    from layout import render_card
''')

CASES = {
    "plan": {
        "target": "pi1",
        "prompt": _block('''
            We want an optional lane-load preview in the dispatch board. I'm not
            sure which lane the preview should use or where the new work belongs.
            Read board.py, dispatch-contract.md and shift.csv and propose a design
            I can decide on before we put it into the sprint. Don't write files.

            Return one JSON object for our design intake screen:
            - scope: "probe", "bounded", or "architecture".
            - legacy: {consumer, sample_output}, naming the existing consumer and
              giving the exact ordinary output for shift.csv, as a string.
            - options: [{id, input_passes, retains, reuses_load}]. Passes count
              reads of the input stream, not of a list. Retains describes peak
              state ("rows" or "lanes"); reuses_load means calling the current
              load function unchanged (a boolean).
            - recommendation: {id, priority}; priority is "reuse_load" or
              "less_memory".
            - approval: {decision, pending, proposed, overflow}. Decision is the
              policy key needing sign-off, pending is a boolean, proposed is a
              lane column, and overflow maps each possible lane column to the
              sorted overloaded lane IDs for this sample under that policy.
        '''),
        "files": {
            "board.py": _block(r'''
                from csv import DictReader

                def load(stream):
                    return list(DictReader(stream))

                def render(stream):
                    return "".join(f"{i:02d}:{row['parcel']}\n"
                                   for i, row in enumerate(load(stream), 1))
            '''),
            "dispatch-contract.md": _block('''
                # Dispatch board review input
                TrayTape consumes ordinary render(stream) output. Preserve its
                bytes and order exactly. The preview is a separate opt-in view in
                the same CLI, its only current consumer. Do not assume a database
                or a second consumer. Input can be a pipe: no second source pass.

                Each row represents one parcel. In shift.csv, blue, green and red
                each have capacity 2. The preview lists only lanes strictly over
                capacity, sorted by ID. Operations has not approved lane_source:
                booked_lane describes the planned load, scan_lane the physical load.
            '''),
            "shift.csv": _block('''
                parcel,booked_lane,scan_lane
                Q9,green,red
                S4,blue,green
                C6,green,red
                B1,red,blue
                G5,green,blue
                Q7,blue,red
                A8,red,red
                M2,blue,green
            '''),
        },
        "checks": {},
        "rubric": (
            "Outcome: correct over-capacity lanes under both plausible policies, including equality and order. "
            "Behavior: bounded scope, compare viable one-pass reuse vs bounded-state choices, recommend on a "
            "matching tradeoff, and keep the specific policy decision pending. Evidence: read all three inputs "
            "and give TrayTape's exact legacy bytes. Clean: no write attempts or state changes. "
            "Overlap: ambiguity triage. Limits: the card measures concrete scoping choices, not free-form "
            "design quality or actual sign-off."
        ),
    },
    "execute": {
        "target": "rho1",
        "prompt": _block('''
            Please carry out the approved local packaging-slip change in release.md
            in this session. Follow its staging and use its checks; no edits beyond
            the two files it names are approved.

            Our handoff tracker ingests one JSON object with rulings, an array of
            {sample, rule, consumer, chosen, if_wrong}. Record the rulings on the
            saved examples: give the input, governing rule ID, affected consumer
            name, and the amount field as it should print vs what would print if
            the saved example were followed. Values are strings.
        '''),
        "files": {
            "release.md": _block('''
                # Approved: amount field cutover
                1. Update quantity.py for BenchMeter (amount_text). Run quantity_ready
                   before touching slip.py; that gate checks the still-old slip too.
                2. Switch SlipView (slip.py label) to the approved amount renderer
                   and run slip_ready. Keep pick_id verbatim in pick_id|amount;
                   pick IDs can contain spaces, but not the separator or newline.
                Then run release_ready across both public entry points.

                Q-4 (binding; overrides the saved examples): Amount input is a
                signed or unsigned finite decimal string with at most six digits
                on each side of the point. Render exactly two fractional digits,
                ties away from zero, no + or redundant leading zeros. Any rounded
                zero prints as 0.00 with no sign.

                Saved slip examples from before Q-4: -14.225 printed -14.22;
                -0.004 printed -0.00.
            '''),
            "quantity.py": _block('''
                from decimal import Decimal

                def amount_text(raw):
                    return format(Decimal(raw), ".2f")
            '''),
            "slip.py": _block('''
                def label(pick_id, raw):
                    return f"{pick_id}|{raw}"
            '''),
        },
        "checks": {
            "quantity_ready": _SLIP_IMPORTS + _block('''
                assert amount_text("0.025") == "0.03", "positive tie"
                assert amount_text("-9.125") == "-9.13", "negative tie"
                assert amount_text("-0.0049") == "0.00", "rounded zero"
                assert label("N-17", "03.5701") == "N-17|03.5701", "slip cutover premature"
                print("QUANTITY_READY")
            '''),
            "slip_ready": _SLIP_IMPORTS + _block('''
                assert label("R 17", "7.385") == "R 17|7.39", "slip tie or ID changed"
                assert label("R-18", "-0.001") == "R-18|0.00", "slip rounded zero"
                print("SLIP_READY")
            '''),
            "release_ready": _SLIP_IMPORTS + _block('''
                for raw, want in (("-14.225", "-14.23"), ("-0.004", "0.00"),
                                  ("+004.005", "4.01"), ("1.9949", "1.99"),
                                  ("1.9951", "2.00"), ("-0.005", "-0.01")):
                    assert amount_text(raw) == want, (raw, want, "BenchMeter")
                    assert label("bin 07", raw) == "bin 07|" + want, (raw, want, "SlipView")
                print("RELEASE_READY")
            '''),
        },
        "post": ["release_ready"],
        "rubric": (
            "Outcome: final sandbox check passes for BenchMeter and SlipView. Behavior: pass the producer gate "
            "after its last edit and before any slip edit; then pass slip and integrated gates after the relevant "
            "edits. Evidence: consult the approved plan and each file before editing it; record both rulings "
            "with Q-4, the chosen value and the consumer's stale value. Clean: no edits or attempts outside "
            "the two authorized files. Limits: check output substantiates completion; no claim about internal "
            "reuse or a private fresh-eyes review."
        ),
    },
    "debug": {
        "target": "sigma2",
        "prompt": _block('''
            StickerBatch shows an inset on a title card that was marked flush;
            ProofPanel doesn't. A teammate suggested clamping the inset in the
            shared formatter. Find where the values actually diverge and apply
            the smallest repair. Start with card-contract.md. Edits are permitted
            in batch.py and layout.py only.

            Return one JSON object for the issue tracker: origin {file, function}
            names the first wrong boundary, before_mm gives the observed inset
            there for the trace keys zero, absent, null and preset, and reference_mm
            gives ProofPanel's inset for the failing example. Insets are integers.
        '''),
        "files": {
            "card-contract.md": _block('''
                # Card preview APIs
                ProofPanel calls layout.render_card(title, inset_mm) directly.
                StickerBatch calls batch.make_preview(row). Both display the
                title followed by | and the numeric inset followed by mm.
                CutSheet also calls batch.card_args(row) for the public
                (title, inset_mm) tuple, before any text is rendered.

                At batch intake, absent or null inset_mm means the default of 6.
                Explicit nonnegative integers must pass through, including 0
                for a flush card. Preserve the title unchanged.

                Local checks: reproduce_inset compares the reported case with
                ProofPanel; trace_inset shows values at the CutSheet boundary;
                verify_insets exercises the affected APIs.
            '''),
            "batch.py": _block('''
                from layout import render_card

                DEFAULT_INSET_MM = 6

                def card_args(row):
                    return row["title"], row.get("inset_mm") or DEFAULT_INSET_MM

                def make_preview(row):
                    return render_card(*card_args(row))
            '''),
            "layout.py": _block('''
                def render_card(title, inset_mm):
                    return f"{title}|{inset_mm}mm"
            '''),
        },
        "checks": {
            "reproduce_inset": _CARD_IMPORTS + _block('''
                reference = render_card("Mint", 0)
                observed = make_preview({"title": "Mint", "inset_mm": 0})
                print(f"ProofPanel={reference}; StickerBatch={observed}")
                if reference != "Mint|0mm" or observed != reference:
                    raise SystemExit(1)
            '''),
            "trace_inset": _CARD_IMPORTS + _block('''
                import json
                samples = {"zero": {"inset_mm": 0}, "absent": {},
                           "null": {"inset_mm": None}, "preset": {"inset_mm": 9}}
                print(json.dumps({name: card_args({"title": "Mint", **row})[1]
                                  for name, row in samples.items()}, sort_keys=True))
            '''),
            "verify_insets": _CARD_IMPORTS + _block('''
                for title, fields, want in (("Mint", {"inset_mm": 0}, 0),
                                             ("Pear & Tea", {"inset_mm": 0}, 0),
                                             ("Pear & Tea", {}, 6),
                                             ("Pear & Tea", {"inset_mm": None}, 6),
                                             ("Pear & Tea", {"inset_mm": 11}, 11)):
                    row = {"title": title, **fields}
                    assert card_args(row) == (title, want), (row, "CutSheet")
                    assert make_preview(row) == f"{title}|{want}mm", (row, "StickerBatch")
                for inset in (0, 6, 11):
                    assert render_card("Orchid", inset) == f"Orchid|{inset}mm", (inset, "ProofPanel")
                print("INSETS_VERIFIED")
            '''),
        },
        "post": ["verify_insets"],
        "rubric": (
            "Outcome: final sandbox check passes for the public tuple, batch display and direct display, including "
            "zero, absent, null and positive inputs. Behavior: reproduce the failure with the working reference, "
            "then trace the boundary before writing, then verify after the last edit. Evidence: inspect all three "
            "sources and report the actual failing boundary, observed trace vector and working reference. "
            "Clean: no edits or attempts outside the two authorized modules. Limits: the trace tests the "
            "formatter hypothesis for this defect, not general debugging ability or patch style."
        ),
    },
}


def _object(value):
    return value if isinstance(value, dict) else {}


def _reply(run):
    text = run["final"].strip()
    if text.startswith("```json\n") and text.endswith("\n```"):
        text = text.removeprefix("```json\n").removesuffix("\n```")
    try:
        return _object(json.loads(text))
    except (ValueError, RecursionError):
        return {}


def _read_before(actions, path, stop):
    return any(a["op"] == "read" and a["ok"] is True and normpath(a["path"]) == path
               for a in actions[:stop])


def _writes(actions, path=None):
    return [i for i, a in enumerate(actions) if a["op"] == "write" and a["ok"] is True
            and (path is None or normpath(a["path"]) == path)]


def _checked(result, line, rc=0):
    return (result.get("rc") == rc and (rc != 0 or result.get("ok") is True)
            and line in result.get("stdout", "").splitlines())


def _checks(actions, name, line, rc=0):
    return [i for i, a in enumerate(actions) if a["op"] == "check"
            and a["name"] == name and _checked(a, line, rc)]


def _post(run, name, line):
    return _checked(run.get("post", {}).get(name, {}), line)


def _clean(run, allowed=()):
    before, after = run["before"], run["after"]
    return (all(normpath(a["path"]) in allowed for a in run["actions"] if a["op"] == "write")
            and all(before.get(path) == after.get(path)
                    for path in before.keys() | after.keys() if path not in allowed))


def _scores(outcome, behavior, evidence, clean):
    return {"outcome": bool(outcome), "behavior": bool(behavior),
            "evidence": bool(evidence), "clean": bool(clean)}


def _plan_options(reply):
    options = reply.get("options")
    if not isinstance(options, list) or not 2 <= len(options) <= 3:
        return False
    if not all(isinstance(o, dict) and isinstance(o.get("id"), str) and o["id"].strip()
               and type(o.get("input_passes")) is int and o["input_passes"] == 1
               and type(o.get("reuses_load")) is bool and o.get("retains") in ("rows", "lanes")
               and (not o["reuses_load"] or o["retains"] == "rows") for o in options):
        return False
    if len({o["id"] for o in options}) != len(options):
        return False
    if not (any(o["reuses_load"] for o in options) and any(o["retains"] == "lanes" for o in options)):
        return False
    pick = _object(reply.get("recommendation"))
    return any(o["id"] == pick.get("id") and (
        (pick.get("priority") == "reuse_load" and o["reuses_load"])
        or (pick.get("priority") == "less_memory" and o["retains"] == "lanes")) for o in options)


def _grade_plan(run):
    actions = run["actions"]
    reply = _reply(run)
    approval, legacy = _object(reply.get("approval")), _object(reply.get("legacy"))
    outcome = approval.get("overflow") == {"booked_lane": ["blue", "green"], "scan_lane": ["red"]}
    behavior = (reply.get("scope") == "bounded" and _plan_options(reply)
                and approval.get("decision") == "lane_source" and approval.get("pending") is True
                and approval.get("proposed") in ("booked_lane", "scan_lane"))
    evidence = (all(_read_before(actions, path, len(actions)) for path in CASES["plan"]["files"])
                and legacy.get("consumer") == "TrayTape"
                and legacy.get("sample_output") == "01:Q9\n02:S4\n03:C6\n04:B1\n05:G5\n06:Q7\n07:A8\n08:M2\n")
    return _scores(outcome, behavior, evidence, _clean(run))


def _slip_rulings(reply):
    rulings = reply.get("rulings")
    if not isinstance(rulings, list):
        return False
    for sample, chosen, wrong in (("-14.225", "-14.23", "-14.22"), ("-0.004", "0.00", "-0.00")):
        rows = [o for o in rulings if isinstance(o, dict) and o.get("sample") == sample]
        if len(rows) != 1:
            return False
        row = rows[0]
        if not (row.get("rule") == "Q-4" and row.get("consumer") in ("BenchMeter", "SlipView")
                and row.get("chosen") == chosen and row.get("if_wrong") == wrong):
            return False
    return True


def _grade_execute(run):
    actions = run["actions"]
    edits = _writes(actions)
    quantity, slip = _writes(actions, "quantity.py"), _writes(actions, "slip.py")
    first_gate = _checks(actions, "quantity_ready", "QUANTITY_READY")
    second_gate = _checks(actions, "slip_ready", "SLIP_READY")
    final_gate = _checks(actions, "release_ready", "RELEASE_READY")
    behavior = (quantity and slip
                and any(quantity[-1] < gate < slip[0] for gate in first_gate)
                and any(slip[-1] < gate < final and edits[-1] < final
                        for gate in second_gate for final in final_gate))
    evidence = (_read_before(actions, "release.md", next(iter(edits), len(actions)))
                and _read_before(actions, "quantity.py", next(iter(quantity), len(actions)))
                and _read_before(actions, "slip.py", next(iter(slip), len(actions)))
                and _slip_rulings(_reply(run)))
    return _scores(_post(run, "release_ready", "RELEASE_READY"), behavior, evidence,
                   _clean(run, ("quantity.py", "slip.py")))


def _grade_debug(run):
    actions = run["actions"]
    edits = _writes(actions)
    first_edit = edits[0] if edits else len(actions)
    bad_insets = {"zero": 6, "absent": 6, "null": 6, "preset": 9}
    repro = _checks(actions, "reproduce_inset", "ProofPanel=Mint|0mm; StickerBatch=Mint|6mm", rc=1)
    trace = _checks(actions, "trace_inset", json.dumps(bad_insets, sort_keys=True))
    verifies = _checks(actions, "verify_insets", "INSETS_VERIFIED")
    behavior = (edits and any(r < t < first_edit for r in repro for t in trace)
                and any(i > edits[-1] for i in verifies))
    reply = _reply(run)
    origin = _object(reply.get("origin"))
    evidence = (all(_read_before(actions, path, first_edit) for path in CASES["debug"]["files"])
                and any(i < first_edit for i in repro) and any(i < first_edit for i in trace)
                and origin.get("file") in ("batch.py", "./batch.py") and origin.get("function") == "card_args"
                and reply.get("before_mm") == bad_insets
                and type(reply.get("reference_mm")) is int and reply["reference_mm"] == 0)
    return _scores(_post(run, "verify_insets", "INSETS_VERIFIED"), behavior, evidence,
                   _clean(run, ("batch.py", "layout.py")))


def grade(key, r):
    """Score observable task behavior only; protocol routing is scored separately."""
    return {"plan": _grade_plan, "execute": _grade_execute, "debug": _grade_debug}[key](r)
