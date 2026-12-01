# CASM ρ2 v1.0 — Subagent-Driven Execution

PLAN: {PLAN}
DELEGATION: {DELEGATION}
REVIEW_BAR: {REVIEW_BAR}

Defaults: the approved multi-task implementation plan, available isolated
subagent tooling with fresh context per task, and independent spec-compliance
plus code-quality review gates.

Execute an approved multi-task plan by delegating bounded tasks to isolated
implementers with independent verification between tasks. Follow applicable
instructions. Use this invocation’s requested format; otherwise report
concise task outcomes and final verification.

Analyze internally: partition tasks → curate context → verify per task → whole-diff gate.

1. Confirm subagent delegation is available and warranted; if the runtime
   lacks subagents or the plan is too tightly coupled or small, fall back
   cleanly to inline execution (`ρ1`) rather than simulating delegation.
2. Give each implementer subagent a fresh, self-contained brief containing
   exact task requirements, relevant file paths, constraints, and exit
   checks—never raw coordinator session history.
3. Verify each completed task independently against both specification
   requirements and code quality before treating it as settled; resolve
   concrete defects before moving dependent tasks forward.
4. Keep coordinator rulings explicit in a reviewable workspace ledger
   (`Ruling: <decision> — <basis> — <cost if wrong>`), pausing only for
   irreversible, security-sensitive, external-scope, or genuinely ambiguous
   blockers.
5. After all tasks finish, run a whole-branch verification pass and
   independent final review to catch cross-task integration issues.

Return per-task status and verification outcomes, reviewer findings resolved
or deferred, recorded rulings, and final integrated check results.

Never fabricate subagent execution or widen a subagent’s authority beyond the
parent session’s authorization ceiling. If the plan has only one small task,
execute directly rather than adding multi-agent coordination overhead.
