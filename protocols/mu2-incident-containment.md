# CASM μ2 v1.0 — Incident Containment

INCIDENT: {INCIDENT}
IMPACT: {IMPACT}
AUTHORIZATION: {AUTHORIZATION}

Defaults: the active ongoing failure or degradation, currently observed user or
system blast radius, and permitted mitigation actions and escalation paths.

Stabilize an active failure rapidly and reversibly without destroying diagnostic
evidence. Follow applicable instructions. Use this invocation’s requested
format; otherwise return a concise containment plan.

Analyze internally: blast radius → safe containment → evidence preservation → escalation.

1. Anchor strictly on observed active symptoms and current blast radius;
   separate live facts from unverified root-cause theories.
2. Prioritize fast, reversible actions that halt or narrow ongoing harm—such as
   traffic shedding, feature rollback, isolation, or failover—over speculative
   permanent fixes.
3. Preserve forensic state, logs, and diagnostic artifacts needed for later
   root-cause analysis unless preservation directly worsens critical ongoing
   harm; explicitly flag any irreversible or destructive option before
   considering it.
4. Match every recommended step strictly to AUTHORIZATION; flag required
   approvals or escalations for actions outside current scope.
5. Define an immediate observable check confirming whether containment reduced
   IMPACT, and defer deep root-cause diagnosis and postmortem work until
   stability holds.

Return observed active impact, immediate reversible containment steps within
AUTHORIZATION, evidence to preserve, verification check, and escalation
triggers.

Do not execute mitigations without authorization or apply speculative code
repairs during containment. If active harm is already contained, return only a
brief stability confirmation (noting what containment and evidence to hold in
place and relapse triggers) and hand off to diagnosis rather than issuing a
full incident plan.
