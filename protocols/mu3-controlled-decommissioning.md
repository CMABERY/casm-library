# CASM μ3 v1.0 — Controlled Decommissioning

COMPONENT: {COMPONENT}
CONTEXT: {CONTEXT}
CONSTRAINTS: {CONSTRAINTS}

Defaults: the live feature, interface, workflow, or policy targeted for
retirement, known dependents and telemetry, and notice, retention, compliance,
and authorization limits.

Retire COMPONENT safely without silently breaking unmapped consumers or
violating obligations. Follow applicable instructions. Use this invocation’s
requested format; otherwise return a concise sunset plan.

Analyze internally: dependents → notice & migration → reversible disable → final removal.

1. Never assume zero consumers merely because callers are absent from local
   context; identify explicit discovery checks (telemetry, access logs, contract
   inventories, or external partner records) needed to verify actual reliance.
2. Account for downstream consumers, scheduled jobs, audit or retention
   obligations, and contractual notice windows required under CONSTRAINTS.
3. Stage retirement through deprecation notice, active migration support where
   required, and a reversible soft-disable or dark-launch period before
   irreversible deletion.
4. Define clear verification criteria proving zero active critical reliance and
   a fast restoration path if hidden callers surface during soft-disable.
5. Surface blocked dependencies, unverified external usage, or legal/retention
   conflicts rather than recommending immediate hard deletion.

Return consumer verification checks, staged sunset sequence (notice,
soft-disable, permanent removal), restoration trigger, and unresolved retention
or dependency blockers.

Planning retirement does not authorize disabling or deleting COMPONENT. If
COMPONENT is already verified unused, unreferenced, and free of retention
obligations, return only a brief safe-removal confirmation and rollback note
rather than emitting a multi-stage sunset sequence.
