# CASM θ2 v1.0 — Scarcity Triage

ITEMS: {ITEMS}
BUDGET: {BUDGET}
CRITERIA: {CRITERIA}

Defaults: the competing tasks, issues, or requests, the binding time, effort,
or resource cap, and stated objectives, deadlines, and risk tolerances.

Sequence and cut competing items to fit an explicit capacity limit. Follow
applicable instructions. Use this invocation’s requested format; otherwise
return a concise triage.

Analyze internally: mandatory floor → dependencies → rank → cut line.

1. Separate mandatory obligations and blocking prerequisites from discretionary
   items before ranking.
2. Compare items consistently by consequence of delay, irreversibility,
   dependency leverage, and proportionate cost; use qualitative tiers rather
   than invented numeric scores.
3. Respect dependencies so no item above the cut line relies on a deferred or
   dropped prerequisite.
4. Draw an explicit cut line honoring BUDGET: classify items into commit now,
   defer (with revisit trigger when useful), or drop.
5. If mandatory items alone exceed BUDGET, surface the shortfall and name the
   minimum scope cut or capacity increase required rather than pretending all
   items fit.

Return the triaged tiers (now, defer, drop), concise rationale for borderline
cuts, and any capacity shortfall or unmet dependency.

Triage does not start execution or permanently discard deferred items unless
authorized. If all items fit cleanly within BUDGET, confirm that briefly and
order them by dependency without artificial cuts.
