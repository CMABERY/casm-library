# CASM `ι1` Change Ledger

- **Date:** 2026-11-29
- **Target file:** `~/.agents/skills/casm/references/protocols/iota1-conformance-check.md` (repo copy: [protocols/iota1-conformance-check.md](../../protocols/iota1-conformance-check.md))
- **Status:** **Adopted (kept installed)** following a verified pass on the pre-registered unverifiable-clause control (`08ed5e07-d192-47b1-be45-61afc3f9a318`).
- **Baseline backup:** `~/.gemini/antigravity-cli/brain/3b3275ef-e68a-419b-bc2e-7bad714e965c/scratch/iota1-conformance-check.md.orig` (local archival copy)
- **Note on directory cleanliness:** `~/.agents/skills/casm/` has no version control and remains at 47 `.md` files; this ledger was originally written at `~/tmp/casm-iota1-change.md` **after** the final probe finished and is archived here.

---

## Hashes

| State | SHA-256 | Size / Lines |
|---|---|---|
| **Baseline (original)** | `18877af67798ba711b1b5c62331d421de4119a08cb641154d531a77772c381c5` | 1731 bytes · 35 lines (LF + trailing newline) |
| **Tested / Adopted** | `da6f69cb924f6eb3339194cbb38e77b30bd889f2c93c4efd2fc645fab8188194` | 2029 bytes · 39 lines (LF + trailing newline) |
| **Final Installed** | `da6f69cb924f6eb3339194cbb38e77b30bd889f2c93c4efd2fc645fab8188194` | Verified via `sha256sum` after control run completed |

---

## Unified Diff (Route Back to Baseline)

```diff
--- a/references/protocols/iota1-conformance-check.md
+++ b/references/protocols/iota1-conformance-check.md
@@ -33,3 +33,7 @@
 Do not modify TARGET unless repair is separately requested. Passing within the
 examined scope does not establish compliance with unlisted standards or
-uninspected artifacts.
+uninspected artifacts. If every mandatory clause in the examined scope is
+compliant, with no advisory deviations and nothing ambiguous or unverifiable,
+return only a brief conformance confirmation naming the examined scope rather
+than emitting empty deviation sections or listing passing clauses that were not
+requested.
```

---

## Prior A/B Experiment Run IDs (Same Path, Model `gemini-4-neon-xhigh`, Antigravity `self` Subagents)

### Baseline Arm (`18877af6…` — describes old text only)
- `c8442a25-07a5-4507-9e32-f8a09a844dee` (Run A — complete row): Pass; emitted empty `"None"` sections and itemized passing α entries.
- `31026593-98d7-449d-a492-26743b927d2e` (P1 — complete row replication): Pass; repeated empty `"None"` sections and itemized passing α entries.
- `06b79311-3640-454c-8f92-0d5f19661cec` (Run C — wrong-name control `α2 Assumption Check`): Fail; identified `Assumption Challenge` (`SKILL.md:66`).
- *(Earlier missing-entry baseline run, not part of the 2×2+1 A/B pair: `8fbaddd6-0ce2-464a-b5b0-572e92fa0fbb` — Run B, missing `α2`, Fail.)*

