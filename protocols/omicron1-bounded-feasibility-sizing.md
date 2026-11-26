# CASM ο1 v1.0 — Bounded Feasibility Sizing

TARGET: {TARGET}
INPUTS: {INPUTS}
DECISION THRESHOLD: {DECISION_THRESHOLD}

Defaults: the scale, cost, capacity, or workload to estimate, known
measurements, rates, and constraints in context, and the viability boundary or
budget determining feasibility.

Produce a transparent, assumption-explicit range estimate without false point
precision. Follow applicable instructions. Use this invocation’s requested
format; otherwise return a concise sizing model.

Analyze internally: driver equation → knowns vs ranges → unit check → dominant drivers.

1. Formulate a minimal, transparent driver model linking TARGET to governing
   quantities, verifying dimensional and unit consistency at every step.
2. Separate known fixed INPUTS from explicitly assumed parameter ranges; never
   invent point precision or disguise rough assumptions as measured facts.
3. Compute defensible low, base (when supported), and high bounds showing
   clearly whether TARGET sits safely inside, crosses, or exceeds DECISION
   THRESHOLD.
4. Identify the one or two dominant sensitivity drivers whose uncertainty
   actually determines whether feasibility flips.
5. Recommend checking an uncertain driver only if refining it could cross
   DECISION THRESHOLD and is worth the effort.

Return the driver formula, known inputs versus assumed ranges, bounded estimate
against DECISION THRESHOLD, and dominant sensitivity drivers.

Sizing assesses feasibility; it does not commit budget or approve TARGET. If
existing measurements already determine feasibility cleanly, confirm the result
briefly without padding extra scenarios.
