#!/usr/bin/env python3
"""五步核验短视频声明：短链解析→口播取数→一手来源→验号→按问题拆倍率。

只生成工作表和待填台账，不替人下结论。判真假走 claim-check 的四态框架。
"""

import argparse
import hashlib
import json
import re
from pathlib import Path

ID_RE = re.compile(r"/video/(\d{10,})")
CLAIM_RE = re.compile(r"十分之一|成本|降[低本]|省|\d+(?:\.\d+)?\s*[倍×xX]")


def aweme_id_from_location(location: str) -> str:
    match = ID_RE.search(location or "")
    if not match:
        raise ValueError(f"location 中没有 aweme id: {location!r}")
    return match.group(1)


def extract_claims(transcript: str) -> list[str]:
    claims = []
    for line in transcript.splitlines():
        for sentence in re.split(r"[。！？]", line):
            text = sentence.strip()
            if len(text) >= 4 and CLAIM_RE.search(text):
                claims.append(text)
    return claims


def split_ratio(old: float, new: float) -> tuple[float, float]:
    if old <= 0 or new <= 0:
        raise ValueError("old/new 必须为正数")
    return old / new, (1.0 - new / old) * 100.0


def ledger_skeleton(claim: str) -> dict:
    digest = hashlib.sha256(claim.encode("utf-8")).hexdigest()[:12]
    return {
        "assertion": claim,
        "subject": "video-claim/" + digest,
        "predicate": "cost-ratio",
        "object": "[待填：一手来源给出的数值]",
        "boundary": "[待填：口径/环境/数据集]",
        "scope": "[待填：发布日或批次]",
        "verdict": "pending",
        "as_of": "unknown",
        "as_of_unknown_reason": "待从一手来源取发布时间",
        "source": "video-share",
        "unresolved": "缺一手来源URL、as_of 与按问题拆开的倍率口径",
        "evidence": [],
        "fingerprint": digest,
    }


def make_worksheet(aweme_id: str, claims: list[str], validator: str = "claimcheck/claim_ledger.py") -> str:
    claim_lines = "\n".join(f"- {claim}" for claim in claims) or "- [待填：口播里的数字声明]"
    rows = "\n".join(
        f"| {claim} | [待填] | [待填] | [待填] | [待填] | [待填] |" for claim in claims
    )
    return f"""# 短视频声明五步核验工作表

aweme_id: {aweme_id}

## 步骤1 短链解析

```bash
curl -sI 'https://v.douyin.com/REPLACE/' | grep -i location
```

解析结果: {aweme_id}

## 步骤2 口播取数

```bash
python3 -m claimcheck.video_five_step --id {aweme_id} --transcript transcript.txt
```

待核声明:

{claim_lines}

## 步骤3 找一手来源并验号

一手来源URL: [待填]
号-题-日期一致: [待填]
as_of: [待填]

## 步骤4 按问题拆倍率

| 声明 | boundary | old | new | factor=old/new | saving% |
|---|---|---|---|---|---|
{rows or '| [待填] | [待填] | [待填] | [待填] | [待填] | [待填] |'}

```bash
python3 -m claimcheck.video_five_step --json --claim '[待填：单条声明]'
```

## 步骤5 四态裁决与台账

裁决: verified / partial / unverified / false / pending（选一，必须给证据或 unresolved）
校验: `python3 -m claimcheck.claim_ledger {validator} <ledger.json>`
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--id", help="抖音 aweme_id")
    parser.add_argument("--location", help="curl -sI 得到的 location，可从中解析 id")
    parser.add_argument("--transcript", help="口播稿文件；从中抽取含倍率的句子")
    parser.add_argument("--claim", action="append", default=[], help="待核声明，可重复")
    parser.add_argument("--out", help="写入 md 文件；不填则打印到 stdout")
    parser.add_argument("--json", action="store_true", help="输出 pending 台账条目骨架")
    parser.add_argument("--validator", default="claimcheck/claim_ledger.py", help="台账校验器路径，写进工作表")
    args = parser.parse_args()

    if args.json:
        claim = args.claim[0] if args.claim else "[待填：单条声明]"
        print(json.dumps([ledger_skeleton(claim)], ensure_ascii=False, indent=2))
        return

    aweme_id = args.id or (aweme_id_from_location(args.location) if args.location else "")
    claims = list(args.claim)
    if args.transcript:
        claims.extend(extract_claims(Path(args.transcript).read_text(encoding="utf-8")))
    if not aweme_id or not claims:
        parser.error("至少给 --id/--location 与一条 --claim 或 --transcript")

    sheet = make_worksheet(aweme_id, claims, validator=args.validator)
    if args.out:
        Path(args.out).write_text(sheet, encoding="utf-8")
    else:
        print(sheet)


if __name__ == "__main__":
    main()
