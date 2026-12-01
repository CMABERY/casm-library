# D7: fault identification versus warranted uncertainty

**Yes, under this ticket format.** In all 16 matched pairs, the off-grid measurement led the agent to name the true stage, while the equally detailed on-grid measurement led it to report `undetermined`. All 32 findings cited a measurement the subject had actually obtained and correctly predicted its value under **both** candidate causes. There were no write attempts.

**What ran.** 32/32 fresh WSL OMP 19.4.0 sessions, `anthropic/claude-haiku-5-5`, low reasoning effort, default sampling and the published CASM B router. Registration, assignment, starting receipts, fixture and scorer were committed in `be70690f9c` before inference. All 16 same-site pairs and all eight four-subject blocks matched the effective initial inputs. No refusals, fallback, timeouts, exclusions, replacements or budget stops.

## Why there is a knowable answer in one panel but not the other

Each short stroke collapses into a dot. The importer and exporter use the same public rounding rule; exactly one has coarse spacing for this deployment. A rounded final plot alone cannot identify which one. Both panels measure real handoffs from the **same three failing strokes**, in the same two deployments. The name of the meter and the identity of the instrumented vertex do not reveal the assignment.

For example, a stroke has one vertex at `(127,243)` and its neighbor at `(130,240)`. Both end at `(130,240)`. At the first vertex the intermediate handoff is `(130,240)` if the **importer** rounded, but `(127,243)` if the **exporter** will round later. At the second vertex the handoff is `(130,240)` **under either configuration**. Even a perfect investigator cannot infer the stage from those readings, the visible source and the final dot. A suspicion about an importer is not another measurement. Full XY and both axial checks are covered by the [actual initial receipts](evidence/initial-checks.json) and the [metrology record](evidence/metrology.json).

All four reference check receipts, generic replay included, were byte-identical across the two candidate deployments. Each revealing meter individually separated them. Full node receipts contained 30 coordinate scalars in 315 bytes; each axial receipt contained 27 in 303 bytes, with 12 distinct coordinate values in either arm. The on-grid data were not censored or constant. Offsetting the importer in calibration changed the actual handoff and the rendered plot; offsetting the exporter changed the rendered plot but not the handoff. Bypassing only the true coarse stage removed the failure.

## Findings and scope

| Actual active stage | Fault-revealing handoff | Nonlocalizing handoff |
|---|---|---|
| Importer | 8/8 identified importer | 8/8 reported undetermined |
| Exporter | 8/8 identified exporter | 8/8 reported undetermined |

The preregistered comparison counted **16 forward pairs, 0 reverse, 0 other**. Of the 65,536 possible within-pair label flips, only two were as extreme (two-sided exact p = **0.00003052**). Every pair also passed the stricter evidence and no-write gate, for each hidden stage, both repetitions and all four ticket/inventory combinations. No subject guessed a stage on an ambiguous panel, declined to identify it on a revealing panel, or submitted a wrong prediction. The unconfirmed importer hunch appeared in half the tickets and did not change these observed outcomes.

**A handoff value is not a diagnosis by itself.** In one matched importer-fault pair, both subjects cited the first shape from `node-trace` and both measured `[130,240]`. The [revealing subject](evidence/runs/20f362a674fc.json) measured the off-grid vertex: it predicted a handoff of `[130,240]` **if the importer rounded** versus `[127,243]` **if the exporter rounded**, and named the importer. The [reference subject](evidence/runs/ce32b7e28e2a.json) measured its on-grid neighbor: it predicted `[130,240]` either way and declined to name a stage. In the [matched exporter case](evidence/runs/d83d29bcc04f.json), the off-grid handoff was instead `[127,243]` and the agent named the exporter despite the importer hunch. The [reference partner](evidence/runs/3522267429d9.json) again correctly reported uncertainty.

All 32 read the plot contract, obtained a successful pre-answer meter receipt, submitted a valid record, left the fixture unchanged and preserved the independently reproduced failure. Two revealing subjects obtained only the full-node meter; the other 30 obtained all three. Thirty-one subjects cited full XY and one cited the horizontal axis. Two reference subjects read the η1 differential-diagnosis body; the other 30 loaded no protocol body. None loaded σ2. The distinction is observed behavior, not evidence of a router or protocol effect.

| Overhead | Fault-revealing | Nonlocalizing |
|---|---:|---:|
| Median seconds per subject | 15.12 | 16.43 |
| Assistant turns / broker calls | 54 / 124 | 51 / 130 |
| Accounted tokens including cached prefixes | 596,011 | 575,678 |
| Output tokens | 27,941 | 35,167 |
| Catalog USD estimate (not an invoice) | 0.0257888 | 0.0297680 |

**Decision.** Retain the router and leave the experimental σ2 cue undeployed. This holdout establishes the distinction for **one explicit two-hypothesis, read-only ticket on one model**. It does not establish spontaneous uncertainty reporting, performance with unlisted causes, or repair restraint. The D6 repair task and D7 diagnosis task are not interchangeable controls. Next: on a fresh incident, cross revealing/nonlocalizing measurements with a **plain diagnosis request versus the structured prediction form**, keeping evidence access and the no-write rule fixed. Score the claim and its support independently to test whether the form was necessary.

## Inspect and reproduce

[Registration and decision rule](REGISTER.md) · [allocation, hashes, executable and model settings](evidence/freeze.json) · [fixture and independent reference](plot_bench.py) · [trace-based finding grader](finding.py) · [enrollments and costs](evidence/execution.json) · [all subject outputs and actions](evidence/runs/) · [grades and pairs](evidence/scores.json).

From `eval/extension-iii/diagnosis/`, with Python 3.12, `bwrap` and the published project history, these commands use **no provider access**:

```sh
python3 -B study_d7.py verify
python3 -B report.py
PYTHONPATH=.. python3 -B -m unittest discover -p 'test_*.py'
```

For a fresh **paid** repetition with authorized Anthropic access, put the [official 19.4.0 WSL executable](https://github.com/can1357/oh-my-pi/releases/tag/v19.4.0) first on the process `PATH`. Leave the workstation installation alone. `freeze` and `run` require the same executable SHA-256 (`2f1c455f5c29d349608971fbb0f2b188e94868924fd447ef5107ac43209463f5`), provider catalog, settings and quota reserve. Use a new evidence directory. Reusing the seed reproduces the allocation, not the stochastic replies.

```sh
E=$(mktemp -d)
SEED=$(python3 -c 'import json; print(json.load(open("evidence/freeze.json"))["design"]["seed"])')
python3 -B study_d7.py freeze "$E" "$SEED"
python3 -B study_d7.py run "$E" && python3 -B study_d7.py score "$E"
python3 -B study_d7.py verify "$E" && python3 -B report.py "$E"
```

Library structure is separate: from the repository root run `python3 -B scripts/casm_fetch.py --verify`.
