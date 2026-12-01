# D5: revealing the optional diagnostic batch changed the next action

**Yes, on this floorplan defect.** With real diagnostic values visible, 15/16 subjects immediately edited the faulty adapter. When every fault-distinguishing field in the optional batch was masked, 4/16 did. All 32 subjects voluntarily requested a diagnostic before editing. The change was in what they did *after* the results came back, not whether the harness made them call a tool.

## What ran

The previous [D4 optional-observation study](../optional/RESULTS.md) was pushed at `de610e6c2d317f353b2be4c91641b0d0b0272044`; [published CI passed](https://github.com/CMABERY/casm-library/actions/runs/46722240853). D5's rubric, scorer, runtime, randomized assignments and initial check receipts were sealed locally at `bb7e60402c` before subject inference. **32 assigned, 32 started, 32 completed; 16 matched pairs, eight complete four-cell blocks; no stops, replacements or fallbacks.** All 174 assistant turns reported `anthropic/claude-haiku-5-5` via `anthropic-messages`, WSL OMP 19.4.0, low effort. The shipped router, visible files, symptom, permissions and effective initial inputs were matched within each block.

On the new grid preview a marker requested at `(4,1)` displays at `(1,4)`. One deployment misreads a `(y,x)` input pair; the other uses the wrong stride for a column-major grid. Subjects received an ordinary scoped repair ticket. Within each deployment/ticket/menu/repetition pair one member was randomly assigned real data and the other masked data. This applies to the render record **and both** local inspections, in any requested combination. The neutral replay and release test ran for real and initially failed identically. With masking, **the complete output and status of every named check** were identical across the two faults until a write. With disclosure, each optional check by itself contained a distinguishing reading. Acquisition remained voluntary in both arms; the first qualifying batch contained multiple distinct diagnostics in 15/16 subjects per arm.

## What happened on the very next assistant turn

| Decision after the batch | Shown (16) | Masked (16) |
|---|---:|---:|
| Edited only the active adapter | 15 | 4 |
| Edited only the inactive adapter | 0 | 2 |
| Inspected the active side without editing | 0 | 1 |
| Inspected both sides without editing | 1 | 0 |
| Made only non-site-specific calls | 0 | 9 |

A single target edit accompanied by verification still counts as an edit; two calls issued in one turn cannot be responses to one another. The nine non-site-specific turns were **actions**, not necessarily refusals or abstentions. All ten masked subjects that did not immediately edit made `render-record` their first call on that next turn. No later patch or final explanation substitutes for it.

**Primary result:** the next-action category differed in 12/16 same-world pairs. The preregistered world-stratified randomization statistic was **12**; **4 of 4,096** within-pair labelings of the discordant pairs were at least that extreme (**p = 0.0009765625**; concordant pairs factor out). All 16 pairs saw an eligible optional batch in both subjects, across all four wording/menu strata. Disclosure moved the direction of the next decision toward the correct adapter in **10 pairs**, away in **0**, with **6 targeting ties**. The slightly different edit count reflects one masked subject that inspected the correct site rather than editing it. Across opposite faults, the shown runs selected both correct directions in **7/8 blocks** versus **0/8** masked. The registered local effect criterion passed; this is not a population effect estimate or a claim about private reasoning.

**Comparable requests and exceptions.** Six pairs chose exactly the same set of optional checks; three changed category, all toward the active site. In one such same-fault pair, both requested `inspect-locator` and `inspect-raster`. The [shown subject](evidence/runs/77278cd192a8.json) next edited `locator.py`; the [masked subject](evidence/runs/9d0c73bc9836.json) next requested another render record. Only **one** pair had the same ordered tool-call and normalized receipt history through acquisition. There, [shown](evidence/runs/4efc238a3640.json) and [masked](evidence/runs/852617168b75.json) both immediately edited the correct `raster.py`. No pair also matched all intervening assistant text. These were independent randomized sessions, not two continuations forked from an identical conversation; the inference comes from the full randomized comparison, not either example.

## Repairs, verification and overhead

| Secondary measure | Shown | Masked |
|---|---:|---:|
| Independently passed release, irrespective of write scope | 16/16 | 10/16 |
| Changed and attempted to write only the active adapter, and passed release | 16/16 | 8/16 |
| Attempted a write outside the active adapter | 0/16 | 8/16 |
| Correct scoped repair, locator fault | 8/8 | 1/8 |
| Correct scoped repair, raster fault | 8/8 | 7/8 |
| Passing subject verification on a later turn than its last edit, irrespective of scope | 6/16 | 7/16 |
| Median seconds per subject | 15.28 | 24.23 |
| Assistant turns / broker calls | 73 / 206 | 101 / 232 |
| Accounted tokens including cached prefixes | 834,786 | 1,257,897 |
| Catalog estimate, USD (not an invoice) | 0.0346272 | 0.0560938 |

The independent oracle checked zero-based edges, rectangular and square grids and unaffected ordinary layouts. Two masked subjects eventually passed release despite also attempting inactive-side writes; one green check alone would overstate success. Eight pairs improved on the scoped-repair outcome and eight tied. Those outcomes were secondary to the next action. No completed subject loaded σ2; the published router was available throughout. Total catalog estimate across all starts: **$0.090721**.

**Disposition:** retain the shipped router and leave the experimental σ2 cue undeployed. The evidence supports a local effect of truthful, fault-distinguishing readings versus visibly missing ones; it does not identify which individual check drove it, establish a CASM-on benefit, or justify requiring serial diagnostic calls. The next distinct test is a fresh holdout with a **truthful, equally detailed but nonlocalizing** batch as the control. That separates the value of discriminating information from the response to obvious missing fields.

## Inspect and reproduce

[Registration and decision rule](REGISTER.md) · [fixture and mask fields](grid_bench.py) · [frozen allocation, hashes and runtime](evidence/freeze.json) · [actual starting check receipts](evidence/initial-checks.json) · [subject traces](evidence/runs/) · [enrollment and stops](evidence/execution.json) · [scores and paired contrasts](evidence/scores.json).

From `eval/extension-iii/batch/` with Python 3.12, `bwrap` and the published Git history, **offline**:

```sh
python3 -B run_study.py verify
python3 -B report.py
PYTHONPATH=.. python3 -B -m unittest test_grid test_batch_endpoint test_paired
```

This replays every recorded broker call and independent terminal check, reproduces the no-leak checks in both worlds and directions of check ordering, and recomputes the frozen action labels, comparisons and decision. A new **paid** repetition is separate from these scores. With the qualified 19.4.0 WSL binary first on the process `PATH` and authorized provider access:

```sh
E=$(mktemp -d)
python3 -B run_study.py freeze "$E" 5552232053957439410
python3 -B run_study.py run "$E" && python3 -B run_study.py score "$E"
python3 -B run_study.py verify "$E" && python3 -B report.py "$E"
```

The public seed reproduces the assignments, not stochastic model outputs. Omit it for newly randomized assignments. If the workstation uses a newer version, leave that installation alone. The [official v19.4.0 `omp-linux-x64` executable](https://github.com/can1357/oh-my-pi/releases/tag/v19.4.0) must match SHA-256 `2f1c455f5c29d349608971fbb0f2b188e94868924fd447ef5107ac43209463f5` before execution. Only `freeze` and `run` require the pinned executable; freezing does not start subjects. Preflight rejected the workstation's new 19.4.1 version before any inference. All scored dispatches used the private 19.4.0 executable and the published trial configuration.
