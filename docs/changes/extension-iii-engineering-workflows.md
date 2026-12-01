# CASM Extension III Change Ledger — Agentic Engineering Workflows (`π`–`υ`)

- **Date:** 2026-11-30
- **Library version:** `CASM Library v1.0 (45 Protocols)` → `CASM Library v1.1 (60 Protocols)`
- **Scope:** Adds 5 orthogonal families (`π`, `ρ`, `σ`, `τ`, `υ`; 15 protocols) to `protocols/`, `manifest.json`, `casm-router-preset.txt`, `scripts/casm_fetch.py`, `.github/workflows/verify.yml`, `README.md`, and the synchronized local Antigravity skill (`~/.agents/skills/casm/`).
- **Status:** **Structurally verified (60/60, including the 45/45 historical baseline).** The first [behavioral pilot](../../eval/extension-iii/RESULTS.md) completed 14 matched pairs. Corrected useful completions were 8/14 in both arms; the engineering subjects did not naturally load any Extension III body. Structural parity and body availability are not evidence of behavioral lift.

---

## Provenance (Untouched Source Inputs)

All source archives and reference files remained read-only and unmodified on disk:

| Source Input | Role in Adaptation | Observed SHA-256 |
| --- | --- | --- |
| `Superpowers-6.4.2-v2.zip` | Source workflow methodology (14 substantive skills mapped to `π1`–`υ2`; coercive `using-superpowers` omitted) | `5f205f3abc9cc72a50e34ebdb26bb663f1f737ed13db8663e51d76f24c918e38` |
| `agentic-ai-prompting-guide.md` | Control-system framing (prompt vs. state vs. tool vs. runtime vs. eval; revision freshness; honest unresolved outcomes) | `8f4a1bcccd7fd8e11861dc46b8694a1d94f80918af3edc980244dd1581074712` |
| `prompter.zip` (v2.2 `system-prompt.txt`) | Prompting-as-intent discipline, layer assignment, non-fabricated tests/domains | `d0fb530f7d7ed31825f4901c3e99835beb04f4b1e0cd07d0997a77158e3798ca` |

---

## Non-Combative Integration Principles ("Our Spin")

To keep Extension III consistent and non-combative toward CASM's existing internals (`α`–`ο`, router rules, verifier, and host harnesses):

1. **Zero mutation to `α`–`ο` baseline:** All 45 existing protocol files (`alpha1` through `omicron3`) and the parent v1.0 monolith (`casm-library-v1.0-45-preset.txt`) remain byte-for-byte untouched.
2. **Coercive meta-triggers dropped:** Superpowers' `using-superpowers` ("1% chance → MUST invoke before any response"), "Iron Law" / "violating the letter" slogans, mandatory skill announcements ("I'm using the X skill"), and forced multi-skill chaining are removed. CASM's existing **Rule 1 (Low-Stakes Fast-Path First)** and **Rule 2 (Single Primary Modifier)** continue to govern invocation.
3. **Explicit authorization separation:** `manifest.json` distinguishes `"track": "analytical"` (`α`–`ο`) from `"track": "workflow"` (`π`–`υ`). Planning, review-dispatch, diagnostic, and meta-engineering workflows (`π1`, `π2`, `τ1`, `υ1`, `υ2`, `υ3`) remain non-mutating unless execution is separately authorized; execution workflows (`π3`, `ρ1`–`ρ3`, `σ1`–`σ2`, `τ2`–`τ3`) operate strictly within explicit workspace authorization and host boundaries.
4. **Explicit ledgers, zero ambient memory:** Rulings, baselines, and evidence belong in reviewable workspace files, ledgers, or commit trails—never ambient cross-session memory.
5. **Close-choice boundaries:** Nine new disambiguation rows in `casm-router-preset.txt` and `close-choices.md` draw clean boundaries between overlapping `π`–`υ` workflows and existing `α`–`ο` analytical modifiers (`π1` vs. `ζ1`/`ζ2`/`ε3`, `π2` vs. `ζ3`, `ρ1`–`ρ3` vs. `ν1`, `σ1` vs. `λ3`/`γ1`, `σ2` vs. `α3`/`η1`/`μ2`, `σ3` vs. `α1`/`ι1`/`θ3`, `τ1`/`τ2` vs. `ι3`, `υ1` vs. `η3`/`λ2`, `υ2`/`υ3` vs. `κ3`).
6. **Two-tier token discipline:** Each `π`–`υ` protocol distills multi-kilobyte source prose into ~1,860–2,330 bytes (1,997 B average across `π`–`υ`; 1,718 B average across all 60 protocols), preserving low-overhead on-demand loading.

---

## Source-to-Protocol Mapping & Hashes

