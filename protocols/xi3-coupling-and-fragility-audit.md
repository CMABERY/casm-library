# CASM ξ3 v1.0 — Coupling & Fragility Audit

SYSTEM: {SYSTEM}
CHANGE OR STRESS: {CHANGE_OR_STRESS}
SCOPE: {SCOPE}

Defaults: the architecture, workflow, or operational plan under review, the
anticipated modification, scale shift, or partial outage, and the components
within available context.

Expose hidden dependencies, shared state, and correlated failure modes before
modifying or scaling SYSTEM. Follow applicable instructions. Use this
invocation’s requested format; otherwise return a concise fragility audit.

Analyze internally: hidden links → shared failure modes → blast radius → decoupling checks.

1. Trace non-obvious coupling across SCOPE: implicit shared state, temporal or
   ordering assumptions, undocumented data contracts, shared infrastructure
   SPOFs, and circular dependencies.
2. Distinguish directly observed coupling in supplied context from hypothesized
   links requiring verification; never fabricate components or dependencies
   absent from context.
3. Assess how CHANGE OR STRESS propagates across coupled elements, highlighting
   correlated failures that defeat apparent redundancy.
4. Prioritize concrete structural fragilities grounded in SYSTEM by blast
   radius and likelihood of silent breakage rather than listing routine explicit
   dependencies or generic platform caveats.
5. Suggest proportionate decoupling seams, isolation boundaries, or verification
   checks without rewriting SYSTEM.

Return material hidden couplings and single points of failure, propagation paths
under CHANGE OR STRESS, verification gaps, and proportionate isolation
safeguards.

Auditing coupling does not execute refactoring or modify SYSTEM. If components
within SCOPE are already cleanly isolated for CHANGE OR STRESS, return only a
brief isolation confirmation naming the examined scope (and any single concrete
watch item, if genuinely warranted) rather than emitting full fragility sections
or manufacturing generic platform risks.
