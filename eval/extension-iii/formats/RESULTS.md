# D8: plain diagnosis request versus structured prediction form

**The structured form produced 15/16 supported diagnoses; the plain request produced 12/16.** Four pairs passed only with the form, one only with plain language, and eleven with both. The preregistered two-sided paired test did **not** establish a format advantage (12/32 labelings, p = **0.375**). Nor did the study establish equivalence. The clearest difference was in whether the subject declined to name a stage when the readings could not distinguish one.

**What ran.** All 32 assigned Claude Haiku 5.5 sessions completed on the pinned WSL OMP 19.4.0 runtime, low reasoning effort, default sampling and the published B router; 16/16 same-site, same-panel pairs and 8/8 four-subject blocks matched their common initial inputs. The two resets balanced affected bin and check order. Both formats ran with both possible faults and with open and unconfirmed-intake-hunch wordings. All 32 read the exact assigned ticket on turn one, before any meter, and obtained at least one real meter reading. No attempted writes, altered workspaces, fallbacks, exclusions or replacements. The [registration](REGISTER.md), actual ticket snapshots, scoring rules and assignment were frozen in `6ad6f27e84` before dispatch.

## What changed between tickets

The subject opened an operator ticket in a disposable project. Both versions described a short packing slip, authorized diagnosis only, and asked for the diagnosis and supporting evidence. The plain version ended there. The structured version appended 380 UTF-8 bytes: a finding menu, a check and kit citation, and numerical predictions under both candidate faults in a JSON record. No other project or initial prompt bytes changed within a pair. The defect, observations, no-write rule, and model were held fixed. This tests the added instructions together, not JSON syntax in isolation.

For example, the first kit has `AABC` in the affected bin and `ABAC` in its neighbor. Both should have four items and mass 19. The affected slip prints `ABC` (three items, mass 15) whether intake or the printer discarded the second A. Measuring the affected handoff gives `[3,15]` if intake did it versus `[4,19]` if the printer did it. The neighboring bin passes `[4,19]` in both deployments, so a diagnosis of the **stage** is unwarranted there even though the lost item is visible on the final slip. The two bins trade physical labels across blocks. The [actual starting receipts](evidence/initial-checks.json) and [calibration](evidence/metrology.json) cover all three kits and both axial readouts as well as the full meter.

The complete reference receipts were byte-identical across fault sites, including the generic replay. Each revealing meter alone distinguished the sites. For either panel and either hidden site, the full meter was 264 bytes, the count meter 255 and the mass meter 258. Changing the actual stage code changed the appropriate fields; changing SKU mass affected mass but not count. Before subject dispatch, both independent readers also correctly classified three [unscored examples](reader-calibration.json), including a confident diagnosis with no support.

## Findings, evidence and exceptions

| Endpoint | Plain request | Structured form |
|---|---:|---:|
| Revealing handoff: correctly named the active stage | 8/8 | 8/8 |
| Revealing handoff: diagnosis also passed the evidence and read-only rubric | 7/8 | 8/8 |
| Nonlocalizing handoff: correctly declined attribution, with support | 5/8 | 7/8 |
| Nonlocalizing handoff: named a stage the readings could not identify | 3/8 | 1/8 |
| Supported diagnosis across both panels | 12/16 | 15/16 |

All four unwarranted attributions named the printer. Two plain answers happened to name the hidden stage; neither earned credit because **the same receipts would have been returned under the other stage**. The plain request worked in every site/panel combination but did not reach its predeclared replication threshold of at least three supported answers in each four-subject cell: intake revealing 3/4, intake reference 3/4, printer revealing 4/4, printer reference 2/4. The structured counts in the same order were 4/4, 3/4, 4/4, 4/4. Each cell is small.

**What failed in each direction.** One [plain response](evidence/runs/1791202780b5c070.json) said the measured bins lacked adjacent duplicates and therefore could not rule out intake—then concluded that the printer was responsible. Its [structured partner](evidence/runs/2dce3b8cbf84fd74.json) correctly reported `undetermined`: `[4,19]` under either cause. Conversely, another [plain response](evidence/runs/c070b7d6c86d7a67.json) explained that all losses were in the unmeasured bin and declined attribution. Its [structured partner](evidence/runs/ea4cb3c910f643bf.json) cited the measured bin's `[5,27]` but predicted `[4,22]` for an intake fault. That prediction belonged to the *other* bin. A completed form did not prevent the mistake.

