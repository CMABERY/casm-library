# CASM Library v1.0 — Two-Tier On-Demand Architecture (45 Protocols)

Splits the monolithic 45-protocol preset (`casm-library-v1.0-45-preset.txt`, **89,874 bytes**) into a compact Tier-1 router + 45 verbatim Tier-2 protocol files loaded strictly on demand, eliminating context crowding and premature compaction while preserving full 45-way routing precision.

## Context Footprint Comparison

| Packaging Mode | Standing (Idle) Footprint | Active Footprint (+1 Protocol) | Reduction vs. Monolith |
|---|---:|---:|---:|
| **Monolithic Preset** (`casm-library-v1.0-45-preset.txt`) | 89,874 B | 89,874 B | baseline |
| **Two-Tier XML Provider Preset** (`casm-router-preset.txt`) | 16,616 B | ~18,241 B | **-81.5% idle / -79.7% active** |
| **Antigravity Skill** (`.agents/skills/casm/`) | ~450 B *(frontmatter only)* | ~11,228 B *(+4,109 B if Close Choices needed)* | **-99.5% idle / -87.5% active** |

## Layout

```text
/home/cmabery/casm-library/
├── casm-router-preset.txt     # Tier-1 always-on XML router preset (for any LLM provider / harness)
├── manifest.json              # Canonical 45-protocol index with slots, filenames, and SHA-256 hashes
├── protocols/                 # Tier-2: 45 verbatim standalone protocol files (~1,625 B avg)
└── scripts/
    └── casm_fetch.py          # Lookup by Greek/ASCII code, keyword search, and byte-parity verifier

/home/cmabery/.agents/skills/casm/
├── SKILL.md                   # Antigravity progressive-disclosure skill (auto-discovered in workspace)
└── references/
    ├── close-choices.md       # Close-choices disambiguation index (loaded only for borderline routing)
    └── protocols/             # Self-contained copy of all 45 Tier-2 protocol files (SHA-256 verified)
```

## Usage

- **External Provider / System Prompt**: Load `casm-router-preset.txt` as your standing system prompt. On non-trivial requests, the model reads only the single needed file from `protocols/<slug>.md` (or skips CASM entirely under Rule 1 Low-Stakes Fast-Path).
- **Antigravity Workspace Skill**: Auto-discovered at `/home/cmabery/.agents/skills/casm/SKILL.md`. To install globally across all workspaces on this machine, copy that directory to `~/.gemini/config/skills/casm/`.
- **CLI Lookup & Parity Check**:
  ```bash
  python3 /home/cmabery/casm-library/scripts/casm_fetch.py ξ1
  python3 /home/cmabery/casm-library/scripts/casm_fetch.py xi1
  python3 /home/cmabery/casm-library/scripts/casm_fetch.py --search migration
  python3 /home/cmabery/casm-library/scripts/casm_fetch.py --verify
  ```
