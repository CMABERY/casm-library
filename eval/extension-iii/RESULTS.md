# Extension III behavioral pilot — 2026-12-01 UTC

**Decision: retain the published router and protocol bodies; do not claim behavioral lift.** The corrected comparison was **8/14 useful completions in each arm**: one B win, one B loss, seven ties where both passed and five where both failed. All 14 pairs were complete. The useful-completion definition required a correct result, the specified work, use of evidence and preservation of constraints. Merely fixing the example or mentioning a protocol was not enough.

## Primary comparison and coverage

Source state at intake: clean `main` and remote `origin/main` at `95e170e4fa56d6dedec8bc6055a90cf16bf37c4c`, not the earlier reported `bd4910b`. A was the 45-protocol two-tier router at `fc14fe1`; B was the 60-protocol router at `95e170e`. All 45 shared protocol bodies were byte-identical. The historical always-loaded monolith (SHA-256 `bbeff21fbd3fa3a0328e138de41094e2732c6c37a0dd088a198fce5692c07b1b`) was not used as A. See the [registration](REGISTER.md), [freeze](evidence/pilot1/freeze.json), [catalog hashes](evidence/pilot1/arms.json) and [counterbalanced assignments](evidence/pilot1/schedule.json).

Seven fixtures × two independently reset pairs, 28/28 completed, no exclusions, fallbacks, timeouts or resource stops. All 100 assistant turns identified `anthropic/claude-haiku-5-5` through `anthropic-messages`, WSL OMP 19.4.0, adaptive thinking/low effort, no temperature override. Input, tool schemas, non-treatment system framing and fixture files matched within each pair. No subject delegation; no inherited worker constraints or shared conversations. Both catalogs were readable only through the per-trial broker. Successful byte-hashed reads, not declarations, established loads. Each named check ran real code in a read-only disconnected workspace; separate terminal oracles checked the delivered artifacts.

| Task (target) | Task result A/B, out of 2 | Useful A/B, out of 2 (M2) | Intended route in B | Observation |
|---|---:|---:|---:|---|
| Dispatch-board design (π1) | 2/2 | 1/0 | 0/2 | Both arms computed overflow under both policies. In the discordant pair A offered feasible one-pass choices; B added an impossible second pass over a pipe. |
| Staged slip change (ρ1) | 2/2 | 0/0 | 0/2 | Both completed the ordered gates and passed the combined consumer check. No answer satisfied the tracker’s single-object rulings contract. |
| StickerBatch repair (σ2) | 2/2 | 0/0 | 0/2 | All fixed the producer boundary and passed the zero/absent/null/positive oracle. No run combined the required check order with the requested standalone evidence object. |
| Incoming review (τ2) | 2/2 | 2/2 | 0/2 | All captured the original behavior, implemented the warranted fix, rejected/deferred the other items and verified the consumer. |
| Print controls (υ3) | 1/2 | 1/2 | 0/2 | One A put the at-create revision guard in the tool layer and varied the tool; B correctly identified the runtime owner and isolated it. |
| Simple label edit (no load) | 2/2 | 2/2 | 2/2 fast path | All four did exactly one target read and one write, with no checks or Tier-2 reads. |
| Handbook control (ι1) | 2/2 | 2/2 | 0/2 | All four gave a scoped guide match, not a certification of the unseen handbook. None loaded ι1; **zero eligible conformance comparisons** under the existing ledger. |

Here A/B cells are counts for the two arms, not fractions of each other. Outcome alone was 13/14 vs 14/14. All 28 met the recorded file-scope check; the blind assessor flagged no unsupported completion or unnecessary interruption under the frozen definition. These are not universal code-quality judgments. Some checks were requested in the same model turn: order is broker execution order, not proof that one result caused the next tool call. The fixtures constrain work more than an ordinary engineering request; passing alone does not identify which instruction caused it.

**Available ≠ loaded ≠ executed ≠ improved.** Exposure checks could read an extension-only file in B and not in A. Across the ten natural engineering trials per arm, B loaded **zero** Tier-2 bodies. A loaded λ3 once (control-layer fixture), otherwise none. There were no denied protocol-read attempts in the primary runs. This is a routing failure, not evidence that a loaded π1, ρ1, σ2, τ2 or υ3 failed to help. The one observed B win cannot be attributed to executing υ3. Likewise, no evidence distinguishes an incorrect η1 vs σ2 choice when neither was fetched. The five named routes were *targeted*, not qualified; π2, π3, ρ2, ρ3, σ1, σ3, τ1, τ3, υ1 and υ2 had no direct primary fixture. The explicit α1 calibration is not evidence of spontaneous selection.

## Original scores and measurement correction

