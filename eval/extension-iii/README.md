# Extension III: paired engineering pilot

This is the comparison of the two published **two-tier CASM routers**, not CASM on/off and not a benchmark of unrestricted coding agents. Read [the registration](REGISTER.md) and [the results](RESULTS.md) together. The subject cannot call a shell, a worker, a second model or another agent. The three broker tools do execute real file reads, writes and named Python checks. No Tern/Carly or global OMP settings are changed.

### Unscored instrument history

- `evidence/calibration-initial/`: two process starts, exit 79, zero assistant messages. Registration exposed the three declared tools, but OMP's Anthropic adapter added `_goal` and prefixed wire names. The first guard refused dispatch. Its generic `provider_or_capture_failure` label is superseded by that observed instrument cause; these were not provider outages.
- `evidence/calibration/` (first instrument commit `c2be53c`): after filtering the outgoing schema to the three broker tools, both subjects passed the common α1 task. Inspection found unequal initial user-message envelopes. Neither trial entered the scored comparison.
- `evidence/pilot1/calibration/`: fixed the OMP launch cwd, leaving each real workspace private to its broker. The gate now compares hashes of the effective first user text, system wrapper with only the assigned CASM block/transport billing header normalized, and tool schemas, as well as the project input hashes and actual model/effort. Only this calibration released the scored queue. No treatment content was edited.

## Inspect without provider access

From this directory, on Linux with Python 3.12, Git and user-namespace-enabled `bwrap`:

```sh
E=evidence/pilot1
python3 -B pilot.py verify "$E"    # rerun the blind scorers and compare the published scores
python3 -B replay.py "$E"          # reconstruct workspaces; rerun every observed check/terminal oracle
python3 -B report.py "$E"          # pair/accounting and usage tables
(cd ../.. && python3 scripts/casm_fetch.py --verify)
```

The source fixtures are `fixtures_build.py` and `fixtures_review.py`: prompts, complete input file contents, trusted named checks, terminal oracles and card-specific rubrics. `evidence/pilot1/freeze.json` binds their bytes, protocol arm manifests, schedule, scorer, tool bridge, runtime and settings. `arms.json` lists every subject-visible catalog file's SHA-256 and immutable Git revision. For example, `git show fc14fe1:casm-router-preset.txt` reconstructs the baseline router; `git show 95e170e:protocols/sigma2-systematic-root-cause-debugging.md` reconstructs one extension-only body. Git history must include both revisions. `isolation.json` records which arm could read that body, refusal of traversal/catalog writes, and the disconnected, read-only check sandbox.

`runs/<id>.json` includes initial workspace/task hashes, actual assistant model and usage per turn, emitted text/tool calls, transport settings, broker action order, read/write hashes, check output/exit status, final files and independent terminal receipts. Exact successful read bytes can be reconstructed by replay; directory listings do not count as body loads. No private reasoning or authentication material is part of this evidence. The schedule and trial IDs reveal conditions: **do not give them to a blind assessor**. The assessor needs only `blind-audit.json`, `blind-legacy.json`, the card wording and frozen criteria. Scores join conditions only after judgments are sealed. Provider token totals include repeated cached prefixes; catalog dollars are not a subscription invoice.

## Run a new replication

Use the same WSL OMP 19.4.0 build, a configured primary Anthropic account with the pinned models and sufficient quota, and a new output directory. The authenticated CLI remains on the host; authorizing it is not the same as exposing credentials to the subject. `--offline` prevents OMP setup/update traffic, not the explicitly requested provider inference. This costs real provider usage. Do not direct new runs at the original evidence.

```sh
E=$(mktemp -d)
python3 -B pilot.py freeze "$E"
python3 -B pilot.py calibrate "$E"   # both arms must pass or STOP
python3 -B pilot.py run "$E"         # 28 assigned subject starts, never overwrite
python3 -B pilot.py blind "$E"
python3 -B adjudicate.py "$E"        # independent no-tools Sonnet assessor; seals before unblinding
python3 -B pilot.py score "$E"
python3 -B pilot.py verify "$E"
python3 -B replay.py "$E"
python3 -B report.py "$E"
```

For an exact comparison first compare the new freeze's `runtime`, `files`, `cards`, `armsSha256` and `scheduleSha256` to `evidence/pilot1/freeze.json`. Do not pool another build or model. `trial.yml` is a per-command overlay only. Host availability, provider nondeterminism and prompt-prefix caching mean a new run will not reproduce numeric scores exactly. `verify` and `replay` are the deterministic reproductions of the recorded observations.

