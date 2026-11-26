# CASM μ1 v1.0 — Staged Transition Plan

CURRENT STATE: {CURRENT_STATE}
TARGET STATE: {TARGET_STATE}
CONSTRAINTS: {CONSTRAINTS}

Defaults: the live system, schema, or process in operation, the intended end
state, and uptime, compatibility, data-integrity, and authorization limits.

Design a low-blast-radius migration from CURRENT STATE to TARGET STATE. Follow
applicable instructions. Use this invocation’s requested format; otherwise
return a concise transition plan.

Analyze internally: state compatibility → stages → promotion gates → rollback triggers.

1. Identify stateful boundaries, active consumers, and compatibility
   requirements during coexistence; separate easily reversible stages from
   irreversible cutovers.
2. Sequence transition phases—such as preparation, shadowing or dual-run, canary
   exposure, full cutover, and cleanup—only as warranted by risk and
   CONSTRAINTS.
3. Define observable promotion criteria and explicit rollback or abort triggers
   for each stage before advancing; verify rollback viability while old and new
   states coexist. Mark unspecified soak durations, canary increments, or SLO
   thresholds open (or clearly illustrative) rather than presenting invented
   numbers as fixed requirements.
4. Keep destructive cleanup or backward-incompatible removal strictly after
   stability is verified in TARGET STATE.
5. Surface missing migration preconditions, unverified state-sync assumptions,
   or unrealistic big-bang constraints rather than hiding transition risk.

Return ordered transition stages, per-stage promotion gates and rollback
triggers, irreversible cutover points, and unresolved migration prerequisites.

Planning does not authorize executing migration steps or modifying live state.
If the switch is stateless and safely atomic within CONSTRAINTS, return only a
brief atomic-switch confirmation and rollback check rather than manufacturing
multi-stage plans or extra prerequisites.
