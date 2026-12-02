# Gate 的红绿模式

三条可复用模式，来自把「应该检查」改成有退出码的闸时踩过的坑。这里只保留模式，不绑定本机路径。

## 1. 空默认不能恒绿

失败态：读取配置时写 `cfg.get("claims", [])`，缺字段与空列表同义，判决永远看不到「字段不存在」。

修法：

- 缺 `claims` 键 → `FORMAT`，不是 `OK`。
- `action` 不是 dict、`action.paths` 不是 list → `FORMAT`。
- selftest 同时覆盖 RED 与 GREEN：`{}` 必须红，`{"claims": []}` 可以绿。

判据：同一 selftest 必须同时给出 RED 和 GREEN 计数；只有 GREEN 的自测不算自证。

## 2. `--force` 必须留痕且可失败

失败态：`--check --force` 一带就绕过全部检查，既无理由也无审计。

修法：

- `--force` 必须配 `--force-reason`，格式 `^(issue|commit|manual|precedent|adr|config):[^\s].{8,}$`。
- 无合法理由 → rc=3，打印 `BLOCK: --force 需要 --force-reason...`。
- 放行时打印 `FORCED scope bypass reason=... staged=... log=...`，并以 flock 追加 JSONL 审计。
- selftest 至少覆盖「无理由红」「有理由绿」「审计日志新增一行」。

判据：绕过路径本身也要能被红测命中，否则它不是闸是开关。

## 3. 未测不能算通过

失败态：把 `None` 当 False 或直接 `all(...)` 以外的写法吞掉，未执行检查的项静默通过。

修法：

- `decide(results)` 只在所有值严格为 `True` 时返回 0；空 dict、False、None 都返回 1。
- 输出里把 `None` 标成「未测（不得计为通过）」。
- selftest 四例：`red_false`、`red_none_not_tested`、`red_empty`、`green_all_true`。

判据：判定函数要先于重量级依赖（如 GPU 库 import）可调用，能在无依赖环境下跑 RED/GREEN。

## 通用验收清单

- 每个新 guard 至少两个方向变体：破坏机制应变红，保留机制应变绿。
- selftest 打印 `ALL PASS (N RED + M GREEN)` 且两端都非 0。
- CLI 非 0 退出码要能由真实失败态触发，不只由参数解析错误触发。