## Corrections and separately identified validations

The scored originals are sealed at `b6261721dd`. [M2](MEASUREMENT.md) remeasures a consumer-name scoring defect; [D1](DIAGNOSTIC.md) validates a debugging-route candidate without touching the distributed router. Replay these records offline:

```sh
python3 -B remeasure.py verify evidence/pilot1 evidence/measurement-m2
python3 -B diagnose.py verify evidence/diagnostic-d1
```

For a new, separately labeled repetition after primary scoring, `python3 -B remeasure.py run "$E" "$(mktemp -d)"` makes one independent grader call; `python3 -B diagnose.py run "$(mktemp -d)"` makes four new subject calls. The original 38-start allocation is closed. Neither `run` command is needed to verify the shipped results.

## D2: held-out routing specificity

The [follow-up study](specificity/RESULTS.md) compares the **same D1 cue** with the shipped router on new incidents under different write permissions, plus fast-path edits and a known-suspect control. It has a separate [registration](specificity/REGISTER.md), allocation and data set. Two tools issued in one assistant turn cannot earn credit for a result-dependent decision. Replay from this directory with `python3 -B specificity/study.py verify` and `python3 -B specificity/report.py`; neither command contacts a model.

## D3: runtime observation and the next action

The [audio-clock study](observation/RESULTS.md) holds the shipped router fixed. Identical source and symptoms admit two runtime causes. Subjects receive either a discriminating midpoint reading or the same reading with that cell masked. The [registered endpoint](observation/REGISTER.md) is the immediately following tool action, not the eventual patch or a statement of intent. Replay with `python3 -B observation/experiment.py verify`; tabulate the results with `python3 -B observation/report.py`.

## D4: optional evidence seeking on a fresh defect

The [booklet study](optional/RESULTS.md) asks for a repair without prescribing an investigation. The journal and two alternative inspections are visible in the normal check list. Its [registration](optional/REGISTER.md) separates voluntary acquisition, use of the returned reading on the next action, and a verified repair. Replay with `python3 -B optional/optional_study.py verify`; tabulate with `python3 -B optional/report.py`.

## D5: changing what an entire optional diagnostic batch reveals

The [floorplan study](batch/RESULTS.md) makes all three optional diagnostics informative or masks all the data that distinguish the two faults. Its [preregistered endpoint](batch/REGISTER.md) is the action on the next assistant turn. Same-world pairs compare decisions under randomized disclosure; the independent repair check is a separate outcome. Replay with `python3 -B batch/run_study.py verify` and tabulate with `python3 -B batch/report.py`.

## D6: the same amount of telemetry, different diagnostic information

The [lighting-console study](information/RESULTS.md) compares two fully populated meter panels on the same failing cues. Both show the complete symptom. Only one panel measures lanes that distinguish the faulty adapter. The [registration](information/REGISTER.md) fixes the truth and detail checks, randomized pairs, and immediate next-action endpoint before inference. Replay with `python3 -B information/experiment.py verify` and tabulate with `python3 -B information/report.py`.

## D7: fault identification versus warranted uncertainty

The [diagnosis-only plotting study](diagnosis/RESULTS.md) asks for an incident finding rather than a fix. Two runtime configurations collapse the same strokes; on-grid handoffs fit both, while off-grid handoffs distinguish them. The [registration](diagnosis/REGISTER.md) separates the declared finding from a trace-backed observation and two counterfactual predictions. Replay with `python3 -B diagnosis/study_d7.py verify`; tabulate with `python3 -B diagnosis/report.py`.

## D8: plain diagnosis request versus structured prediction form

The [packing-slip study](formats/RESULTS.md) crosses both request formats with fault-revealing or nonlocalizing handoffs on the same failing kits. The [common rubric](formats/CODEBOOK.md) gives prose and structured answers the same standard of evidence. See the [preregistered comparison](formats/REGISTER.md); replay with `python3 -B formats/study.py verify` and tabulate with `python3 -B formats/report.py`.

## D9: asking about the alternative stage in free-form prose

The [thumbnail study](alternative/RESULTS.md) adds one question to a plain diagnosis ticket: “Could the other stage produce this same reading?” Both groups see the same failing images and can measure the decoder–renderer boundary. The [registration](alternative/REGISTER.md) separates a supported diagnosis from explicit comparison of the two explanations, and checks that the cue does not discourage attribution on revealing readings. Replay with `python3 -B alternative/study_cue.py verify`; tabulate with `python3 -B alternative/study_cue.py report`.
