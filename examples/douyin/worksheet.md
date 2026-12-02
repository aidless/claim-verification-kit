# 短视频声明五步核验工作表

aweme_id: 0000000000000000000

## 步骤1 短链解析

```bash
curl -sI 'https://v.douyin.com/REPLACE/' | grep -i location
```

解析结果: 0000000000000000000

## 步骤2 口播取数

```bash
python3 -m claimcheck.video_five_step --id 0000000000000000000 --transcript transcript.txt
```

待核声明:

- DeepMind 称量子计算机可把模拟成本降到十分之一
- 成本降低依赖高效算法

## 步骤3 找一手来源并验号

一手来源URL: [待填]
号-题-日期一致: [待填]
as_of: [待填]

## 步骤4 按问题拆倍率

| 声明 | boundary | old | new | factor=old/new | saving% |
|---|---|---|---|---|---|
| DeepMind 称量子计算机可把模拟成本降到十分之一 | [待填] | [待填] | [待填] | [待填] | [待填] |
| 成本降低依赖高效算法 | [待填] | [待填] | [待填] | [待填] | [待填] |

```bash
python3 -m claimcheck.video_five_step --json --claim '[待填：单条声明]'
```

## 步骤5 四态裁决与台账

裁决: verified / partial / unverified / false / pending（选一，必须给证据或 unresolved）
校验: `python3 -m claimcheck.claim_ledger claimcheck/claim_ledger.py <ledger.json>`
