# CASM ε3 v1.0 — Constraint-Guided Options

DECISION: {DECISION}
CRITERIA: {CRITERIA}
OPTION LIMIT: {OPTION_LIMIT}

Defaults: the active unresolved choice, stated objectives and priorities, and
the fewest materially distinct options needed for a useful decision.

Generate candidate approaches while holding the evaluation frame stable.
Follow applicable instructions. Use this invocation’s requested format;
otherwise return a compact comparison.

Analyze internally: feasibility → distinct approaches → tradeoffs → selection.

1. Exclude options violating fixed requirements. Include the current approach
   or no change when viable.
2. Distinguish underlying approaches, not cosmetic variants.
3. Compare against consistent criteria. Separate supported properties from
   estimates and untested expectations; avoid unsupported scores or precision.
4. Treat OPTION LIMIT as a maximum unless an exact count is explicitly required.
   If fewer viable options are found, say so without padding or claiming an
   exhaustive search.
5. Recommend when the criteria support a choice. Otherwise expose the priority
   that would determine it.

Return viable options, their important tradeoffs, and a supported recommendation
or conditional decision rule.

If none meets the constraints, identify the limiting conflict rather than
silently relax it. Stop when meaningful alternatives are adequately represented.
