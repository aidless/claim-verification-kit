#!/usr/bin/env python3
"""proof-claim-check — 给「AI 生成的形式化/数学成果」核验报告评级。

用法：
  python3 -m claimcheck.proof_claim new            # 打印空白报告模板（JSON）
  python3 -m claimcheck.proof_claim check report.json
  python3 -m claimcheck.proof_claim --selftest

规则：每一条为 true 的检查都必须有非空 evidence，否则判 INVALID。
等级（从低到高，逐级依赖前一级）：
  L0 仅声称                    artifact.exists=true
  L1 部分形式化                + statement_faithful
  L2 已形式化（命题+逃逸口）    + no_escape_hatches
  L3 编译通过                  + compiled
  L4 已独立复核                + independent_recheck
  L5 已同行评审                + peer_reviewed
"""
import json
import sys

CHECK_KEYS = [
    "statement_faithful",
    "no_escape_hatches",
    "compiled",
    "independent_recheck",
    "aux_claims_checked",
    "peer_reviewed",
]
EVIDENCE_FOR = {
    "statement_faithful": "statement",
    "no_escape_hatches": "escape_hatches",
    "compiled": "compile",
    "independent_recheck": "independent",
    "aux_claims_checked": "aux",
}
LEVEL_NAMES = [
    "L0 仅声称（命题未核）",
    "L1 部分形式化（命题已核，未查逃逸口）",
    "L2 已形式化（命题+逃逸口）",
    "L3 编译通过",
    "L4 已独立复核",
    "L5 已同行评审",
]


def template():
    return {
        "claim": "",
        "artifact": {"url": "", "sha256": "", "exists": False},
        "checks": {k: False for k in CHECK_KEYS},
        "evidence": {
            "statement": "",
            "escape_hatches": "",
            "compile": "",
            "independent": "",
            "aux": "",
            "unresolved": [],
        },
        "notes": "",
    }


def validate(report):
    """返回 (level:int|None, problems:list[str])。"""
    problems = []
    if not isinstance(report, dict):
        return None, ["report must be a JSON object"]
    for k in ("claim", "artifact", "checks", "evidence"):
        if k not in report:
            problems.append(f"missing top-level key: {k}")
    if problems:
        return None, problems
    c = report["checks"]
    e = report["evidence"]
    if not isinstance(c, dict) or not isinstance(e, dict):
        return None, ["checks and evidence must be objects"]
    for k in CHECK_KEYS:
        if not isinstance(c.get(k), bool):
            problems.append(f"checks.{k} must be boolean")
    for ck, ek in EVIDENCE_FOR.items():
        if c.get(ck) is True and not str(e.get(ek, "")).strip():
            problems.append(f"checks.{ck}=true requires non-empty evidence.{ek}")
    if problems:
        return None, problems

    level = 0
    if report["artifact"].get("exists"):
        level = 0
        if c["statement_faithful"]:
            level = 1
        if level >= 1 and c["no_escape_hatches"]:
            level = 2
        if level >= 2 and c["compiled"]:
            level = 3
        if level >= 3 and c["independent_recheck"]:
            level = 4
        if level >= 4 and c["peer_reviewed"]:
            level = 5
    return level, []


def cmd_new():
    print(json.dumps(template(), ensure_ascii=False, indent=2))


def cmd_check(path):
    try:
        report = json.load(open(path, encoding="utf-8"))
    except Exception as ex:  # noqa: BLE001
        print(f"INVALID: cannot read JSON: {ex}")
        return 2
    level, problems = validate(report)
    if problems:
        print("INVALID:")
        for p in problems:
            print("  -", p)
        return 2
    name = LEVEL_NAMES[min(level, len(LEVEL_NAMES) - 1)]
    print(f"LEVEL: {name}")
    missing = []
    if level < 1:
        missing.append("statement_faithful")
    elif level == 1:
        missing.append("no_escape_hatches")
    elif level == 2:
        missing.append("compiled（真的编译/执行）")
    elif level == 3:
        missing.append("independent_recheck（独立实现/独立重算）")
    elif level == 4:
        missing.append("peer_reviewed（同行评审）")
    if missing:
        print("缺少:", "；".join(missing))
    unres = report["evidence"].get("unresolved") or []
    if unres:
        print("未决项:")
        for u in unres:
            print("  -", u)
    return 0


def cmd_selftest():
    ok = 0
    total = 0

    def check(cond, msg):
        nonlocal ok, total
        total += 1
        if cond:
            ok += 1
        else:
            print("FAIL:", msg)

    r = template()
    r["artifact"]["exists"] = True
    r["checks"].update(
        statement_faithful=True, no_escape_hatches=True, compiled=True,
        independent_recheck=True, aux_claims_checked=True, peer_reviewed=False,
    )
    r["evidence"].update(statement="s", escape_hatches="e", compile="c",
                         independent="i", aux="a")
    lv, pr = validate(r)
    check(lv == 4 and not pr, f"full report should be L4, got {lv} {pr}")

    r2 = json.loads(json.dumps(r))
    r2["evidence"]["compile"] = ""
    lv2, pr2 = validate(r2)
    check(lv2 is None and pr2, "compiled=true with empty evidence should be INVALID")

    r3 = json.loads(json.dumps(r))
    r3["checks"]["statement_faithful"] = False
    lv3, pr3 = validate(r3)
    check(lv3 == 0 and not pr3, "statement false should be L0")

    r4 = json.loads(json.dumps(r))
    r4["checks"]["peer_reviewed"] = True
    lv4, pr4 = validate(r4)
    check(lv4 == 5 and not pr4, "peer reviewed should be L5")

    r5 = json.loads(json.dumps(r))
    r5["checks"]["compiled"] = False
    lv5, pr5 = validate(r5)
    check(lv5 == 2 and not pr5, "no compiled should be L2")

    print(f"selftest {ok}/{total} PASS")
    return 0 if ok == total else 1


def main():
    args = sys.argv[1:]
    if not args or args[0] in ("-h", "--help"):
        print(__doc__)
        return 0
    if args[0] == "new":
        cmd_new()
        return 0
    if args[0] == "check" and len(args) == 2:
        return cmd_check(args[1])
    if args[0] == "--selftest":
        return cmd_selftest()
    print("usage: claim_verdict.py new | check <report.json> | --selftest")
    return 2


if __name__ == "__main__":
    sys.exit(main())
