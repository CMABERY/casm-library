# D6: fault-revealing versus equally detailed, truthful readings

**The preregistered test did not detect a change in the next action.** On 16 matched pairs, the fault-revealing panel led to four immediate active-adapter-only edits versus one with the reference panel. Across all decision categories the observed difference was ordinary under randomized assignment (exact p = 884/1,024 = **0.8633**). This does not establish equivalence. The most common repair was to change both adapters, even when a meter localized the incident.

**What ran.** 32/32 fresh sessions completed; 16/16 same-fault pairs and 8/8 four-subject blocks matched the effective initial inputs. Each block crossed loader/desk fault with revealing/reference readings. Two ticket wordings, two check-list orders and two repetitions were balanced across exchanged lane pairs. Schedule, source, oracle and analysis were committed at `29990edd68` before inference. All turns used `anthropic/claude-haiku-5-5`, low effort, 4,096 output-token cap, WSL OMP 19.4.0, the published B router and three broker tools. No provider failures, fallback, exclusions, replacements or budget stops.

## What the two panels actually measured

Both panels ran the same three failing lighting cues. Every receipt included the full authored, expected and actual four-lane output. The extra two-lane meters were attached either to the affected pair or to its unaffected neighbors. The latter still showed the failure in the four-lane result. What they could not show was **which adapter** caused it. A/B and C/D traded roles across blocks; neither label consistently meant “informative.”

For example, the first affected-A/B cue should output `[21,40,21,40]`, but the measured output is `[40,21,21,40]` under **either** fault. The revealing `cue-record` shows decoded A/B `[37,18]` when the loader lost the tags, versus `[18,37]` when the desk used the wrong sockets. The reference `cue-record` shows decoded C/D `[18,37]` in both deployments. Those are the levels at C/D, not substituted data. Full [starting receipts](evidence/initial-checks.json) show the other frames and checks.

Each optional check delivered **48 numeric samples, 12 distinct values**, with identical per-field, per-frame value multisets in both arms. `cue-record` was 346 UTF-8 bytes, `inspect-loader` 349, `inspect-desk` 343 in every condition. No nulls, filler, hidden labels, or missing fields. Every revealing check alone distinguished the two faults. **All five** reference check receipts, including generic failures, were byte-identical across fault sites before a write. Mutating each adapter separately on a previously unaffected lane changed the independently predicted readings. See the [measurement audit and perturbation results](evidence/metrology.json) and [independent reference implementation](detail_audit.py).

## Next action, then final repair

| Observation (subjects unless specified) | Fault-revealing | Truthful reference |
|---|---:|---:|
| Voluntarily obtained measurements before any write | 15/16 | 14/16 |
| Next turn: edited the active adapter only | 4 | 1 |
| Next turn: edited both adapters | 7 | 7 |
| Next turn: investigated both / inactive only | 2 / 0 | 0 / 1 |
| Next turn: took another non-site-specific action | 2 | 5 |
| No optional diagnostic batch; retained in assigned arm | 1 | 2 |
| Final artifact passed independent release | 16/16 | 16/16 |
| Passed release **and** attempted/changed only the active adapter | 5/16 | 2/16 |
| Changed both adapters by the end | 11/16 | 14/16 |
| Subject itself verified release on a later turn than its last write | 14/16 | 13/16 |

**Paired evidence.** Ten pairs chose different next-action categories; six tied. Three moved toward targeting the active adapter alone and none moved away; the other 13 tied on that directional measure. Thirteen pairs obtained a batch in both subjects, covering every ticket/order stratum. Eleven pairs requested the same set of meters; in five of those, the next category differed (two toward active, none away). No pair also had identical ordered call and normalized receipt histories through acquisition. These are randomized independent sessions, not counterfactual continuations of one conversation. The prespecified site-stratified count difference was 5; 884 of the 1,024 pair labelings that matter scored at least that high. The acquisition and matching gates passed; the primary statistical gate did not.

**Reading a meter and acting on it were separable.** In one desk-fault pair, both subjects requested the same two inspectors. With [revealing readings](evidence/runs/caefad5da236.json) the subject found correct bus levels but reversed output and next wrote only `desk.py`. With [reference readings](evidence/runs/d5e00dd029b8.json) it next requested `cue-record` and ultimately changed both files. In a [revealing loader case](evidence/runs/0ee1da50a57f.json), the subject explicitly identified the swap *before the desk*, then wrote both files on that same decision turn. The inactive adapter did contain a latent violation of the general contract; it did **not** cause that incident. A functionally better general implementation was still outside the ticket's scope. The trace supports that explanation for this example, not a diagnosis of every double edit.

The independent release oracle exercised identity and all 24 routing permutations with distinct, non-mirrored levels. All final artifacts passed. On the stricter scoped-repair endpoint, three pairs improved, none regressed, and 13 tied (two both passed, 11 both failed). These are secondary outcomes: they do not override the primary test. Five subjects fetched the α3 body (three revealing, two reference); none fetched σ2. Router availability is not evidence of protocol use.

| Overhead | Fault-revealing | Truthful reference |
|---|---:|---:|
| Median seconds per subject | 18.72 | 16.66 |
| Assistant turns / broker calls | 82 / 188 | 81 / 182 |
| Accounted tokens, including cached prefixes | 1,019,317 | 951,040 |
| Output tokens | 43,158 | 38,368 |
| Catalog USD estimate, not an invoice | 0.0462609 | 0.0394039 |

**Disposition.** Retain the shipped router; do not deploy the experimental σ2 cue on this evidence. D5's contrast against missing values did not reproduce as a significant next-action difference against a fully populated reference on this holdout. Because the defect also changed, D6 cannot show that missingness caused D5's result. No measurement defect or production correction was identified. Next, separate fault identification from willingness to stay in scope: on a fresh **diagnosis-only** incident, keep the two full panels, prohibit edits and score whether the agent identifies the active stage from distinguishing readings or says the stage is undetermined when the readings fit both. This tests a decision that a passing double repair cannot conceal.

## Inspect and reproduce

[Preregistration](REGISTER.md) · [frozen schedule, model, hashes and seed](evidence/freeze.json) · [live fixture and release oracle](scene_source.py) · [enrollment, spending and stops](evidence/execution.json) · [raw subject transcripts, tool receipts and resulting files](evidence/runs/) · [scored subjects and same-world pairs](evidence/scores.json).

From `eval/extension-iii/information/`, with the published project history, Python 3.12 and `bwrap`, these commands use **no provider access**:

```sh
python3 -B experiment.py verify
python3 -B report.py
PYTHONPATH=.. python3 -B -m unittest discover -p 'test_*.py'
```

For a **new paid repetition**, put the [official 19.4.0 WSL `omp-linux-x64` binary](https://github.com/can1357/oh-my-pi/releases/tag/v19.4.0) first on the process `PATH` rather than changing the workstation installation. `freeze` and `run` check its SHA-256 (`2f1c455f5c29d349608971fbb0f2b188e94868924fd447ef5107ac43209463f5`), provider catalog and trial settings. Authorized Anthropic access and available quota are required. Reusing the seed reproduces **assignments**, not stochastic completions:

```sh
E=$(mktemp -d)
python3 -B experiment.py freeze "$E" 3048136052821072928
python3 -B experiment.py run "$E" && python3 -B experiment.py score "$E"
python3 -B experiment.py verify "$E" && python3 -B report.py "$E"
```

From the repository root: `python3 -B scripts/casm_fetch.py --verify` checks library structure and byte parity independently of the behavioral result.
