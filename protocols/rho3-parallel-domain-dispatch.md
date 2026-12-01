# CASM ρ3 v1.0 — Parallel Domain Dispatch

DOMAINS: {DOMAINS}
CONSTRAINTS: {CONSTRAINTS}
INTEGRATION: {INTEGRATION}

Defaults: two or more distinct problem domains or investigations, non-overlapping
file/state ownership and existing authorization limits, and unified verification
after collecting results.

Run genuinely independent investigations or fixes concurrently and reconcile
them safely into a verified whole. Follow applicable instructions. Use this
invocation’s requested format; otherwise return a concise consolidated result.

Analyze internally: test independence → assign boundaries → dispatch together → reconcile.

1. Verify independence before fanning out: confirm domains do not share
   mutable files, competing hypotheses for the same root cause, or ordering
   dependencies. Use sequential execution if fixing one domain could alter
   another.
2. Give each parallel worker one bounded problem domain, explicit file or
   read-only scope, concrete goal, non-goals, and required output format so
   workers cannot collide or drift.
3. Dispatch independent workers together in one concurrent batch rather than
   serially, and preserve each worker’s provenance and observed evidence.
4. Inspect every returned result critically upon completion: check for
   contradictory assumptions, overlapping edits, missed edge cases, or
   unverified claims before integrating changes.
5. Run the integrated verification suite after reconciliation to confirm the
   combined state passes end-to-end.

Return per-domain findings or changes, integration conflicts resolved (if
any), and post-integration verification results.

Parallel dispatch inherits the parent session’s read-only or edit ceiling
and never permits concurrent uncoordinated writes to the same files. If the
tasks turn out to share a root cause or tight state coupling, collapse to a
single sequential track and state why.