| Code | ASCII | Title | Source Skill / Synthesis Basis | Bytes | Lines | SHA-256 |
| --- | --- | --- | --- | ---: | ---: | --- |
| `π1` | `pi1` | Design Scoping | `brainstorming` | 2,031 | 40 | `c22820c93298...` *(see `manifest.json`)* |
| `π2` | `pi2` | Implementation Plan | `writing-plans` | 1,903 | 38 | `0d84072714ff...` |
| `π3` | `pi3` | Workspace Isolation | `using-git-worktrees` | 1,862 | 37 | `f28f9f838ba5...` |
| `ρ1` | `rho1` | Inline Plan Execution | `executing-plans` | 1,983 | 38 | `e32e1f49a6ab...` |
| `ρ2` | `rho2` | Subagent-Driven Execution | `subagent-driven-development` | 2,033 | 39 | `0541b27171f6...` |
| `ρ3` | `rho3` | Parallel Domain Dispatch | `dispatching-parallel-agents` | 1,914 | 38 | `2b85d4399500...` |
| `σ1` | `sigma1` | Test-First Implementation | `test-driven-development` + prompting guide | 1,918 | 38 | `ebaf0a0c33e9...` |
| `σ2` | `sigma2` | Systematic Root-Cause Debugging | `systematic-debugging` | 1,894 | 37 | `527697c891d7...` |
| `σ3` | `sigma3` | Completion Verification Gate | `verification-before-completion` + prompting guide | 1,932 | 39 | `1bfc298f810f...` |
| `τ1` | `tau1` | Independent Review Dispatch | `requesting-code-review` | 1,930 | 39 | `d9be6092ee87...` |
| `τ2` | `tau2` | Evidence-Based Review Intake | `receiving-code-review` | 2,068 | 40 | `0ff616068886...` |
| `τ3` | `tau3` | Branch Integration & Closeout | `finishing-a-development-branch` | 2,042 | 40 | `754a6da56d9f...` |
| `υ1` | `upsilon1` | Session & Trajectory Diagnostics | `diagnosing-superpowers` (harness-neutral) | 1,950 | 40 | `8cd20ebec5bc...` |
| `υ2` | `upsilon2` | Protocol & Skill Authoring | `writing-skills` + `prompter` v2.2 + CASM `ι1` ledger | 2,158 | 41 | `c08e294936c3...` |
| `υ3` | `upsilon3` | Control-Layer Allocation | `agentic-ai-prompting-guide.md` + `prompter` v2.2 (replaces coercive `using-superpowers`) | 2,333 | 44 | `881a7f6900f5...` |

Full 64-character SHA-256 digests are authoritative in [manifest.json](../../manifest.json).

---

## Verification & Open Work

### Verified on 2026-11-30
- `python3 scripts/casm_fetch.py --verify` → `OK: 60/60 protocols byte-verified across manifest, casm-library/protocols, router, skill copy, and v1.0 monolith (45/45 baseline).`
- Lookup, `--list` (60), `--list --track analytical` (45), `--list --track workflow` (15), `--search`, and Greek/ASCII/filename identity checks passed for both `α`–`ο` and `π`–`υ`.
- All 45 `α`–`ο` protocol hashes match the pre-change baseline identically.

### Behavioral pilot — 2026-12-01
- [Preregistration](../../eval/extension-iii/REGISTER.md), [results and corrections](../../eval/extension-iii/RESULTS.md), [evidence and reproduction commands](../../eval/extension-iii/README.md). Compared the published 45- and 60-protocol two-tier routers on WSL OMP 19.4.0 with the same `anthropic/claude-haiku-5-5` model. All 28 scored runs completed.
- Targeted π1, ρ1, σ2, τ2 and υ3, plus a trivial edit and the established ι1 handbook control. Corrected result: one B win, one B loss and twelve ties. The simple edit stayed on the fast path in both arms. The four handbook answers preserved the correct scoped verdict, but none loaded ι1: no replication of the historical protocol-conformance claim.
- None of ten B engineering runs read a Tier-2 body. A separate four-run σ2 cue diagnostic improved actual reads (0/2 to 2/2) but not the final repair outcome; only one cue trial loaded it before project work. Retain the published router and bodies, not the experimental cue.

### Held-out σ2 cue follow-up — 2026-12-01
- The [registered specificity study](../../eval/extension-iii/specificity/RESULTS.md) completed 14 further matched pairs on two unseen faults with repair, read-only and trivial requests, plus a known-suspect control. The unchanged cue raised σ2 reads on unknown-cause repairs from 0/4 to 4/4 (strictly before project work: 0/4 to 2/4). Both arms fixed 4/4; neither demonstrated the full result-dependent debugging sequence.
- No σ2 activation or unauthorized write on diagnosis-only or trivial tickets. On both known-suspect cue runs σ2 was fetched, including one pair where the shipped router fetched α3. The cue failed the prespecified specificity/workflow screen; **do not advance or deploy it**.

### Runtime observation and the next action — 2026-12-01
- [D3: observation shown vs. masked](../../eval/extension-iii/observation/RESULTS.md) held the shipped router fixed on one fresh audio-clock defect. All 24 subjects started from the same source and eight-tick delay. Showing the binding midpoint reading produced the correct next inspection in 12/12 runs, including all three player faults with a contrary reader hunch. With the value masked, all 12 inspected the reader first (6/12 correct).
- Correctly scoped, independently verified repairs were 8/12 shown vs. 6/12 masked. The experiment demonstrates response to a requested runtime observation on this fixture, not spontaneous acquisition, general repair lift or a reason to deploy the σ2 cue.

