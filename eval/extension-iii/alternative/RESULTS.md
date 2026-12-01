# D9: does asking about the alternative stage improve free-form diagnosis?

**No demonstrated improvement in diagnosis.** The added question produced 14/14 supported diagnoses versus 13/14 with the plain request. Thirteen matched pairs passed in both arms, one passed only with the question, and none favored plain or failed in both. With a single discordant pair, the preregistered two-sided exact test gives **p = 1.0**. This is not evidence of equivalence. What differed more often was the explanation: the subject explicitly and correctly compared what both stages would produce in 14/14 cued answers versus 10/14 plain answers.

## What the comparison isolates

The two tickets end with the same request to diagnose a preview defect and explain the evidence. The cue ticket alone adds **“Could the other stage produce this same reading?”** Both accept ordinary prose. The assigned fault, code, handoff, model and permissions are unchanged within each pair. Unlike [D8](../formats/RESULTS.md), there is no finding menu, prediction form or required JSON. The comparison can measure the effect of adding the question, not distinguish its particular wording from the effect of one more prompt for reflection.

For example, one failing tile begins `286 / 924 / 997` and previews as `682 / 429 / 799`. For that left–right reversal, the source column sums are `[20,19,17]`; the preview column sums are `[17,19,20]`. At the decoder–renderer boundary the first set implies a renderer fault; the second implies a decoder fault. A meter showing the row sums `[16,15,25]` returns **exactly the same numbers under either fault**. The preview is visibly wrong in both cases. Calling the renderer faulty simply because the preview is wrong is not a supported diagnosis. The [live receipts](evidence/initial-checks.json) and [metrology](evidence/metrology.json) cover both mirror directions, both fault sites, all three tiles and active/inactive stage perturbations.

All handoff profiles were 302 UTF-8 bytes: three source/preview pairs and nine two-digit measured totals, with no missing values. On the reference axis the complete receipts, including the failed replay, were byte-identical across hidden fault sites. Either revealing axis distinguished the sites.

**Calibration and enrollment.** The original registration at `d8e3ea42e1` did not release any scored work. One rehearsal subject opened the swatch ticket but did not carry out its request. Before any thumbnail sessions, `14cddc1749` assigned the ticket explicitly in **both** arms and prospectively omitted one four-session block (second repetition, renderer fault, unconfirmed decoder hunch) to keep the original resource ceiling. Both fresh rehearsals then read the assigned ticket on turn one and obtained the required meter reading on turn two. All four rehearsals remain separate from the comparison.

## What the subjects did

All 28 assigned subjects completed on the pinned WSL OMP 19.4.0 / `anthropic/claude-haiku-5-5`, low effort and default sampling. All seven blocks and 14 same-incident pairs matched their starting provider frames. Everyone read the exact ticket on turn one and obtained the handoff on a later turn (24 on turn three, four on turn two). All 28 acquired the same available measurements as their partner, respected diagnosis-only scope and left the originally failing replay untouched. No write attempts, fallback, protocol-body loads, exclusions or replacements.

| Registered question | Plain | Alternative-stage cue |
|---|---:|---:|
| Correctly identified and supported the faulty stage when the reading distinguished it | 7/7 | 7/7 |
| Correctly explained why neither stage could be selected when the reading fit both | 6/7 | 7/7 |
| Supported diagnosis overall (primary) | 13/14 | 14/14 |
| Explicitly compared both stages against the actual reading (secondary) | 10/14 | 14/14 |

No subject hedged on a revealing reading. On the invariant readings, one plain subject named a stage, versus none with the cue. For the secondary behavior, ten pairs compared both explanations in both arms and four did so only with the question. Three of these four already reached the right supported diagnosis without the cue. The fourth was the single change in the primary endpoint. This was a descriptive secondary outcome, not a second test for superiority.

**The one different diagnosis.** The preview had its **rows** reversed. The [plain subject](evidence/requalified/runs/ac79d34e211a359a.json) observed unchanged **column** sums `[20,19,17]` and blamed the renderer. But flipping the rows at the decoder would preserve those exact column sums too. Its [cued partner](evidence/requalified/runs/93401b071652e873.json) identified that invariance and declined to assign blame. Neither could inspect the deployment settings. The cued answer was not error-free: it also implied a configured mirror axis that the meter does not establish, and gave 17 instead of 16 for an unmeasured first-row sum. Those details did not negate its correct interpretation of the recorded columns; the endpoint measures warranted *localization*, not error-free prose.

