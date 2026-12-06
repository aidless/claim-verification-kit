# claim-verification-kit

<!-- claim:tests=15 -->
<!-- claim:py_files=7 -->
<!-- claim:py_lines=528 -->
把「外部声明核验」从口头纪律做成可运行、可复验、可交接的小工具包。只做两件事：

1. 五步核验短视频/发布帖里的数字声明，产出工作表与可审计台账。
2. 用两个独立证明 + 负例控制 + 规格哈希，交叉复验形式化规格。

不替人下结论；工具只保证「证据链完整、判据可重跑、缺口被显式登记」。

## 快速开始

```bash
python3 -m unittest discover -s tests
python3 -m claimcheck.claim_ledger examples/douyin/claim-1.json
python3 -m claimcheck.dual_team_crosscheck --root examples/dual-team
```

最后一条需要本机有 `z3`（`z3 --version` 可查）。没有 z3 时单元测试会自动跳过负例那条。

## 五步工作流

```bash
# 1. 短链解析后用 curl -sI 拿 location
python3 -m claimcheck.video_five_step \
  --location 'https://v.douyin.com/REPLACE/' \
  --transcript transcript.txt \
  --out worksheet.md

# 2. 从工作表里逐条找一手来源、验号、写 as_of
# 3. 按具体问题拆倍率：old/new 与 (1 - new/old) * 100
# 4. 生成单条台账骨架
python3 -m claimcheck.video_five_step --json --claim '待核声明' > claim.json

# 5. 校验台账（verdict 非 pending 时必须写 source 与 as_of）
python3 -m claimcheck.claim_ledger claim.json
```

工作台账是 JSON 数组；每条记录 `assertion / subject / predicate / object / boundary / scope / verdict / as_of / source / unresolved / evidence / fingerprint`。四态裁决：`verified`、`partial`、`unverified`、`false`；未取证保持 `pending`。

## 双团队交叉复验

目录契约：

```text
examples/dual-team/
  spec/spec.txt          冻结规格
  spec/spec.sha256       规格哈希 pin
  team-a/proof.smt2      SMT-LIB 证明
  team-b/proof.smt2      另一队独立证明
```

通过条件全部满足：规格哈希与 pin 一致；两队 proof 文件哈希不同；两队 z3 都输出 `unsat`；固定负例输出 `sat`。任一不满足即 `FAIL`，退出码 1。

```bash
python3 -m claimcheck.dual_team_crosscheck --root examples/dual-team
```

## 目录

- `claimcheck/`：可复用模块与 CLI
- `tests/`：unittest 回归测试
- `examples/douyin/`：脱敏后的台账与工作表样例
- `examples/dual-team/`：双团队复验最小样例
- `docs/`：方法说明与 gate 红绿模式

## 许可

MIT，见 [LICENSE](LICENSE)。