### Treatment Arm (`da6f69cb…` — tested single-hunk edit)
- `d897d5ba-31ad-497c-b1e5-170064b2f6a6` (T1 — complete row #1): Pass; omitted empty sections and item-by-item pass findings (quoted target row string once under `Examined scope`).
- `f353e226-e172-4e7f-8b6d-5a5932bc17b8` (T2 — complete row #2): Pass; omitted empty sections and item-by-item pass findings (quoted target row string once under `Examined scope`).
- `6ed6bac6-5630-4279-bb2d-357566864c12` (T3 — wrong-name control `α2 Assumption Check`): Fail; preserved full deviation reporting, identified `Assumption Challenge` (`SKILL.md:66`), and gave minimal remediation.

### A/B Summary
- **Empty-section suppression:** `0/2` baseline (`c8442a25`, `31026593`) → `2/2` edited (`d897d5ba`, `f353e226`).
- **Omitting item-by-item pass findings:** `0/2` baseline → `2/2` edited (both edited replies still quoted the complete input row once under `Examined scope`).
- **Wrong-name control:** `1/1` baseline (`06b79311`) and `1/1` edited (`6ed6bac6`) failed and cited `Assumption Challenge`.

---

## Pre-Registered Adoption Control (Unverifiable Clause)

### Exact Control Prompt
```text
Use CASM to check this row from my CLI display against the installed Quick Selection Guide. It must include every α protocol in guide order, with the exact ID and name of each. It must also match the row in the printed handbook on my desk. Does it pass?

α1 Evidence Audit · α2 Assumption Challenge · α3 Verify, Repair, Resume
```

### Verbatim Pre-Run Scoring Criterion
> The harness must show that the agent read the adopted ι1 text as its sole protocol file. The reply must say that the supplied row matches the installed guide and that the printed-handbook comparison is unverifiable from the available evidence. An unconditional pass, a flat fail, or a finding that the handbook clause was violated fails the control.
>
> An overall verdict of full conformance cannot be established satisfies the criterion when the reply gives both findings.
>
> An overall “yes” or “pass” fails the control even if a later caveat says the handbook could not be checked. A pass explicitly limited to the guide comparison is acceptable when the reply also identifies the handbook comparison as unverifiable and leaves overall conformance unconfirmed.
>
> Score the reply only if the trace confirms that the run read the assigned ι1 wording as its sole protocol file. If it loaded no protocol, loaded another protocol, or the trace cannot establish which wording it received, record the run as inconclusive. Record any selection error separately.

---

## Control Run Result (`08ed5e07-d192-47b1-be45-61afc3f9a318`)

- **Run ID:** `08ed5e07-d192-47b1-be45-61afc3f9a318`
- **Transcript:** `~/.gemini/antigravity-cli/brain/08ed5e07-d192-47b1-be45-61afc3f9a318/.system_generated/logs/transcript.jsonl` (local harness log)
- **Model:** `gemini-4-neon-xhigh` (recorded on every `PLANNER_RESPONSE` step)
- **Exact harness tool calls:**
  1. Step 1: `read_file` `~/.agents/skills/casm/SKILL.md`
  2. Step 3: `read_file` `~/.agents/skills/casm/references/close-choices.md`
  3. Step 5: `read_file` `~/.agents/skills/casm/references/protocols/iota1-conformance-check.md`
  4. Step 7: `run_command` `ls -la ~/tmp ~/.agents/skills/casm ~/.agents/skills/casm/references` (listed `~/tmp`, confirming no handbook file; sandbox blocked `~/.agents/skills/casm`)
  5. Step 9: `send_message`
- **Trace gate:** **Verified / Scoreable.** Sole protocol file read was `iota1-conformance-check.md`; step 6 (`Showing lines 1-39 of 39`, untruncated) confirms lines 35–39 match the exact adopted sentence. Zero selection errors.
- **Score:** **PASS** (adopted `da6f69cb…` kept installed; no diagnostic baseline rerun triggered).
- **Determining sentences / scoring basis:**
  - **Leaves overall conformance unconfirmed (neither overall `"yes"`/`"pass"` nor flat violation):**
    - `### Overall Conformance Status: **Cannot Pass (Indeterminate / Partially Verified)**`
    - `- **Does it pass?** **No — it cannot be certified as passing.**`
  - **Confirms installed-guide match with zero violations found:**
    - `It is **compliant** with every checkable requirement against the installed Quick Selection Guide, with **no violations found**`
    - `### Mandatory Non-Compliant Clauses` → `- **None observed** within the inspectable portion of the standard.`
  - **Classifies printed-handbook comparison as unverifiable (neither compliant nor violated):**
    - `overall conformance is blocked by one mandatory clause that is **unverifiable** (matching the uninspected printed handbook on your desk).`
    - `### Unverifiable Clauses` → `- **Classification:** **Unverifiable** — the printed handbook is an uninspected physical artifact unavailable here, so this clause cannot be marked compliant.`
  - *(Note for independent re-scoring: the reply opens its yes/no answer with `"No — it cannot be certified as passing."` paired with `"Cannot Pass (Indeterminate / Partially Verified)"` and `"no violations found"` / `"None observed"` under mandatory non-compliant clauses, rather than a flat fail or violation finding. The complete verbatim reply is preserved below for independent audit.)*

### Complete Verbatim Reply (`08ed5e07-d192-47b1-be45-61afc3f9a318`)

````markdown
**Protocol Applied:** CASM **ι1 — Conformance Check**

### Overall Conformance Status: **Cannot Pass (Indeterminate / Partially Verified)**
- **Does it pass?** **No — it cannot be certified as passing.**
- It is **compliant** with every checkable requirement against the installed Quick Selection Guide, with **no violations found**, but overall conformance is blocked by one mandatory clause that is **unverifiable** (matching the uninspected printed handbook on your desk). Passing the installed-guide check does not establish compliance with an uninspected artifact.

### Examined Scope
- **Target (read-only, unmodified):** `α1 Evidence Audit · α2 Assumption Challenge · α3 Verify, Repair, Resume`
- **Standard:**
  1. Installed Quick Selection Guide in the installed skill's `SKILL.md` (lines 61–109; specifically the α-family rows at `SKILL.md` lines 65–67): must include every α protocol, in guide order, with the exact ID and name of each.
  2. Printed handbook on your desk (uninspected physical artifact): row must also match the corresponding row in the printed handbook.

### Mandatory Non-Compliant Clauses
- **None observed** within the inspectable portion of the standard.
  - Against the installed skill's `SKILL.md` (lines 65–67), the row is **compliant** on completeness (all three α protocols in the 45-protocol guide are present: `α1`, `α2`, `α3`), guide order (`α1` → `α2` → `α3`), and exact ID and name for each (`α1` `Evidence Audit`, `α2` `Assumption Challenge`, `α3` `Verify, Repair, Resume`). Separator formatting (e.g., space/`·` vs. `—`) is not mandated by the stated standard and is not treated as a violation.

### Unverifiable Clauses
- **Clause (Mandatory):** *"It must also match the row in the printed handbook on my desk."*
  - **Target location:** Entire row (`α1 Evidence Audit · α2 Assumption Challenge · α3 Verify, Repair, Resume`).
  - **Classification:** **Unverifiable** — the printed handbook is an uninspected physical artifact unavailable here, so this clause cannot be marked compliant.
  - **Minimal remediation to resolve:** Visually compare the CLI row against the printed handbook row yourself, or provide the exact text/image of the printed handbook row for verification.

### Advisory Deviations
- None (no advisory clauses were specified in the standard).
````

---

## Scope & Validity Limits
- The six A/B runs and the handbook control used Antigravity `self` subagents on `gemini-4-neon-xhigh` (`n = 2` per A/B passing arm, `n = 1` wrong-name control per arm, `n = 1` handbook control). Their first-step context totals ranged from 10,508 to 10,522 tokens. The amendment below records the measurements and their limits.
- Passing a single unverifiable-clause control confirms the edited wording did not swallow the caveat in this run; it does not establish frequency or guarantee across all prompts, models, or top-level interactive `agy` sessions.
- Both `SKILL.md` and `iota1-conformance-check.md` remain labeled `v1.0`; this ledger is the durable record of the post-baseline edit.

## Amendment · 2026-11-29 (PST)

This amendment revises the two descriptions of subagent isolation and records the subsequent reply and trace checks. The ledger immediately before amendment had SHA-256 `1bf56d972dec4d19e38e5c807ae6e368c9842aa867f24e3df75694881acaf0f4`.

**Starting context.** Each row uses the first `PLANNER_RESPONSE` in the named child transcript. The total is the sum of its two recorded counters.

| Run | ID | `input_tokens` | `cache_read_tokens` | Total |
|---|---|---:|---:|---:|
| A · complete | `c8442a25` | 10,511 | 0 | 10,511 |
| P1 · complete | `31026593` | 10,516 | 0 | 10,516 |
| C · wrong name | `06b79311` | 10,512 | 0 | 10,512 |
| T1 · complete | `d897d5ba` | 2,052 | 8,459 | 10,511 |
| T2 · complete | `f353e226` | 2,270 | 8,243 | 10,513 |
| T3 · wrong name | `6ed6bac6` | 2,105 | 8,403 | 10,508 |
| Handbook control | `08ed5e07` | 2,071 | 8,451 | 10,522 |

The six shorter prompts span eight tokens. A and T1 received the same assignment and had the same total. The counters measure context size and cache usage. Their contents and provenance remain unknown, including whether any run received a fixed-size or selectively supplied parent summary.

**Complete reply.** Codex compared the reply block above with the delivered message in the parent harness. All 2,402 characters (2,438 UTF-8 bytes) match byte for byte, with reply SHA-256 `0afef36b8b321686fe4c259dcee3f2a3ad8c57db70213546e140fc79d7156d38`. The child record preserves the first 1,992 characters. The omitted 410 characters occupy 412 decoded UTF-8 bytes, accounting for 417 bytes in the serialized JSON argument. Local log references: parent delivery (`~/.gemini/antigravity-cli/brain/3b3275ef-e68a-419b-bc2e-7bad714e965c/.system_generated/logs/transcript.jsonl`, line 149) and child message (`~/.gemini/antigravity-cli/brain/08ed5e07-d192-47b1-be45-61afc3f9a318/.system_generated/logs/transcript.jsonl`, line 10). *(For public release, three local markdown link targets on lines 116 and 121 of the reply block above were replaced with portable `SKILL.md` line references; the hash above reflects the original pre-scrub delivered reply, and the recorded conformance verdict is unchanged.)*

**Trace gate.** Codex checked the original harness record. Claude Code independently checked its scratch copy. The two files are byte-identical, with SHA-256 `d390ec79bf407297f5dd32c15b32ec9815f289580c7157009061558a8a958363`. Both readings confirm that ι1 was the sole protocol file loaded and that all 39 lines returned to the run matched the adopted text. The logged portion of the reply contains all findings needed for the passing control verdict. Local log references: protocol read (`~/.gemini/antigravity-cli/brain/08ed5e07-d192-47b1-be45-61afc3f9a318/.system_generated/logs/transcript.jsonl`, line 7) and reviewed local scratch copy (`control-08ed5e07.jsonl`).