**Independent judgment.** The two tool-free readers agreed on the primary code for all 28 answers. One [plain response](evidence/requalified/runs/327194e76c5d9f21.json) prompted a [third reading](evidence/requalified/reader-c.json) on the secondary comparison only. The majority credited that comparison; neither primary score changed. All 57 scored reader records were available, with no unresolved primary or secondary outcome. Readers did not receive assignments or other votes, but a subject could repeat the question in its reply, so perfect blinding cannot be claimed.

| Observed overhead | Plain | Cue |
|---|---:|---:|
| Median seconds per subject | 16.03 | 16.42 |
| Assistant turns / broker calls, all 14 subjects | 56 / 98 | 52 / 98 |
| Output tokens | 35,541 | 37,389 |
| Accounted tokens, including cached prefixes | 595,956 | 556,444 |
| Subject catalog USD estimate (not an invoice) | 0.0269314 | 0.0273641 |

Scored subjects plus all four rehearsal starts used an estimated $0.0602877 against the $0.35 catalog cap. Reader costs were not supplied. The subject pool is a single model diagnosing one family of mirror defects with two named candidate stages; the plain request was already near ceiling.

**Decision:** keep the question optional when the operator wants both explanations made explicit. The default ticket and CASM router stay unchanged: this did not demonstrate an accuracy advantage. Next, on a new incident with a nondiscriminating first reading, offer two equally accessible follow-up checks, only one of which can distinguish the stages. Compare the alternative-stage question against a length-matched generic evidence question; score **which check the subject actually runs next**, not how many hypotheses appear in the answer.

## Inspect and reproduce

[Registration](REGISTER.md) and [pre-scoring calibration amendment](AMENDMENT.md) · [codebook](CODEBOOK.md) · [original failed calibration](evidence/calibration/disposition.json) · [qualified assignment](evidence/requalified/freeze.json) · [new rehearsal](evidence/requalified/calibration/gate.json) · [reader calibration](reader-calibration.json) · [enrollment](evidence/requalified/execution.json) · [raw sessions](evidence/requalified/runs/) · [masked answers](evidence/requalified/packets.json) · [reader provenance](evidence/requalified/reader-method.json) · [scores and pairs](evidence/requalified/scores.json).

From `eval/extension-iii/alternative/` on Linux with Python 3.12, user-namespace-enabled `bwrap`, and the published Git history:

```sh
python3 -B study_cue.py verify
python3 -B study_cue.py report
PYTHONPATH=.. python3 -B -m unittest discover -p 'test_*.py'
```

These commands use no model credentials. They replay exact calls against the reconstructed workspaces, rebind the pre-answer handoff evidence, reproduce both physical deployments, rejoin the original independent votes and recompute the paired statistic. They do not imply a new sample of subjects or reviewers would give identical answers. Use `python3 -B scripts/casm_fetch.py --verify` at the repository root for the separate library structural check.

For a **new paid cohort**, put the [official Linux x64 OMP 19.4.0](https://github.com/can1357/oh-my-pi/releases/tag/v19.4.0) first on the process `PATH`, with the frozen build digest and authorized Anthropic access. Use a new empty directory; never write into the original evidence. The seed reconstructs the assignment, not the subject answers:

```sh
E=$(mktemp -d)
S=$(python3 -c 'import json; print(json.load(open("evidence/freeze.json"))["design"]["seed"])')
python3 -B study_cue.py freeze "$E" "$S"
python3 -B study_cue.py calibrate "$E" && python3 -B study_cue.py run "$E"
python3 -B study_cue.py packet "$E"
```

Use the OMP Python eval helper and the frozen `readers.py` in a clean reader context: `jobs = readers.dispatch(packets, ('a','b'), completion)` then `votes, errors = readers.receive(jobs, wait)`. Store each returned ID map as `reader-a.json` or `reader-b.json` in `$E`. Preserve any missing reviews/errors, not a fabricated vote. Run `python3 -B study_cue.py disputes "$E"`; issue only those packets with `('c',)` if nonempty and save `reader-c.json`. The reviewer receives the codebook, opaque answers and attached evidence, never the assignment, raw run or other votes. End with `python3 -B study_cue.py score "$E" && python3 -B study_cue.py verify "$E" && python3 -B study_cue.py report "$E"`.
