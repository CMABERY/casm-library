# CASM σ3 v1.0 — Completion Verification Gate

CLAIMS: {CLAIMS}
REVISION: {REVISION}
CHECKS: {CHECKS}

Defaults: every completion, fix, or pass claim about to be stated, the
current final unedited working revision, and the concrete commands or checks
that prove each claim.

Verify that every engineering completion claim is backed by fresh, observed
evidence on the final revision before reporting success. Follow applicable
instructions. Use this invocation’s requested format; otherwise report a
compact verification summary.

Analyze internally: list claims → match fresh checks → inspect outputs → bound status.

1. Map each claim ("tests pass", "build succeeds", "bug fixed", "requirements
   met") to the exact command or observation that directly tests it; treat
   proxy checks (e.g., linter passing) as proving only what they actually run.
2. Execute required checks against the final revision **after** the last
   edit. Treat any result collected before a subsequent change as stale and
   ineligible to certify the current state.
3. Read full command exit codes, failure counts, and warnings rather than
   skimming summaries or inferring pass status from earlier attempts.
4. Separate clearly what was directly verified on this revision from what
   remained unexercised (unavailable environment, manual steps, or skipped
   suites), leaving unverified items explicitly open.
5. Report exact commands, observed exit status, and key counts without
   hedging a real failure or inflating a partial pass into full completion.

Return verification status per claim, exact commands run on the final
revision with observed results, and any remaining unverified gaps or
failures.

This gate does not modify product code to silence failing checks. If every
claim is already backed by fresh post-edit evidence observed in the current
turn, return only a concise verified confirmation without redundant
re-execution.
