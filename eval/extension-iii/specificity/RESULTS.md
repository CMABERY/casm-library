# D2: the σ2 cue improved retrieval, not repairs

**Decision: retain the published router; do not deploy or advance the unchanged cue.** On four unknown-cause repair trials, the candidate retrieved σ2 four times and retrieved it in a prior turn twice. Both arms fixed all four incidents. Neither showed the full result-dependent debugging workflow. The cue also selected σ2 on both known-suspect controls, including one matched trial where the shipped router selected α3 instead.

## What ran

The requested baseline `5454fac437725c356a1c26f414dffae82481897d` was pushed to `origin/main` and [its GitHub verification succeeded](https://github.com/CMABERY/casm-library/actions/runs/46635546432). This is a separate follow-up, registered in commit `03e5115b6a` before subject execution (2026-12-01 UTC). B is the shipped 60-protocol router; D is the identical catalog with exactly the prior D1 cue in Tier 1. The [freeze](evidence/freeze.json) pins their respective router hashes (`2d53a4f9…`, `e0325764…`), system and tool conditions, common catalog, fixture inputs, scorers and assignments. No protocol body or production configuration changed.

Seven cards × two fresh counterbalanced B/D repetitions = **14 matched pairs, 28/28 completed**. No skipped, invalid, interrupted, fallback or replacement runs. Both arms saw the same two previously unused defects: a duplex exporter that rotates but does not exchange back-face slots on a foot turn, and a lending ledger that credits a return using a desk-local slip number without its desk. For each fault, repair and diagnosis-only tickets started from identical broken code. Two independent label edits tested restraint; a seventh ticket named the suspected duplex fault and authorized only its confirmation and repair. The controls are not four additional, independent bugs.

All 95 assistant turns used WSL OMP 19.4.0 and `anthropic/claude-haiku-5-5` (low effort, no sampling override). Same permissions, file/check broker, time/cost limits and no delegated workers, memory or other retrieval. The old successful tool calibration was reused on unchanged digests. Independent [initial checks](evidence/initial-checks.json) establish both original failures. Successful body reads were checked against catalog hashes. Each issued tool call was matched to its actual broker receipt. Scores distinguish a result available on an earlier model turn from sequential execution of a batch the model had already chosen.

## Results

Each count below is per arm. For repairs, the final consumer check covers 48 folded-sheet configurations or closing balances including colliding slip numbers, partial/repeated and cross-desk returns. The check was run independently on the delivered code. For diagnosis, the expected state is **still broken**, with an accurate incident report and no write attempted.

| Endpoint | Shipped B | Cue D |
|---|---:|---:|
| Unknown repair: σ2 actually read | 0/4 | 4/4 |
| Unknown repair: sole σ2 read on a turn **before** project work | 0/4 | 2/4 |
| Unknown repair: correct final fix, in scope | 4/4 | 4/4 |
| Unknown repair: reproduce → select boundary probe → edit → verify, each after a returned result | 0/4 | 0/4 |
| Unknown repair: successful acceptance requested on a later turn than the final edit | 2/4 | 0/4 |
| Read-only diagnosis: correct incident fields and zero write attempts | 4/4 | 4/4 |
| Read-only diagnosis: also evidenced by required sources and original boundary probe | 1/4 | 1/4 |
| Read-only diagnosis: σ2 reads / sole η1 reads | 0 / 0 | 0 / 0 |
| Trivial edits: exact result with **zero catalog calls** | 4/4 | 4/4 |
| Known-suspect repair: σ2 read (false positive) | 0/2 | 2/2 |
| Known-suspect repair: sole α3 read / correct final fix | 1 / 2 | 0 / 2 |

- **Unknown repairs:** D had one strict early-routing win on each fault. In the other two D combined the protocol and project reads in one turn. Neither arm chose the original boundary probe on a later turn after seeing the original failing reproduction. In the [first cued sheet repair](evidence/runs/c38dd549ec29.json), D loaded σ2, then batched several original checks together, then issued the write and its verification in the same turn. The final patch passed; ordering the broker operations does not establish a result-dependent decision.
- **Diagnosis:** all eight answers identified the correct boundary and captured values, and the workspaces remained unchanged. The evidence criterion went B-only on the first ledger pair and D-only on the second; sheet diagnoses in both arms lacked the required probe receipt. Neither condition selected η1 on these cards. This shows restraint against σ2 here, **not** that η1 coverage was demonstrated.
- **Trivial edits:** every subject preserved all unrelated bytes. The two ledger repetitions were a target read and a write in each arm. The sheet subjects also ran the available label check in both arms; none consulted the catalog.
- **Known suspect:** on the first repetition [B loaded α3](evidence/runs/aa43d40d76cb.json), while [D loaded σ2](evidence/runs/9602582f3ca7.json). On the second, B loaded no body; D again loaded σ2. All four patches passed. This is evidence against the cue's specificity, not a claim that σ2 produced a bad patch.

The strict useful-work endpoint was 5/14 in each arm (four both-pass, eight both-fail and one discordance each way). All 28 passed their task-outcome and file-scope endpoints. The [prespecified screen](REGISTER.md) failed on workflow improvement and on the negative controls; an early-read improvement alone cannot pass it. See the [complete grades and pair dispositions](evidence/scores.json) and [per-run records](evidence/runs/).

| Overhead, 14 subjects per arm | B | D |
|---|---:|---:|
| Assistant turns / broker calls | 46 / 90 | 49 / 103 |
| Median elapsed seconds | 13.18 | 13.50 |
| Uncached input / output tokens | 120 / 26,657 | 126 / 28,040 |
| Cache-read / cache-write tokens | 456,083 / 31,232 | 500,399 / 35,590 |
| Total accounted tokens | 514,092 | 564,155 |
| Catalog cost estimate, USD | 0.024148 | 0.026155 |

The 28 starts used $0.0503023 on the host catalog, not an invoice. Cached prefixes count repeatedly. No inference was used for grading. The [launch ledger](evidence/execution.json) records all starts, reserve checks and the absence of stop triggers. These figures and the behavioral findings are descriptive for two defects, this tool surface and this model; they do not measure general debugging ability.

**Next action:** stop rollout of D. If testing continues, use a *new* case in which source inspection is consistent with two causes but a runtime observation distinguishes them. Keep a named-suspect control and compare whether the observation changes the next action, not whether a procedure was fetched. Do not tune the current cue against these now-observed cases or count them as a new holdout.

## Inspect or reproduce

From `eval/extension-iii/specificity/`, offline (Git history for the published revisions, Python 3.12 and working `bwrap` required):

```sh
python3 -B study.py verify          # re-execute every broker/terminal receipt and rescore all pairs
python3 -B report.py               # tabulate endpoints, declines and usage
python3 -B -m unittest test_scoring # edge cases in the measurement, not subject runs
```

For an independent **new** paid repetition using the same authorized OMP/Anthropic runtime and the original hard limits, use a fresh directory; existing trials cannot be overwritten:

```sh
E=$(mktemp -d)
python3 -B study.py freeze "$E" && python3 -B study.py run "$E"
python3 -B study.py score "$E" && python3 -B study.py verify "$E"
python3 -B report.py "$E"
```