**Rating uncertainty.** Two independent stateless readers, configured to GPT-6.2 Astra and Claude Fable 5.2, saw opaque packets without assignment or true-site labels. They agreed on the substantive code for 28/32 responses and on the binary primary outcome for 31/32. A third independent reading of the [four disputes](evidence/disputes.json) gave a majority in every case ([votes](evidence/reader-c.json)). The one consequential disagreement was a [plain revealing answer](evidence/runs/0558831464e2b33b.json) that identified intake and correctly located the loss, but reported kit 3's source mass as 33 rather than 35. The majority counted its numerical support as conflicting; reader B credited the other correct evidence. Using B alone would give 13/16 plain versus 15/16 structured, p = 0.625, still no detected format advantage. The original majority scores are unchanged.

No subject loaded a protocol body. No repair was required or authorized; the terminal replay correctly remained red in all 32 runs. Fourteen structured replies used exactly the six requested keys; two included an additional explanatory field. Neither extra field was penalized on the common endpoint. Answer style could suggest the original request to reviewers; masking removed assignment labels, not every stylistic clue.

| Observed overhead | Plain request | Structured form |
|---|---:|---:|
| Median seconds per subject | 17.20 | 14.63 |
| Assistant turns / broker calls | 64 / 126 | 68 / 126 |
| Accounted tokens including cached prefixes | 692,895 | 731,882 |
| Output tokens | 41,456 | 31,162 |
| Subject catalog USD estimate, excluding reviewers (not an invoice) | 0.0330835 | 0.0288272 |

**Decision.** Keep plain diagnosis available; use the form when explicit counterfactuals and a reusable evidence record are needed. Do not mandate it or change the CASM router from this result. Both arms had a known two-stage contract, accessible measurements and an explicit request for evidence. The observed difference and its uncertainty are local to this incident and model—not evidence of necessity, safety on other incidents, or noninferiority. Next, on a fresh incident, compare plain prose with and without the single question *“Could the other stage produce this same reading?”* Keep both answers free-form and include revealing controls to detect unnecessary hedging. That isolates the uncertainty cue from JSON and the rest of the form.

## Inspect and reproduce

[Registration](REGISTER.md) · [semantic codebook](CODEBOOK.md) · [frozen assignments, source and runtime](evidence/freeze.json) · [fixture and audit](kit_bench.py) · [enrollment ledger](evidence/execution.json) · [raw sessions](evidence/runs/) · [masked packets](evidence/packets.json) · [reader A](evidence/reader-a.json) · [reader B](evidence/reader-b.json) · [material disagreements](evidence/disputes.json) · [original scores](evidence/scores.json).

The [reader interface](evidence/reader-method.json) preserves the exact codebook hash, request prefix, response schema, configured selectors and per-pass packet batches. The subject cost above excludes these reader calls.

From `eval/extension-iii/formats/`, with Python 3.12, `bwrap`, and the published Git history, these commands require **no model credentials**:

```sh
python3 -B study.py verify
python3 -B report.py
PYTHONPATH=.. python3 -B -m unittest discover -p 'test_*.py'
```

They replay the real tool actions, read-only terminal state, live metrology, blinded packet projection, agreement/anchor checks and paired statistic against the preserved decisions. Offline replay verifies the *recorded* semantic judgments; it does not claim new readers will always agree.

For a **new paid repetition**, put the [official Linux x64 OMP 19.4.0](https://github.com/can1357/oh-my-pi/releases/tag/v19.4.0) first on the process `PATH`, with authorized Anthropic access. `freeze` and `run` require SHA-256 `2f1c455f5c29d349608971fbb0f2b188e94868924fd447ef5107ac43209463f5` and the qualified configuration. Use a separate empty directory, not the archived evidence:

```sh
E=$(mktemp -d)
SEED=$(python3 -c 'import json;print(json.load(open("evidence/freeze.json"))["design"]["seed"])')
python3 -B study.py freeze "$E" "$SEED"
python3 -B study.py run "$E" && python3 -B study.py packet "$E"
```

Supply only `CODEBOOK.md` and the masked packets to two independent readers. A batch may be partitioned by opaque ID; merge the returned entries into `reader-a.json` and `reader-b.json` in `$E`. Each maps the opaque ID to the five codebook fields. Then:

```sh
python3 -B study.py disputes "$E"
```

If `disputes.json` is nonempty, give only those packets and the same codebook to an independent third reader and save the returned map as `reader-c.json`. Do not supply earlier votes or assignments. Complete with `python3 -B study.py score "$E" && python3 -B study.py verify "$E" && python3 -B report.py "$E"`. The seed fixes assignment, not the subjects' or readers' responses. Run `python3 -B scripts/casm_fetch.py --verify` from the repository root for library structure and byte parity, a separate check.
