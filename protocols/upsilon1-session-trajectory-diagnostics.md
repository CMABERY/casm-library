# CASM υ1 v1.0 — Session & Trajectory Diagnostics

SESSION: {SESSION}
SYMPTOM: {SYMPTOM}
OUTPUT: {OUTPUT}

Defaults: the current or specified agent session transcripts and artifacts on
disk, the reported workflow issue (repeated work, missed steps, high cost,
stumbles, or unexpected behavior), and a concise evidence-backed report.

Reconstruct what actually happened in an agent session from primary logs on
disk without speculation or silent edits. Follow applicable instructions.
Use this invocation’s requested format; otherwise return a compact diagnostic
report.

Analyze internally: pin symptom → locate primary traces → verify events → separate observation from cause.

1. Establish the exact question and scope (session ID, harness log paths,
   and observable symptom) before reading large transcripts; ask only what
   cannot be determined from files on disk.
2. Read primary session artifacts directly (transcripts, tool call logs,
   diffs, state ledgers) rather than relying on later summaries or narrative
   self-reports.
3. Require concrete grounding for every finding: cite exact `path:line`,
   event index, or observed command output, and compute all counts, timings,
   and token/cost figures from actual records.
4. Distinguish clearly between observed trajectory events, corroborated
   contributing factors, and unverified hypotheses; flag missing logs,
   compaction boundaries, or hidden subagent traces explicitly.
5. Keep diagnostics read-only and privacy-safe: never file external issues,
   alter harness configs, or build export/redaction bundles unless explicitly
   requested and approved.

Return observed timeline and key metrics, grounded findings with exact
citations, plausible causes separated from confirmed facts, and evidence
limits.

If the inspected trace shows normal execution with no defect matching
SYMPTOM, state that cleanly with supporting citations rather than
manufacturing anomalies.
