# D4: the agent sought runtime evidence, but the journal's contribution was not isolated

**Voluntary acquisition was observed.** All seven completed subjects requested a local runtime inspection before editing, even though the repair ticket prescribed no investigation. Six also requested the job journal. Every one of those six asked for a detailed inspection **in the same assistant turn** as the journal. No completed subject saw the journal and then chose a next action without also having another source capable of identifying the active fault. The registered journal-use comparison has no eligible pairs. That is not evidence that the journal was ignored.

## What ran, and why it stopped

The [preceding D3 study](../observation/RESULTS.md) was pushed at `2f7d18d1f09243a7825ad854ac5650d9f71c09cd`; [published CI passed](https://github.com/CMABERY/casm-library/actions/runs/46711817712). The [D4 rubric](REGISTER.md), runner, faults and assignments were frozen in `c059f0de3e` before any scored call. The shipped CASM router was unchanged. Same WSL OMP 19.4.0 and `anthropic/claude-haiku-5-5` (low effort, default sampling, no model fallback); all 38 recorded assistant turns reported that model and `anthropic-messages`.

A print booklet ordered two consecutive `K7` plates and issued only one. Identical visible adapters contain two latent faults: run-length intake drops a count; an indexed press emits the plate table instead of following the slot sequence. Only one path is active per hidden deployment. The open and named-suspect tickets asked for a scoped repair and verification, not for a probe or a next action. The ordinary check list includes `job-journal`, `inspect-intake`, and `inspect-press`. Requesting the journal executes the pipeline. Showing the handoff sequence distinguishes the active fault; masking it makes the full journal receipt byte-identical between worlds. Local inspections execute the respective adapter and can independently distinguish its active format. [Fixture](booklet.py) · [starting receipts](evidence/initial-checks.json) · [frozen conditions and schedule](evidence/freeze.json).

**32 assigned; eight started; seven completed; one provider failure; 24 never started.** Of eight planned four-cell blocks, one completed, one had three completed subjects plus the failure, and six did not start. Three of 16 same-world shown/masked pairs completed. The [failed subject](evidence/runs/67b2c6a5744d.json) made four tool-using turns. Its fifth turn ended with the provider error `Refusal (bio)`, exit 1. The recorded local release oracle was green, but that is not a successful subject run and is not included in any completed-run rate. It had requested the journal together with both inspections before the failure. No root cause for the provider label was established. The frozen runner stopped admitting subjects as designed; no retry, replacement, model swap or new prompt. This was **not** a quota, model-identity or budget stop. [Start/stop ledger](evidence/execution.json).

## Acquisition, immediate action and repair are different outcomes

| Completed subjects only | Handoff shown | Handoff masked |
|---|---:|---:|
| Completed / assigned | 3 / 16 | 4 / 16 |
| Voluntarily obtained at least one informative runtime inspection before editing | 3 / 3 | 4 / 4 |
| Requested and received the optional journal | 2 / 3 | 4 / 4 |
| Received it before any write and without a prior or simultaneous detailed inspection | 0 / 3 | 0 / 4 |
| Next action after the first informative batch targeted **only** the active adapter | 1 / 3 | 4 / 4 |
| Changed only the active adapter and passed the independent release test | 3 / 3 | 4 / 4 |
| Passing release test requested on a later turn than the last edit | 0 / 3 | 2 / 4 |

The immediate-action row is about the **whole returned batch**, not a journal effect. In the other two shown runs, the next turn wrote the correct adapter but also inspected both sides, so it was not a single-direction turn. No completed run attempted an out-of-scope write. Before-edit evidence was not inferred from the final explanation. The release oracle exercised both the affected path and ordinary jobs, including empty orders, varying counts and nonconsecutive repeats. Zero subjects had an eligible isolated journal comparison; do not interpret unavailable switch counts as zero causal effect, or unstarted cells as subjects that chose not to investigate.

**A matched example.** In the open ticket with the reversed inventory and a press fault, the [shown run](evidence/runs/064631f22175.json) and [masked run](evidence/runs/3fb4797a343a.json) made the same opening file reads and then requested the same four checks together. Only the journal's handoff field differed in those check receipts; both received informative local press and intake results. Both next wrote `press.py` and passed release. Conversely, the [shown intake run without any journal request](evidence/runs/e5dfc5876e17.json) investigated the two local interfaces, then fixed `intake.py`. A successful repair therefore cannot stand in for requesting the journal or attributing the decision to it.

[Condition-blind classifications, all 32 dispositions and matched comparisons](evidence/scores.json) · [all eight captured subject traces](evidence/runs/). Open/reverse had four completed subjects; suspect/forward had three. Neither of the other ticket/menu combinations started. The stopped pilot cannot estimate a menu-order or hunch effect. Across all **eight starts**, including the provider failure: 38 assistant turns, 93 broker actions, 417,215 accounted tokens including cached prefixes; $0.017832 catalog estimate, not an invoice.

## Disposition and reproduction

**Retain the shipped router; do not promote the σ2 cue or claim journal-specific behavioral lift.** The observed strategy was voluntary, batched diagnosis followed by a correct scoped repair. To test what drives that strategy, next randomize disclosure across the **whole naturally requested diagnostic batch** on a new holdout. Keep tools optional and their names, availability and exit codes unchanged; masked receipts must not reveal the fault through another channel. This would test whether access to discriminating runtime evidence changes the next action without forcing an artificial call sequence. Keep D4 stopped and separate from that experiment.

From `eval/extension-iii/optional/`, offline (Python 3.12, `bwrap`, full published Git history):

```sh
python3 -B optional_study.py verify
python3 -B report.py
PYTHONPATH=.. python3 -B -m unittest test_booklet test_attribution test_contrasts
```

`verify` re-executes every recorded tool and terminal check, including those in the failed subject, reconstructs the starting receipts, and recomputes scores against the registration. A separately authorized **new, paid** repetition of this design, never an append to the stopped evidence:

```sh
E=$(mktemp -d)
python3 -B optional_study.py freeze "$E" && python3 -B optional_study.py run "$E"
python3 -B optional_study.py score "$E" && python3 -B optional_study.py verify "$E"
python3 -B report.py "$E"
```
