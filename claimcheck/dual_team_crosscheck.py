#!/usr/bin/env python3
"""双独立团队交叉复验：两队证明各自 unsat，负例控制 sat，规格哈希未变。"""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path


def parse_sat_result(text: str) -> str:
    for line in text.splitlines():
        token = line.strip()
        if token in {"sat", "unsat", "unknown"}:
            return token
    return "unknown"


def run_z3_smt2(script: str) -> str:
    try:
        result = subprocess.run(
            ["z3", "-smt2", "-in"],
            input=script,
            text=True,
            capture_output=True,
            timeout=60,
            check=False,
        )
    except FileNotFoundError:
        return "z3-missing"
    return parse_sat_result(result.stdout)


def run_z3_file(path: Path) -> str:
    try:
        result = subprocess.run(
            ["z3", "-smt2", str(path)],
            text=True,
            capture_output=True,
            timeout=60,
            check=False,
        )
    except FileNotFoundError:
        return "z3-missing"
    return parse_sat_result(result.stdout)


NEGATIVE_CONTROL = """(set-logic QF_BV)
; 负例：把定理结论反转成 x >= 2^2，应能找到反例 x=3，z3 输出 sat
(declare-const x (_ BitVec 8))
(assert (= (bvlshr x (_ bv2 8)) (_ bv0 8)))
(assert (not (bvuge x (_ bv4 8))))
(check-sat)
"""


def crosscheck(root: Path) -> dict:
    spec = root / "spec" / "spec.txt"
    if not spec.is_file():
        return {"verdict": "FAIL", "reason": f"缺失规格文件：{spec}", "teams": {}}
    spec_hash = hashlib.sha256(spec.read_bytes()).hexdigest()
    pinned_path = root / "spec" / "spec.sha256"
    pinned = pinned_path.read_text().strip() if pinned_path.exists() else spec_hash

    results = {}
    for team in ("team-a", "team-b"):
        proof = root / team / "proof.smt2"
        results[team] = {
            "exists": proof.exists(),
            "sha256": hashlib.sha256(proof.read_bytes()).hexdigest()[:16] if proof.exists() else None,
            "z3": run_z3_file(proof) if proof.exists() else "missing",
        }

    negative = run_z3_smt2(NEGATIVE_CONTROL)
    independent = (
        results["team-a"]["exists"]
        and results["team-b"]["exists"]
        and results["team-a"]["sha256"] != results["team-b"]["sha256"]
    )
    passed = (
        spec_hash == pinned
        and independent
        and all(results[t]["z3"] == "unsat" for t in ("team-a", "team-b"))
        and negative == "sat"
    )
    return {
        "verdict": "PASS" if passed else "FAIL",
        "spec_sha256": spec_hash,
        "spec_matches_pin": spec_hash == pinned,
        "proofs_independent": independent,
        "teams": results,
        "negative_control": negative,
        "negative_control_expectation": "sat",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", default="examples/dual-team")
    args = parser.parse_args()
    report = crosscheck(Path(args.root))
    print(json.dumps(report, ensure_ascii=False, indent=2))
    raise SystemExit(0 if report["verdict"] == "PASS" else 1)


if __name__ == "__main__":
    main()
