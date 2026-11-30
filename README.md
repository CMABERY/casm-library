# CASM Library

CASM (Cognitive & Analytical State Modifiers) is a library of 45 plain-text protocols for AI assistants. Each gives the assistant a method for one task, such as checking a release against a standard, investigating an incident, or planning a migration. You can use one protocol in a chat or give an agent the router to choose one for you.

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

Three questions about the same rollout call for different evidence.

| Question | Protocol |
| --- | --- |
| Before rollout, how could the plan fail, and what early signs would we see? | [γ2 · Failure Premortem](protocols/gamma2-failure-premortem.md) |
| The rollout failed. Which causes can we support from the incident record? | [η3 · Failure Postmortem](protocols/eta3-failure-postmortem.md) |
| The rollout meets its goal. How might people change their behavior in response? | [ξ1 · Second-Order Impact Trace](protocols/xi1-second-order-impact-trace.md) |

List all 45 protocols or search for a task in the 15-family catalog. Lookup accepts Greek IDs (`μ1`), ASCII IDs (`mu1`), and filenames.

```sh
python3 scripts/casm_fetch.py --list
python3 scripts/casm_fetch.py --search migration
python3 scripts/casm_fetch.py mu1
```

## Use the router with an agent

Give the agent the [router preset](casm-router-preset.txt) as instructions and read access to this checkout. Tell it where the checkout root is so it can resolve filenames in [protocols/](protocols/). The router selects one primary protocol and reads its file when a task calls for it. Routine requests with no explicit CASM invocation, material risk, or ambiguity take the direct-answer path.

The router with one average protocol uses **79.7% less source text** than the v1.0 monolithic preset. The figures below are UTF-8 file sizes. Token use depends on the model and host.

| v1.0 packaging | Files used for one task | Bytes |
| --- | --- | ---: |
| Monolithic preset | Complete preset | 89,874 |
| Router in this repository | Router (16,627) + one average protocol (1,625) | 18,252 |
| Antigravity skill | Selection guide (9,603) + one average protocol (1,625) | 11,228 |

The Antigravity skill can also read a 4,109-byte reference when two protocols are close matches.

## Verify a checkout

```sh
python3 scripts/casm_fetch.py --verify
```

In a standalone clone, this checks each protocol’s SHA-256 against the [manifest](manifest.json) and confirms the router lists every protocol filename. The manifest also records each protocol’s family, purpose, input slots, and size.

For installations that also use the monolithic preset or Antigravity skill, the verifier looks in the checkout’s parent directory. It checks for each protocol body in `casm-library-v1.0-45-preset.txt` when that file is present. If it finds `.agents/skills/casm/references/protocols/`, it compares the skill copies with the manifest hashes.

For an example of how a protocol change was tested, see the [ι1 change ledger](docs/changes/iota1-conformance-check.md). It includes the prompts, observed replies, and checks used to adopt the brief response for a fully compliant result.

## License

MIT. See [LICENSE](LICENSE).
