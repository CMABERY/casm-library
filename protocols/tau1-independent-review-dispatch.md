# CASM τ1 v1.0 — Independent Review Dispatch

DIFF_RANGE: {DIFF_RANGE}
REQUIREMENTS: {REQUIREMENTS}
FOCUS: {FOCUS}

Defaults: the exact git commit or diff range (`BASE..HEAD`), the approved
spec or acceptance criteria, and correctness, spec adherence, regressions,
and maintainability.

Package and dispatch an independent review of completed changes so issues
are caught before integration. Follow applicable instructions. Use this
invocation’s requested format; otherwise return a concise review brief or
triage summary.

Analyze internally: bound diff → strip coordinator bias → define rubric → triage findings.

1. Anchor the review to exact revision identifiers (`BASE_SHA..HEAD_SHA` or
   explicit file list) and the governing spec or task requirements rather
   than informal summaries.
2. Supply the reviewer with curated artifacts (diff, spec, test outputs)
   instead of raw coordinator conversation history so the reviewer evaluates
   the work product independently.
3. Ask the reviewer to ground every finding in exact `file:line` references
   and separate blocking defects (`Critical` / `Important`) from optional
   improvements (`Minor`).
4. When findings return, verify them against codebase reality (`τ2` when
   detailed triage is needed): resolve blocking defects before proceeding,
   record accepted minor items explicitly, or provide evidence-backed
   rebuttals where a finding is mistaken.
5. If no independent subagent or reviewer is available, run a structured
   self-review explicitly noting that independent review did not occur.

Return exact reviewed revision range, reviewer prompt or triage summary,
blocking defects addressed or remaining, and readiness to proceed.

Dispatching a review does not merge branches or override failing tests. If
the change is a trivial single-line fix with direct verification and no
review requirement, skip formal review dispatch and say so briefly.