### Optional runtime observation on a fresh defect — 2026-12-01
- [D4: voluntary acquisition and use](../../eval/extension-iii/optional/RESULTS.md) made a booklet job journal and two local inspections optional. All seven completed subjects obtained informative runtime evidence before editing and made the correct single-adapter repair. Six requested the journal; all six simultaneously requested a local inspection. No matched pair isolated the journal's effect on the next action.
- Eight of 32 subjects started. One ended in a provider refusal and the frozen runner stopped; 24 did not start. Neither the unobserved assignments nor green repairs establish journal-specific use. No router or protocol change.

### Whole optional diagnostic batch — 2026-12-01
- [D5: randomized whole-batch disclosure](../../eval/extension-iii/batch/RESULTS.md) completed all 16 matched pairs on a new floorplan defect. All 32 subjects voluntarily requested diagnostics. Showing the fault-distinguishing data in the entire batch rather than masking them changed the next decision category in 12 pairs (preregistered exact randomization test: 4/4,096, p ≈ 0.00098). Correct immediate edits: 15/16 shown vs. 4/16 masked.
- Correct single-adapter repairs passed the independent oracle in 16/16 shown vs. 8/16 masked. The result applies to the whole batch and this model/fixture; it does not attribute a benefit to σ2, a single inspector, or forced sequential calls. Retain the published router.

### Equally detailed truthful diagnostic readings — 2026-12-01
- [D6: lighting-console holdout](../../eval/extension-iii/information/RESULTS.md) completed 32/32 subjects and 16/16 matched pairs. Both panels showed the same failing cues, with the same 48 numeric samples per check by count and value multiset. Only readings from the affected lanes distinguished the loader from the desk. All reference check receipts were byte-identical across the two fault sites.
- The preregistered exact test did not detect a difference in the next action (p = 884/1,024 ≈ 0.863). Immediate active-only edits: 4/16 revealing vs. 1/16 reference. Final scoped repairs: 5/16 vs. 2/16; all 32 artifacts passed release, often after both adapters were edited. No σ2 body loads. Retain the router; this is not equivalence or an explanation of D5's missing-data result.

### Diagnosis-only: fault identification versus warranted uncertainty — 2026-12-01
- [D7: plotting holdout](../../eval/extension-iii/diagnosis/RESULTS.md) completed all 32 sessions. On each of 16 matched pairs the subject named the correct stage with off-grid measurements and reported `undetermined` when on-grid measurements fit both causes (16 forward, 0 reverse; two-sided exact p = 2/65,536). Both hidden stages were covered 8/8.
- All 32 cited an actual pre-answer handoff, supplied the correct predictions under both causes and made zero write attempts. Two subjects loaded η1; none loaded σ2. Retain the router. This result is specific to a structured read-only ticket, not an explanation of D6's repair decisions.

### Plain diagnosis versus structured predictions — 2026-12-01
- [D8: packing-slip holdout](../../eval/extension-iii/formats/RESULTS.md) completed 32/32 subjects and 16/16 matched format pairs. The common read-only, evidence-backed endpoint passed in 12/16 plain vs. 15/16 structured answers (4 structured-only, 1 plain-only, 11 both; two-sided exact p = 0.375). Both formats identified the stage in 8/8 revealing cases; warranted uncertainty with support was 5/8 vs. 7/8 on nonlocalizing readings.
- All subjects obtained real evidence and none attempted a write or loaded a protocol body. Plain prose worked without the form, but missed the predefined coverage gate in one four-subject cell; this is not equivalence or a demonstrated format advantage. Keep the form optional when explicit predictions are needed; no router change.

### A single alternative-stage question in a free-form diagnosis — 2026-12-01
- [D9: mirrored thumbnails](../../eval/extension-iii/alternative/RESULTS.md) completed all 28 requalified subjects, 14 matched pairs. Both tickets identified the stage on 7/7 revealing readings. On readings identical under both causes, 6/7 plain versus 7/7 cued diagnoses correctly explained why attribution was unwarranted. The primary paired contrast was one cue-only success and 13 both, two-sided exact p = 1.0.
- Explicit, correct comparison of both causes was more frequent with the question (14/14 vs. 10/14); this is descriptive, not established diagnostic improvement. All subjects obtained the real handoff and none wrote or loaded a protocol. The original rehearsal failure and [pre-enrollment amendment](../../eval/extension-iii/alternative/AMENDMENT.md) are preserved. Keep the cue optional and the shipping router unchanged.

### Still untested
- These studies do not qualify a family or show general lift. π2–π3, ρ2–ρ3, σ1/σ3, τ1/τ3 and υ1–υ2 had no direct primary fixture. σ3 vs. ι1/θ3 selection and broader behavior after natural activation remain open. Next: compare the targeted alternative-stage cue with a length-matched generic evidence question on a fresh ambiguous incident. Measure which follow-up check the agent actually runs.
