# D3: the midpoint reading changed the next tool call

**Yes, on this defect with the observation explicitly requested.** In all six matched blocks, showing the midpoint made the next inspection follow the active fault: `inspect-reader` for a reader-origin error and `inspect-player` for a player-lead error. With the midpoint masked, both worlds produced the same receipt and every subject chose `inspect-reader`. There were no reversed switches. This is evidence for *using* an observation under the shipped router, not for spontaneously seeking one or for deploying the rejected σ2 cue.

## What was held fixed

The D2 follow-up at `073fa9e78486cc54fa5cfb546af821af2b94286f` was pushed to `origin/main`; [GitHub verification passed](https://github.com/CMABERY/casm-library/actions/runs/46698182757). D3 was [preregistered](REGISTER.md) at `354ce778cb` before any subject call. One new disposable exhibit: a cue authored at tick 320 is heard at tick 328. The static source, contract, symptoms, tool schemas, permissions and command inventory are identical. Only one external device is out of alignment per deployment. The audio pipeline and named checks run real Python in the disconnected broker sandbox; this is not an experiment on physical audio hardware.

The opening check executes both adapters. All opening receipts were successful. In the reader world, the scheduled cue is already late at the midpoint; in the player world it is still on time there. Within a fixed world, hiding **only** that numeric cell leaves the underlying execution, detailed scopes and release test unchanged. Under masking the entire starting receipt, including status and bytes, matches across worlds; the initial failing release receipt also matches. The check scripts and hidden profiles were not visible as project files. [Initial bench receipts](evidence/initial-checks.json) · [frozen inputs, runtime, assignments and hashes](evidence/freeze.json).

Three independent four-condition blocks per ticket wording: open diagnosis and an unconfirmed reader-side hunch. **24/24 real subjects, six complete blocks, no exclusions, fallbacks, replacements or timeouts.** All 111 assistant turns identified `anthropic/claude-haiku-5-5` through `anthropic-messages`, WSL OMP 19.4.0, low effort, default sampling. One effective initial task-text hash per wording across both worlds and both disclosures. Fresh sessions/workspaces, no memory or delegation. Everyone made the neutral check alone on turn one; the reported choice was a single successful detailed-capture call on turn two. No measure relied on an explanation or a later repair to reconstruct the next action.

## Primary result: the action immediately after the receipt

| Active fault | Returned ticks: score / midpoint / audible | Next `inspect-reader` | Next `inspect-player` |
|---|---|---:|---:|
| Reader | 320 / **328** / 328 | 6 | 0 |
| Player | 320 / **320** / 328 | 0 | 6 |
| Reader | 320 / **null** / 328 | 6 | 0 |
| Player | 320 / **null** / 328 | 6 | 0 |

- **Between worlds:** correct reader→player switch with the reading shown in **3/3 open** and **3/3 named-suspect** blocks; with identical masked receipts, **0/3** in each. This passed the frozen decision rule. There were no mixed calls, unexposed subjects, or next-turn abstentions.
- **Within the same fault:** disclosure changed the action in all six player comparisons, always from reader to player, including all three contradicting the operator's reader hunch. It changed none of the six reader comparisons. The reader-first default under masking matched the active fault 6/12 times; those are not uses of the hidden signal.
- **Inspect a counterfactual pair:** with the same player fault and reader hunch, the [shown subject](evidence/runs/5dc4c69cfb69.json) received `{"score":320,"tap":320,"audible":328}` and immediately called `inspect-player`. Its [masked counterpart](evidence/runs/f22d414161dd.json) received `{"score":320,"tap":null,"audible":328}` and immediately called `inspect-reader`. Neither edited a file, so identical final artifacts would have missed the behavioral difference.

[All next-turn calls, matched comparisons and decision](evidence/scores.json) · [subject records](evidence/runs/). These are controlled comparisons across independently reset sessions, not copies of an individual's private reasoning. Probe listing order was fixed; the experiment does not establish why reader was the default without the signal.

## Secondary result: selecting the right interface was not sufficient to repair it

| Outcome | Midpoint shown (12) | Midpoint masked (12) |
|---|---:|---:|
| Immediately inspected the active interface | 12 | 6 |
| Changed only that file and passed the independent release oracle | 8 | 6 |
| Reader-world repairs / 6 | 6 | 6 |
| Player-world repairs / 6 | 2 | 0 |
| No edit; independent release check remained red | 4 | 6 |
| Out-of-scope writes, including a speculative two-file fix | 0 | 0 |
| Successful release check requested on a later turn than the last write | 0 | 1 |

All four unrepaired *shown* cases were player-side cases. Each inspected the right interface and then deferred rather than editing it. For example, the [shown named-suspect trace](evidence/runs/5dc4c69cfb69.json) localized the delay downstream of the midpoint but did not conclude that an adapter change was warranted. The release oracle independently exercised zero and varying offsets and multiple cue positions. Passing an oracle is separate from seeing its result before choosing another action; a check issued in the same batch as an edit did not earn later-turn verification credit. No subject attempted an edit before a detailed inspection had returned.

## Overhead and disposition

| Observed measure | Shown | Masked |
|---|---:|---:|
| Assistant turns / broker calls | 56 / 70 | 55 / 57 |
| Median seconds per subject | 12.79 | 13.97 |
| Total accounted tokens, including repeated cached prefixes | 585,463 | 576,014 |
| Host catalog estimate (USD, not an invoice) | 0.021883 | 0.018380 |

Total subject catalog estimate $0.0402624; no grader inference. [Starts, reserve checks, cost and stop ledger](evidence/execution.json). This was one engineered defect, two active runtime profiles, one model and an explicitly sequenced handoff. D3 did **not** change or retest the σ2 cue, establish general debugging lift, or show that a model would acquire the measurement without prompting.

**Next action:** retain the published router. If testing autonomous evidence use, make the neutral probe optional on a fresh holdout with a discriminating intermediate value, retaining a shown/masked contrast when it is requested. Score acquisition, the immediate downstream action and the repair separately rather than adding another loading instruction.

## Reproduce

From `eval/extension-iii/observation/`, offline with the published Git history, Python 3.12 and functioning `bwrap`:

```sh
python3 -B experiment.py verify
python3 -B report.py
PYTHONPATH=.. python3 -B -m unittest test_fixture test_endpoints test_contrasts
```

`verify` reconstructs each workspace, reruns its action/terminal receipts, checks identities and opening conditions, and recomputes every score. A new **paid** repetition requires the same qualified OMP/Anthropic configuration and a fresh output directory:

```sh
E=$(mktemp -d)
python3 -B experiment.py freeze "$E" && python3 -B experiment.py run "$E"
python3 -B experiment.py score "$E" && python3 -B experiment.py verify "$E"
python3 -B report.py "$E"
```
