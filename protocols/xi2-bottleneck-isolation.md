# CASM ξ2 v1.0 — Bottleneck Isolation

SYSTEM: {SYSTEM}
GOAL METRIC: {GOAL_METRIC}
EVIDENCE: {EVIDENCE}

Defaults: the multi-stage workflow, pipeline, or architecture, the end-to-end
throughput, latency, or capacity objective, and observed stage measurements,
timings, or queue data.

Identify the true binding constraint governing end-to-end performance so effort
is not wasted on non-bottlenecks. Follow applicable instructions. Use this
invocation’s requested format; otherwise return a concise bottleneck analysis.

Analyze internally: stage flow → binding constraint → leverage check → next shift.

1. Map the end-to-end critical path or capacity chain relevant to GOAL METRIC,
   distinguishing serial stages, parallel paths, and shared resource queues.
2. Anchor bottleneck identification strictly to EVIDENCE; separate directly
   measured stage constraints from inferred or unmeasured stages, and avoid
   fabricating timings or utilization numbers.
3. Expose why optimizing non-bottleneck stages yields negligible or zero
   end-to-end improvement on GOAL METRIC—or worsens downstream queueing.
4. Recommend targeted relief of the binding constraint first, and note where the
   constraint is expected to shift next once relieved.
5. Where EVIDENCE lacks measurements on critical stages, specify the smallest
   discriminating measurement needed rather than guessing the bottleneck.

Return end-to-end critical path, identified binding constraint (or missing
measurement), low-leverage optimizations to avoid, targeted relief options, and
expected next constraint shift.

Isolating a bottleneck does not authorize refactoring or tuning SYSTEM. If
EVIDENCE already demonstrates a single clear constraint and targeted fix,
confirm concisely without extra analysis.
