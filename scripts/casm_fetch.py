#!/usr/bin/env python3
"""
Deterministic lookup & parity verification tool for the Two-Tier CASM Library v1.0.

Usage:
  python3 scripts/casm_fetch.py ξ1                  # Print protocol by Greek code
  python3 scripts/casm_fetch.py xi1                 # Print protocol by ASCII code
  python3 scripts/casm_fetch.py --list              # List all 45 protocols with file slugs
  python3 scripts/casm_fetch.py --search migration  # Search protocol titles & use cases
  python3 scripts/casm_fetch.py --verify            # Verify byte parity across monolith, library, and Antigravity skill
"""

import argparse
import hashlib
import json
import sys
from pathlib import Path

LIB_ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = LIB_ROOT / "manifest.json"
MONOLITH_PATH = LIB_ROOT.parent / "casm-library-v1.0-45-preset.txt"
SKILL_PROTO_DIR = LIB_ROOT.parent / ".agents" / "skills" / "casm" / "references" / "protocols"


def load_manifest():
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def cmd_fetch(query: str, manifest: dict) -> int:
    q = query.strip().lower()
    for p in manifest["protocols"]:
        if q in (
            p["code"].lower(),
            p["ascii_code"].lower(),
            p["filename"].lower(),
            p["filename"].removesuffix(".md").lower(),
        ):
            path = LIB_ROOT / "protocols" / p["filename"]
            sys.stdout.write(path.read_text(encoding="utf-8"))
            return 0
    sys.stderr.write(f"Unknown CASM protocol identifier: {query!r}\n")
    return 1


def cmd_list(manifest: dict) -> int:
    for p in manifest["protocols"]:
        print(f"{p['code']} ({p['ascii_code']:9s})  {p['title']:34s}  {p['filename']}")
    return 0


def cmd_search(term: str, manifest: dict) -> int:
    t = term.strip().lower()
    primary, secondary = [], []
    for p in manifest["protocols"]:
        meta = " ".join([p["title"], p["when_to_use"], p["family_title"], p["family_tagline"], p["ascii_code"]]).lower()
        if t in meta:
            primary.append(p)
        else:
            body = (LIB_ROOT / "protocols" / p["filename"]).read_text(encoding="utf-8").lower()
            if t in body:
                secondary.append(p)
    hits = primary + secondary
    if not hits:
        print(f"No protocols matched {term!r}.")
        return 1
    for p in hits:
        print(f"{p['code']} — {p['title']} ({p['filename']}): {p['when_to_use']}")
    return 0


def cmd_verify(manifest: dict) -> int:
    errors = []
    protocols = manifest["protocols"]
    if len(protocols) != 45:
        errors.append(f"Expected 45 manifest entries, found {len(protocols)}")
    if manifest.get("protocol_count") != len(protocols):
        errors.append(
            f"Manifest protocol_count ({manifest.get('protocol_count')}) does not match entries ({len(protocols)})"
        )

    expected_files = {p["filename"] for p in protocols}
    if len(expected_files) != len(protocols):
        errors.append("Duplicate filename entries in manifest")
    actual_files = {f.name for f in (LIB_ROOT / "protocols").glob("*.md")}
    for extra in sorted(actual_files - expected_files):
        errors.append(f"Unindexed protocol file in protocols/: {extra}")

    monolith_text = MONOLITH_PATH.read_text(encoding="utf-8") if MONOLITH_PATH.exists() else None
    check_skill_copy = SKILL_PROTO_DIR.exists()

    for p in protocols:
        lib_file = LIB_ROOT / "protocols" / p["filename"]
        if not lib_file.exists():
            errors.append(f"Missing library file: {lib_file}")
            continue
        raw = lib_file.read_bytes()
        if sha256_bytes(raw) != p["sha256"]:
            errors.append(f"Hash mismatch in {lib_file}")
        if len(raw) != p["bytes"]:
            errors.append(f"Byte count mismatch in {lib_file}: {len(raw)} != {p['bytes']}")
        line_count = len(raw.decode("utf-8").splitlines())
        if line_count != p["lines"]:
            errors.append(f"Line count mismatch in {lib_file}: {line_count} != {p['lines']}")

        if monolith_text is not None:
            body_stripped = raw.decode("utf-8").strip()
            if body_stripped not in monolith_text:
                errors.append(f"Monolith parity mismatch for {p['code']} ({p['filename']})")

        if check_skill_copy:
            skill_file = SKILL_PROTO_DIR / p["filename"]
            if not skill_file.exists():
                errors.append(f"Missing skill protocol file: {skill_file}")
            elif sha256_bytes(skill_file.read_bytes()) != p["sha256"]:
                errors.append(f"Skill copy hash mismatch: {skill_file}")

    router_path = LIB_ROOT / "casm-router-preset.txt"
    if not router_path.exists():
        errors.append(f"Missing router preset: {router_path}")
    else:
        router_text = router_path.read_text(encoding="utf-8")
        for p in protocols:
            if p["filename"] not in router_text:
                errors.append(f"Router missing filename entry: {p['filename']}")

    if errors:
        for e in errors:
            sys.stderr.write(f"ERROR: {e}\n")
        return 1

    mono_bytes = MONOLITH_PATH.stat().st_size if MONOLITH_PATH.exists() else 0
    router_bytes = router_path.stat().st_size
    avg_proto = round(sum(p["bytes"] for p in protocols) / len(protocols))
    reduction_idle = (1 - router_bytes / mono_bytes) * 100 if mono_bytes else 0.0
    reduction_active = (1 - (router_bytes + avg_proto) / mono_bytes) * 100 if mono_bytes else 0.0
    sources = ["manifest", "casm-library/protocols"]
    if check_skill_copy:
        sources.append("skill copy")
    if monolith_text is not None:
        sources.append("monolith")
    if len(sources) == 2:
        scope = " and ".join(sources)
    else:
        scope = f"{', '.join(sources[:-1])}, and {sources[-1]}"
    print(f"OK: 45/45 protocols byte-verified across {scope}.")
    if mono_bytes:
        print(f"Monolith: {mono_bytes:,} B | Tier-1 Router: {router_bytes:,} B (-{reduction_idle:.1f}%) | Router + 1 Protocol avg: {router_bytes + avg_proto:,} B (-{reduction_active:.1f}%)")
    return 0


def configure_utf8_stdio() -> None:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")


def main() -> int:
    configure_utf8_stdio()
    parser = argparse.ArgumentParser(description="Two-Tier CASM Library v1.0 lookup & verifier")
    parser.add_argument("query", nargs="?", help="Protocol code (e.g., ξ1, xi1) or filename")
    parser.add_argument("--list", action="store_true", help="List all 45 protocols")
    parser.add_argument("--search", metavar="TERM", help="Search protocols by keyword")
    parser.add_argument("--verify", action="store_true", help="Verify byte parity across all copies")
    args = parser.parse_args()

    manifest = load_manifest()
    if args.verify:
        return cmd_verify(manifest)
    if args.list:
        return cmd_list(manifest)
    if args.search:
        return cmd_search(args.search, manifest)
    if args.query:
        return cmd_fetch(args.query, manifest)
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
