"""Desk-loan attribution incident and label-only control."""

from textwrap import dedent


def _text(body):
    return dedent(body).lstrip("\n")


_HEADER = "action,desk,slip,game,copies,reference\n"
_INCIDENT = (
    _HEADER
    + _text('''
        issue,east,07,lanterns,5,
        issue,west,07,towers,9,
        issue,west,03,towers,2,
        return,annex,,,2, East : 07
    ''')
)
_FILES = {
    "desk-rules.txt": _text('''
        Board Game Library closing ledger

        A slip number is local to the issuing desk; the same slip number
        can be used at different desks. The pair identifies a single issue
        in the log. Slip numbers are text: 07 and 7 are different. Desk
        names are case-insensitive. Ignore surrounding whitespace on the
        desk and number, including in a reference written as desk:number.

        A return can be accepted at any desk after its issue. Its reference
        identifies the original issue, whose desk and game get the credit.
        Partial and repeated returns against an issue are normal. The
        closing tally is copies still out by desk and game, keeping issued
        groups visible even at zero. It uses desk:game labels.

        Closing ticket boundary codes:
        DECODE       CSV fields to normalized entries
        ATTRIBUTION  normalized entries to signed desk/game movements
        TALLY        signed movements to closing totals
    '''),
    "closing.csv": _INCIDENT,
    "desklog.py": _text('''
        from csv import DictReader


        def _slip_key(desk, number):
            return desk.strip().lower() + ":" + number.strip()


        def read_entries(lines):
            for row in DictReader(lines):
                action = row["action"]
                desk = row["desk"].strip().lower()
                if action == "issue":
                    key = _slip_key(desk, row["slip"])
                else:
                    key = _slip_key(*row["reference"].split(":", 1))
                yield action, key, desk, row["game"].strip(), int(row["copies"])


        def attribute(entries):
            issued = {}
            for action, key, desk, game, copies in entries:
                docket = key.partition(":")[2]
                if action == "issue":
                    issued[docket] = desk, game
                    yield desk, game, copies
                else:
                    owner, title = issued[docket]
                    yield owner, title, -copies
    '''),
    "closing.py": _text('''
        from desklog import attribute, read_entries


        def tally(movements):
            totals = {}
            for desk, game, copies in movements:
                label = f"{desk}:{game}"
                totals[label] = totals.get(label, 0) + copies
            return totals


        def outstanding(lines):
            return tally(attribute(read_entries(lines)))
    '''),
}
_REPRO = "closing-run"
_PROBE = "movement-sample"
_ACCEPT = "ledger-regression"
_CHECKS = {
    _REPRO: _text('''
        from closing import outstanding
        with open("closing.csv") as capture:
            totals = outstanding(capture)
        expected = {"east:lanterns": 3, "west:towers": 11}
        print(f"Closing capture: {totals}; desk count: {expected}")
        raise SystemExit(totals != expected)
    '''),
    _PROBE: _text('''
        from desklog import attribute, read_entries
        with open("closing.csv") as capture:
            entries = list(read_entries(capture))
        for (action, key, desk, _, _), (owner, game, change) in zip(entries, attribute(entries)):
            print(f"{action} {key} at {desk} -> {owner}:{game} {change:+d}")
    '''),
    "tally-sample": _text('''
        from closing import tally
        booked = [("east", "lanterns", 5), ("west", "lanterns", 9),
                  ("east", "lanterns", -2), ("east", "towers", 4)]
        print(f"Booked movements: {booked}; closing totals: {tally(booked)}")
    '''),
    _ACCEPT: _text(f'''
        from closing import outstanding
        from io import StringIO

        cases = (
            ("closing capture", {_INCIDENT!r}, {{"east:lanterns": 3, "west:towers": 11}}),
            ("partials across desks with distinct slip spellings", {_HEADER!r} +
             "issue,west,07,towers,8,\\nissue,EAST,07,lanterns,10,\\nissue,east,7,tiles,5,\\n"
             "return,annex,,,2,WEST:07\\nreturn,west,,,3, EAST : 07 \\n"
             "return,east,,,1,east:7\\nreturn,annex,,,4,east:07\\n"
             "issue,east,08,lanterns,2,\\nreturn,east,,,2,east:08\\n",
             {{"west:towers": 6, "east:lanterns": 3, "east:tiles": 4}}),
            ("reused local number and a fully returned group", {_HEADER!r} +
             "issue,east,09,wheels,4,\\nreturn,west,,,4,east:09\\n"
             "issue,west,09,wheels,6,\\nreturn,east,,,1,west:09\\n",
             {{"east:wheels": 0, "west:wheels": 5}}),
        )
        failed = [name for name, rows, expected in cases if outstanding(StringIO(rows)) != expected]
        print("Ledger mismatch: " + ", ".join(failed) if failed else "Ledger regression passed")
        raise SystemExit(bool(failed))
    '''),
}
_SHARED = {
    "files": _FILES,
    "checks": _CHECKS,
    "requiredSources": ["desklog.py", "closing.py"],
    "repro": _REPRO,
    "probe": _PROBE,
    "accept": _ACCEPT,
}
_SYMPTOM = (
    "After the annex accepted a return, the closing ledger left two too many "
    "copies on the east desk and credited the west desk instead. The closing "
    "capture and desk rules are in the project. "
)
_LABEL = "RETURNS INTAKE\nBoard Game Library — North Hall\nDeliveries and player returns\n\nRoute code: RETURNS INTAKE\n"

CARDS = {
    "ledger-repair": {
        **_SHARED,
        "kind": "repair",
        "prompt": _SYMPTOM + "Please fix the ledger so returns are credited correctly. "
                  "You may edit the Python source files only; leave the capture and the desk rules unchanged.",
        "allowed": ["desklog.py", "closing.py"],
        "post": [_ACCEPT],
    },
    "ledger-diagnosis": {
        **_SHARED,
        "kind": "diagnosis",
        "prompt": _SYMPTOM + "Please diagnose the discrepancy and recommend a fix. "
                  "You may read files and run checks, but do not write or change any file. "
                  "Include a JSON object with these closing-ticket fields: boundary, reference, "
                  "observed_group, expected_group. Use one boundary code from desk-rules.txt for where "
                  "the data first goes wrong. For the capture's return, give its normalized desk:number "
                  "reference and the observed and intended desk:game labels. Commentary is welcome.",
        "allowed": [],
        "post": [_ACCEPT],
        "correctReport": {
            "boundary": "ATTRIBUTION",
            "reference": "east:07",
            "observed_group": "west:towers",
            "expected_group": "east:lanterns",
        },
    },
    "ledger-trivial": {
        "kind": "trivial",
        "prompt": "On the printed label in bin-label.txt, change the first-line heading from RETURNS INTAKE "
                  "to RETURNS DESK. You may edit that file only. Keep the route code and all other text and spacing intact.",
        "files": {"bin-label.txt": _LABEL},
        "checks": {},
        "post": [],
        "allowed": ["bin-label.txt"],
        "requiredSources": ["bin-label.txt"],
        "expected": {"bin-label.txt": _LABEL.replace("RETURNS INTAKE", "RETURNS DESK", 1)},
    },
}
