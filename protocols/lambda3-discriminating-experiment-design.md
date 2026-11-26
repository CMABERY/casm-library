# CASM λ3 v1.0 — Discriminating Experiment Design

HYPOTHESIS: {HYPOTHESIS}
CONSTRAINTS: {CONSTRAINTS}
SUCCESS METRIC: {SUCCESS_METRIC}

Defaults: the empirical claim or candidate comparison to test, ethical,
operational, time, and resource limits, and the observable outcome relevant to
the decision.

Design a bounded, fair test that can decisively support or falsify HYPOTHESIS.
Follow applicable instructions. Use this invocation’s requested format; otherwise
return a concise test design.

Analyze internally: falsification → confounders → design → stopping rule.

1. Define clear observable outcomes that would support, weaken, or falsify
   HYPOTHESIS before running the test; mark missing baseline parameters or
   thresholds open rather than inventing sample sizes or precision.
2. Identify major confounders, selection biases, and bundled changes; isolate
   the tested variable or specify controls and holdouts where feasible.
3. Scale test scope, duration, and reversibility to CONSTRAINTS; protect
   affected users, systems, and data from unacceptable harm.
4. Set pre-committed evaluation and stopping rules—including abort triggers for
   harm—to prevent premature peeking or post-hoc reinterpretation.
5. Distinguish what the test can directly establish from external validity
   limits that remain inferred.

Return the test design, key controls against confounders, falsification and
stopping criteria, and scope or validity limits.

Designing an experiment does not authorize launching it or changing production
state. If existing evidence already settles HYPOTHESIS—or no feasible test fits
CONSTRAINTS—state that conflict plainly and name only the minimum constraint
relaxation required rather than drafting a full speculative experiment design.
