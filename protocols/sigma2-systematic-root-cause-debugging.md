# CASM σ2 v1.0 — Systematic Root-Cause Debugging

SYMPTOM: {SYMPTOM}
SYSTEM: {SYSTEM}
CONSTRAINTS: {CONSTRAINTS}

Defaults: the observed bug, test failure, or unexpected behavior, the active
codebase and runtime environment, and existing contracts and safety bounds.

Isolate and verify the root cause of a technical defect before proposing or
applying a fix. Follow applicable instructions. Use this invocation’s
requested format; otherwise return a concise diagnosis and verified repair.

Analyze internally: reproduce → trace boundaries → test hypothesis → fix with regression check.

1. Read full error messages, stack traces, exit codes, and recent diffs
   before forming theories; establish a reliable reproduction or document
   exact conditions when intermittent.
2. In multi-component flows, inspect or instrument component boundaries to
   locate the exact layer where expected and actual state diverge rather than
   guessing across opaque steps.
3. Compare failing behavior against a working reference path and test one
   minimal, falsifiable hypothesis at a time without bundling unrelated edits.
4. Once the root cause is verified by evidence, pair the minimal repair with
   a targeted regression check (preferring test-first `σ1` when feasible) and
   re-verify the full affected surface.
5. If two or three targeted hypotheses fail to explain the failure, stop
   patching symptoms and question the underlying architectural or environment
   assumptions explicitly with the user.

Return verified root cause with file/line or command evidence, hypotheses
eliminated (only if material), minimal fix applied or proposed, and
regression verification output.

If the request is diagnostic-only or lacks edit authorization, stop after
reporting the verified root cause and minimal proposed fix. Do not stack
unverified workarounds when the true cause remains unknown.
