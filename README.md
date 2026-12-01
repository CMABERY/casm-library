# CASM Library

CASM (Cognitive & Analytical State Modifiers) is a two-tier library of 60 plain-text protocols for AI assistants across 20 orthogonal families:

- **Analytical & Epistemic Modifiers (`α`–`ο`, 45 protocols — Core + Extensions I–II):** structured methods for evidence auditing, framing, diagnosis, gating, evaluation, migration, coordination, systems analysis, and sizing. Non-mutating by default unless execution is separately authorized.
- **Agentic Engineering Workflows (`π`–`υ`, 15 protocols — Extension III):** structured workflows for design scoping, implementation planning, workspace isolation, inline/subagent/parallel execution, test-first implementation, root-cause debugging, completion verification, code review, branch closeout, session diagnostics, protocol authoring, and control-layer allocation. Designed to be consistent and non-combative toward `α`–`ο` and host harness rules.

You can use one protocol in a chat or give an agent the router to select one on demand.

## Try a conformance check

The lookup tool runs on Python 3.9 or later and uses only the standard library. From a terminal, clone the repository and print the protocol for checking explicit requirements.

```sh
git clone https://github.com/CMABERY/casm-library.git
cd casm-library
python3 scripts/casm_fetch.py iota1
```

Paste the printed protocol into a chat along with this request. You can also open the [Conformance Check protocol](protocols/iota1-conformance-check.md) directly.

> Our release checklist requires a named rollback owner and a successful rollback drill. The release note says, “Maya owns rollback. Drill results are in the release ticket.” You have only the release note. Can we certify the release against the checklist?

The note establishes who owns rollback. The drill result is unverifiable until someone checks the ticket, so the assistant can confirm the ownership requirement and leave overall conformance open.

## Choose a protocol

Different questions about the same work call for different evidence and boundaries.

| Question / task | Protocol |
| --- | --- |
| Before rollout, how could the plan fail, and what early signs would we see? | [γ2 · Failure Premortem](protocols/gamma2-failure-premortem.md) |
| The rollout failed. Which causes can we support from the incident record? | [η3 · Failure Postmortem](protocols/eta3-failure-postmortem.md) |
| The rollout meets its goal. How might people change their behavior in response? | [ξ1 · Second-Order Impact Trace](protocols/xi1-second-order-impact-trace.md) |
| Before claiming a code fix is complete, does fresh post-edit evidence back every claim? | [σ3 · Completion Verification Gate](protocols/sigma3-completion-verification-gate.md) |
| Should this requirement live in a prompt, tool interface, runtime gate, or eval? | [υ3 · Control-Layer Allocation](protocols/upsilon3-control-layer-allocation.md) |

List all 60 protocols (or filter by track) and search across the 20-family catalog. Lookup accepts Greek IDs (`μ1`, `σ3`), ASCII IDs (`mu1`, `sigma3`), and filenames.

```sh
python3 scripts/casm_fetch.py --list
python3 scripts/casm_fetch.py --list --track analytical
python3 scripts/casm_fetch.py --list --track workflow
python3 scripts/casm_fetch.py --search migration
python3 scripts/casm_fetch.py sigma3
```

## Use the router with an agent

Give the agent the [router preset](casm-router-preset.txt) as instructions and read access to this checkout. Tell it where the checkout root is so it can resolve filenames in [protocols/](protocols/). The router selects one primary protocol and reads its file when a task calls for it. Routine requests with no explicit CASM invocation, material risk, or ambiguity take the direct-answer path.

The figures below are measured UTF-8 file sizes. Token use depends on the model and host.

| Packaging | Files used for one task | Bytes |
| --- | --- | ---: |
| v1.0 Monolithic preset (45 protocols, `α`–`ο`) | Complete v1.0 preset | 89,874 |
| v1.1 Router in this repository (60 protocols, `α`–`υ`) | Router (21,616) + one average protocol (1,718) | 23,334 |
| v1.1 Antigravity skill (60 protocols, `α`–`υ`) | Selection guide (12,196) + one average protocol (1,718) | 13,914 |

The Antigravity skill can also read a 6,454-byte disambiguation reference (`close-choices.md`) when two protocols are close matches.

## Verify a checkout

```sh
python3 scripts/casm_fetch.py --verify
```

In a standalone clone, this checks all 60 protocols' SHA-256 hashes, byte counts, and line counts against [manifest.json](manifest.json) and confirms [casm-router-preset.txt](casm-router-preset.txt) lists every protocol filename.

For installations that also use the historical v1.0 monolith or Antigravity skill, the verifier looks in the checkout's parent directory. It checks all 45 `α`–`ο` baseline protocols against `casm-library-v1.0-45-preset.txt` when that file is present (leaving the historical monolith untouched). If it finds `.agents/skills/casm/references/protocols/`, it compares all 60 skill copies with the manifest hashes.

## Change ledgers

- [ι1 change ledger](docs/changes/iota1-conformance-check.md) — empirical A/B runs and pre-registered unverifiable-clause control used to adopt the brief clean-pass exit in `ι1`.
- [Extension III change ledger](docs/changes/extension-iii-engineering-workflows.md) — provenance, adaptation mapping (`π1`–`υ3`), hashes and structural verification. The [paired behavioral pilot](eval/extension-iii/RESULTS.md) reports five targeted workflows, two controls, the routing failure, and why no router change was adopted.

## License

MIT. See [LICENSE](LICENSE).
