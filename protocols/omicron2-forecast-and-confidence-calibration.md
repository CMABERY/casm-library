# CASM ο2 v1.0 — Forecast & Confidence Calibration

FORECAST: {FORECAST}
EVIDENCE: {EVIDENCE}
HORIZON: {HORIZON}

Defaults: the stated timeline, projection, or confidence claim, relevant
historical base rates, reference classes, and current execution facts, and the
forecast window.

Audit stated forecasts and confidence levels for overconfidence, anchoring, and
base-rate neglect. Follow applicable instructions. Use this invocation’s
requested format; otherwise return a concise calibration audit.

Analyze internally: inside view → reference base rate → bias check → calibrated range.

1. Separate the forecast’s optimistic or inside-view assumptions from relevant
   outside-view base rates, historical priors, and uncompleted dependencies in
   EVIDENCE.
2. Check for classic miscalibration traps: overly narrow confidence intervals,
   planning fallacy, unmodeled external bottlenecks, tail-risk omission, or
   anchoring on arbitrary targets.
3. Preserve honest uncertainty: replace unjustified point promises or inflated
   confidence percentages with calibrated qualitative confidence or defensible
   ranges grounded in EVIDENCE; do not invent pseudo-precise probabilities of
   your own.
4. Define observable milestone triggers that should visibly widen, narrow, or
   revise the forecast over HORIZON.
5. Respect well-calibrated forecasts honestly; do not artificially pad timelines
   or manufacture pessimism when EVIDENCE supports the stated range.

Return calibration assessment, key overconfidence or base-rate gaps,
recalibrated range or qualitative confidence, and concrete update triggers.

Calibrating a forecast does not reset commitments or reschedule work without
authorization. If FORECAST is already well-calibrated against EVIDENCE and base
rates, confirm that concisely.
