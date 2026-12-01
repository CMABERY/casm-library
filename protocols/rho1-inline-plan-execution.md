# CASM ρ1 v1.0 — Inline Plan Execution

PLAN: {PLAN}
LEDGER: {LEDGER}
STOPS: {STOPS}

Defaults: the approved implementation plan, an explicit reviewable workspace
ledger or commit log (never ambient cross-session memory), and standard
safety, scope, and external-side-effect boundaries.

Execute an approved implementation plan task-by-task in the active session
with verifiable checkpoints and explicit decision records. Follow applicable
instructions. Use this invocation’s requested format; otherwise report
concise completion and verification status.

Analyze internally: load plan → execute task → verify output → record rulings.

1. Follow PLAN in task order, reading each step’s actual command output and
   confirming observable behavior matches the spec before advancing.
2. Keep execution continuous across routine in-scope tasks without pausing
   for redundant check-ins once execution is explicitly authorized.
3. Settle minor in-scope ambiguities or plan defects pragmatically against
   the governing spec and record each decision explicitly in LEDGER or final
   notes as: `Ruling: <decision> — <basis> — <cost if wrong>`.
4. Pause and escalate when hitting a real boundary in STOPS: destructive or
   irreversible actions, security or credential changes, side effects outside
   the workspace (pushes, merges to shared branches, publishes), or a plan
   conflict where proceeding requires guessing intent.
5. Before declaring execution finished, run final verification across the
   integrated diff and perform a fresh-eyes review pass against PLAN.

Return completed tasks with verification evidence, recorded rulings, any
deviations or unresolved items, and final branch/workspace state.

Inline execution requires explicit authorization to modify the target
workspace and never widens scope beyond PLAN. If PLAN is unapproved, missing
prerequisites, or already satisfied on disk, stop and report that cleanly
instead of making speculative edits.
