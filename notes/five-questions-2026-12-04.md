# claim-verification-kit 五问（2026-12-04）

层级：full（逐节读码 + 实测）。基线：7 个 py 文件 / 504 行（`git ls-files '*.py' | xargs wc -l`），
13 条 unittest（`python3 -m unittest discover -s tests` → `OK`），单次台账校验 0.04–0.05 s
（`/usr/bin/time -f '%e s' python3 -m claimcheck.claim_ledger examples/douyin/claim-1.json` ×3）。

## 1. 性能 ×100

**不适用，实测基线已在下限**：0.04 s/次里约 0.03 s 是 Python 进程启动与 import，业务逻辑（JSON 解析 +
12 字段校验）是微秒级。×100 只能把 40 ms 变成 0.4 ms，而进程启动不可省——除非把校验器嵌进调用方进程，
那是架构改动不是性能优化。

裁决：**不采纳**（目标不适用）。证据：三次 `/usr/bin/time` 输出 0.04/0.04/0.05 s。

## 2. 删一半代码保留功能

**不采纳删半**：504 行里没有成块的死代码或重复实现。唯一近似重复是 `run_z3_smt2`（stdin）与
`run_z3_file`（路径）两个 subprocess 包装各 ~10 行，合并会引入「传 str 还是 Path」的分支，收益 < 风险。

裁决：不删。前后行数不变（504）。若强删 250 行必然删功能或测试，按题面第 2 条作废。

## 3. 边界与逻辑漏洞

按输入域 / 失败注入 / 依赖缺失逐类扫，真漏洞 2 条，均已修：

1. **空目录 → traceback 而非 FAIL**（`claimcheck/dual_team_crosscheck.py::crosscheck`）：
   `spec.read_bytes()` 在缺 `spec/spec.txt` 时抛 `FileNotFoundError`，退出码虽是 1 但输出是堆栈。
   复现：`d=$(mktemp -d); python3 -m claimcheck.dual_team_crosscheck --root "$d"`。
   修法：先 `spec.is_file()`，缺文件返回 `{"verdict":"FAIL","reason":...}`；复验同上命令 → 干净 JSON。
2. **z3 未安装 → traceback**：两个 `subprocess.run(["z3",...])` 无 `FileNotFoundError` 兜底。
   修法：捕获后返回 `"z3-missing"`，`verdict` 自然 FAIL。本机有 z3（`~/.local/bin/z3`），未装场景只做了代码路径审读，
   **未在无 z3 机器上实测**（写成未测量）。

已查无命中：`as_of` 为空串会被 `or "unknown"` 归为 unknown 并要求 `as_of_unknown_reason`（实测 rc=1，正确）；
`verdict` 枚举外值被拒；evidence 缺 kind/locator 被拒。

待办（本轮不改）：台账不检测重复 `fingerprint`（同一证据链可被登记两次）；`parse_sat_result` 只看整行
token，z3 若输出 `(error ...)` 会归为 unknown——安全方向，但错误原因不透明。

## 4. 假设无限时间，重审方案

最贵的设计决定是「schema-only 校验」：它保证可审计、不保证为真。这是对的，但代价是「真伪」完全落在人身上。
若重来：把 `verdict` 与 `evidence` 的对应关系做成可机检的「证据等级矩阵」（如 verified 必须有 primary
来源），而不是只查非空。当前不做——会把工具变成判真器，超出「不替人下结论」的定位。

## 5. 顶级工程师打磨一遍

- `tests/test_dual_team_crosscheck.py` 新增 2 条失败模式测试（缺 spec / 缺 proof 均 FAIL），
  `python3 -m unittest discover -s tests` → OK（13 条）。
- CLI 无 `--version`，`main()` 只有位置参数——按需再加，本轮不动（改动可追溯，禁顺手改邻近）。

## 待办 / 未做

- [ ] 重复 fingerprint 检测（需定义「同一条声明」的规范形）。
- [ ] 无 z3 机器的端到端验证（当前只审读代码路径）。
- [ ] `parse_sat_result` 对 `(error ...)` 给出可读原因。
