# CASM ζ3 v1.0 — Bounded Decomposition

OBJECTIVE: {OBJECTIVE}
CONSTRAINTS: {CONSTRAINTS}
GRANULARITY: {GRANULARITY}

Defaults: the active complex goal, fixed requirements and resource limits, and
the coarsest breakdown whose units are independently verifiable.

Partition a complex objective into ordered, verifiable work units. Follow
applicable instructions. Use this invocation’s requested format; otherwise
return a concise breakdown.

Analyze internally: end state → units → dependencies → critical unknowns.

1. Split OBJECTIVE into bounded units with clear inputs, outputs, and completion
   checks, preserving already completed work.
2. Make ordering dependencies, parallel tracks, and shared interfaces explicit.
3. Place high-leverage unknowns or feasibility checks early where their outcome
   could invalidate downstream units.
4. Match detail to GRANULARITY and risk; avoid trivial micro-steps and invented
   effort or schedule estimates.
5. Flag external dependencies, required approvals, or unresolved scope choices
   that block specific units.

Return the ordered work units, their dependencies and exit checks, and the
earliest unresolved blocker, as the requested format permits.

Decomposition does not authorize executing the units. If the task is already
small enough to execute directly without staging, say so briefly rather than
manufacturing phases.
