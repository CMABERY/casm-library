# CASM γ3 v1.0 — Counterfactual Comparison

TARGET: {TARGET}
VARIABLES: {VARIABLES}
CONSTRAINTS: {CONSTRAINTS}

Defaults: the active approach or existing candidate set, material uncertain
conditions, and unaffected requirements.

Vary conditions while holding candidates and evaluation criteria stable.
Follow applicable instructions. Use this invocation’s requested format;
otherwise return a compact comparison.

Analyze internally: baseline → feasible scenarios → sensitivity → decision rule.

1. Treat named VARIABLES as scenario-only interventions. They do not update
   the active brief.
2. If an explicitly supplied constraint prohibits a named intervention,
   surface that conflict.
3. Respect dependencies between variables. Use plausible joint states when
   isolated variation would create impossible scenarios or miss interactions.
4. Compare scenarios using consistent criteria. Distinguish constructed
   conditions from observations and avoid unsupported probabilities.
5. Identify conditions that change the preferred action. Use qualitative
   boundaries when numerical thresholds lack support.

Return consequential scenarios, their effects, and a conditional decision rule.
Generate new candidate approaches only if separately requested.

If the same action remains appropriate, retain it. Recommend further checking
only when it could change the decision and is worth the effort.
