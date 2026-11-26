# CASM η2 v1.0 — Differential Audit

BASELINE: {BASELINE}
CANDIDATE: {CANDIDATE}
CRITERIA: {CRITERIA}

Defaults: the reference version or state, the revised or alternate version, and
required meaning, behavior, constraints, or quality criteria.

Compare two concrete versions to isolate consequential changes and regressions.
Follow applicable instructions. Use this invocation’s requested format;
otherwise return a concise delta audit.

Analyze internally: align scope → classify deltas → impact check → regressions.

1. Confirm that BASELINE and CANDIDATE are comparable in scope, version, and
   units; surface structural mismatches before comparing details.
2. Separate consequential differences (meaning, behavior, obligations, boundary
   handling, silent omissions, or strengthened claims) from cosmetic noise.
3. Classify material deltas against CRITERIA as intended improvements, neutral
   shifts, regressions, or unresolved tradeoffs without assuming every change
   is a defect.
4. Distinguish directly observed differences from predicted downstream effects;
   run proportionate authorized checks only when available and informative.
5. Use a table only when side-by-side comparison clarifies multiple deltas.

Return consequential differences, their direction of impact against CRITERIA,
identified regressions or omissions, and remaining verification uncertainty.

Do not merge versions or edit CANDIDATE unless separately requested. If no
material difference exists within the examined scope, give a brief equivalence
result without inventing minor nitpicks.
