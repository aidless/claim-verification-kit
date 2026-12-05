"""Minimal claim-ledger validator for the five-step verification workflow.

A ledger is a JSON array. Each entry records one claim, its boundary, a verdict,
the evidence tier that supports it, and any unresolved gap. This validator is
deliberately schema-only: it checks that the record is auditable, not that the
claim is true.
"""

import json
import sys
from pathlib import Path

REQUIRED = (
    "assertion",
    "subject",
    "predicate",
    "object",
    "boundary",
    "scope",
    "verdict",
    "as_of",
    "source",
    "unresolved",
    "evidence",
    "fingerprint",
)
VERDICTS = {"pending", "verified", "partial", "unverified", "false"}


def validate_entries(data):
    """Return a list of human-readable problems; an empty list means pass."""
    if not isinstance(data, list):
        return ["top-level must be an array of claim entries"]
    problems = []
    seen_fingerprints = {}
    for index, entry in enumerate(data):
        prefix = f"$[{index}]"
        if not isinstance(entry, dict):
            problems.append(f"{prefix}: must be an object")
            continue
        for field in REQUIRED:
            if field not in entry:
                problems.append(f"{prefix}.{field}: missing required field")
        verdict = entry.get("verdict")
        if verdict not in VERDICTS:
            problems.append(f"{prefix}.verdict: must be one of {sorted(VERDICTS)}")
        if verdict != "pending":
            if not str(entry.get("source") or "").strip():
                problems.append(f"{prefix}.source: must name the evidence tier / origin")
            if str(entry.get("as_of") or "unknown") == "unknown" and not entry.get(
                "as_of_unknown_reason"
            ):
                problems.append(f"{prefix}.as_of_unknown_reason: required when as_of is unknown")
        evidence = entry.get("evidence")
        if not isinstance(evidence, list):
            problems.append(f"{prefix}.evidence: must be an array")
        else:
            for j, item in enumerate(evidence):
                if not isinstance(item, dict) or not item.get("kind") or not item.get("locator"):
                    problems.append(f"{prefix}.evidence[{j}]: needs kind and locator")
        fingerprint = str(entry.get("fingerprint") or "").strip()
        if not fingerprint:
            problems.append(f"{prefix}.fingerprint: must be non-empty")
        elif fingerprint in seen_fingerprints:
            first = seen_fingerprints[fingerprint]
            problems.append(
                f"{prefix}.fingerprint: duplicates $[{first}] (same assertion recorded twice?)"
            )
        else:
            seen_fingerprints[fingerprint] = index
    return problems


def main(argv=None):
    argv = sys.argv[1:] if argv is None else list(argv)
    if len(argv) != 1:
        print("usage: python3 -m claimcheck.claim_ledger <ledger.json>", file=sys.stderr)
        return 2
    path = Path(argv[0])
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        print(f"FAIL: cannot read {path}: {exc}")
        return 1
    problems = validate_entries(data)
    if problems:
        for problem in problems:
            print(f"FAIL: {problem}")
        return 1
    print(f"OK: {len(data)} claim(s) validated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
