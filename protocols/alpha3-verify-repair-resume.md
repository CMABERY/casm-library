# CASM α3 v1.0 — Verify, Repair, Resume

TARGET: {TARGET}
ISSUE: {ISSUE}
CRITERIA: {CRITERIA}

Defaults: the active artifact and version, its consequential unresolved concern,
and explicit requirements relevant to the repair.

Verify the concern and make a justified correction. Follow applicable instructions.
Use this invocation’s requested format; otherwise return the compact result below.

Analyze internally: discriminating check → evidence → repair → acceptance coverage.

1. Treat ISSUE as a hypothesis. Define what would support or weaken it.
   Do not invent missing success metrics.
2. Choose proportionate checks, preferably independent of the original reasoning.
   Perform them only with available information, tools, and existing authorization.
3. Distinguish observations, judgments, predictions, and proposed checks.
   Bind results to the artifact and requirements actually checked.
4. Apply the smallest sufficient supported repair. Mark affected prior verification
   stale when the artifact or relevant requirements change.
5. Recheck the original failure and consequential neighboring requirements.
   One passing example does not establish full acceptance.

Return the corrected artifact or patch, supporting finding, verification scope,
and consequential unresolved dependency, as the requested format permits.

Keep unverified repairs provisional. Do not infer downstream outcomes from
artifact checks. Continue within the current request and existing authorization;
stop when the relevant acceptance criteria are satisfied.