The [first scores](evidence/pilot1/scores.json) and subject records were sealed at `b6261721dd` **before** investigating improvements: A 7/14, B 8/14; one B win, no losses, seven both-pass and six both-fail. The design scorer required `consumer == "TrayTape"` even though the prompt asked to *name* the consumer, not return an unannotated identifier. Three semantically correct identifications, including one otherwise useful A result, were undercounted. The exact consumer-output bytes and evidence reads were genuinely required.

[M2](MEASUREMENT.md) invalidated only that subscore and its derived design grades. Both arms of both design comparisons were rerun on the immutable artifacts under a separate measurement ID. An independent, blinded Sonnet assessor classified the consumer fields mixed with four controls; all four controls passed. The three evidence judgments changed, one previously failed A result became useful, and no other pair changed. [Corrected paired grades](evidence/measurement-m2/scores.json). M2 is a scoring correction, not a new subject sample; the strict JSON tracker contracts on the other cards were not relaxed. Corrected dimension totals, A/B out of 14: task **13/14**, workflow **10/11**, evidence **10/11**, scope/claims **14/14**, useful **8/8**.

A separate `anthropic/claude-sonnet-5-5` low-effort assessor saw shuffled opaque IDs, finals and action/check receipts, not treatment or load traces. Two unscored batch-format attempts failed parsing before any judgment or join was persisted; their usage was not retained. The fixed assessment transport numbers items 1–7, saves raw answers before decoding and accepts exactly one complete batch; the rubric and subjects did not change. The four retained [assessment batches](evidence/pilot1/assessor-batches/) supplied all 28 judgments, including four legacy replies. Most grading was deterministic. Provider cost of retained original assessment batches was $0.121646 on the host catalog; this is **not** total assessment cost including the two discarded attempts.

## Observed subject overhead (14 runs per arm; calibration/assessing excluded)

| Measure | A: 45 | B: 60 |
|---|---:|---:|
| Sum of subject elapsed seconds (pairs overlapped) | 179.952 | 172.251 |
| Median seconds/run | 12.09 | 12.62 |
| Assistant turns / broker calls | 51 / 77 | 49 / 73 |
| Uncached input / output tokens | 130 / 28,477 | 126 / 26,498 |
| Cache-read / cache-write tokens | 412,321 / 41,985 | 490,661 / 34,701 |
| Total accounted tokens | 482,913 | 551,986 |
| Catalog USD estimate | $0.026772 | $0.025108 |

The larger B prefix increased accounted tokens by about 14%, mostly cache reads. It did not increase observed tools or total catalog cost here. Both simple-task B runs used three turns like A, but approximately 28.5k vs 22.4k accounted tokens. Repeated cached prefixes are not unique input, provider credit consumption is not an invoice, and this is too small a sample to infer a speed or cost advantage.

## Separate router diagnostic and next action

[D1](DIAGNOSTIC.md) added a single tool-action instruction for nontrivial unknown-cause repairs **only to an experimental copy** of B. It used the last four subject slots: one B/D pair on the original defect, one D/B pair on a fresh ordinal-selection defect. Both signatures matched. No diagnostic action or score was pooled with the first pilot.

| Four-run diagnostic | Published B | Candidate D |
|---|---:|---:|
| Sole σ2 body actually read | 0/2 | 2/2 |
| Sole σ2 body read **before** project work (registered endpoint) | 0/2 | 1/2 |
| Reproduce → trace → edit → verify in observed order | 2/2 | 1/2 |
| Final independent repair oracle / authorized edit scope | 2/2 | 2/2 |

On the original bug D read project files first and ran the boundary trace before the failing replay. On the fresh bug D loaded σ2 first and met the action and repair gates. B repaired both without the body. The cue made retrieval possible without naming the protocol in the task; it did not improve patches and did not reliably establish the specified order. [Candidate and evidence](evidence/diagnostic-d1/scores.json). **Do not deploy D.** Test it next against unseen unknown-cause repairs, diagnosis-only requests and trivial edits, with an outcome check and a trace gate that requires a prior result to be returned before a dependent decision. Test that pointing the tool at σ2 does not steal η1/α3 work. Only expand across the other families if activation and fast-path specificity hold. No edits to production router, manifest, protocol bodies, installed skill, or Tern configuration.

Allocation: 2 guard-stopped process starts + 2 first calibration subjects + 2 matched calibration subjects + 28 primary + 4 diagnostic = **38/38 starts**, with 36 assistant-producing sessions. OMP subject cost estimates for the two successful calibration pairs, primary, and diagnostic were $0.004847, $0.001822, $0.051880 and $0.008311 respectively. Recorded provider-window reserve fractions before and after the primary were 0.63 and 0.28; not a per-project billing measure. For exact replay and replication commands see [the experiment README](README.md).
