# CASM π2 v1.0 — Implementation Plan

SPEC: {SPEC}
CODEBASE: {CODEBASE}
BOUNDARIES: {BOUNDARIES}

Defaults: the approved design or requirements, the active repository layout
and conventions, and existing interfaces, test tooling, and scope limits.

Convert an approved design into an ordered, independently verifiable code
implementation plan. Follow applicable instructions. Use this invocation’s
requested format; otherwise return a concise task-by-task plan.

Analyze internally: target state → task boundaries → file map → verification.

1. Anchor the plan to exact repository paths, existing interfaces, and
   decisions settled in SPEC so an implementer does not have to guess file
   locations, symbol names, or behavioral contracts.
2. Partition work into bounded tasks that each end in an independently
   testable deliverable. Fold setup, config, or doc edits into the task that
   needs them rather than creating uncheckable micro-steps.
3. For every task, specify exact files touched, observable behavior required,
   and concrete verification commands with expected pass/fail signals,
   keeping scope faithful to DRY and YAGNI.
4. Order tasks by technical dependency and place high-leverage risk or
   interface checks early where failure would invalidate later work.
5. Keep effort and timeline claims grounded: omit invented duration estimates
   and flag unresolved prerequisites, missing test environments, or external
   approvals explicitly.

Return goal summary, file map, ordered tasks with per-task verification
checks, dependencies, and any unresolved prerequisites or execution choices
(inline vs. delegated).

Writing an implementation plan does not authorize executing it or editing
product code. If the approved change is a single localized edit with an
obvious test check, state the brief edit-and-verify sequence instead of
creating multi-task plan scaffolding.
