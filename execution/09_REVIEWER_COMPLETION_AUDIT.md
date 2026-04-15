# 09. Reviewer Completion Audit

## 1. 本文件回答的问题

现在 reviewer 已经不是最初的 V1 baseline，但也还没有达到“我们设想中的 reviewer 构建已经全部完成”的状态。

本文件专门回答两个问题：

1. reviewer-only 范围内，哪些构件已经完成
2. reviewer-only 范围内，哪些构件还只是部分完成，或根本还没完成

这里先不讨论 modifier。

## 2. 结论先行

结论是：

- reviewer 的核心骨架已经完成，并且经过了第一轮 batch-eval 驱动的精度调优
- reviewer 的“可用主形态”已经建立起来
- 但 reviewer 的终局形态还没有全部完成

所以答案不是 “还只是设计稿”，也不是 “已经彻底封顶”。

更准确地说：

- `reviewer baseline + batch eval + first tuning freeze` 已完成
- `reviewer highest-form construction` 仍未全部完成

## 3. 已完成的 reviewer 构件

### 3.1 固定 runtime 形态

已完成：

- 固定 `13-slot balanced` reviewer pack
- 固定 support pack
- 固定 policy pack

并且没有偏离“生产只保留一个主 scalpel pack”的冻结结论。

### 3.2 dataset-mode 主执行链

已完成：

- input normalization
- unified diff parsing
- signal extraction
- 13-slot routing
- runtime rule retrieval
- slot-level candidate generation
- support retrieval
- merge / ranking / rendering
- 单 PR CLI

### 3.3 批量评测闭环

已完成：

- batch eval module
- batch eval CLI
- aggregate report
- per-slot aggregate metrics
- false-negative audit queue
- false-positive audit queue
- duplicate-pressure audit

### 3.4 第一轮 reviewer precision tuning

已完成：

- naming heuristic 收紧
- typeclass reviewer 从逐条 instance spam 改为 file-level design finding
- root-cause dedupe
- `related_line_hints` 写入 finding contract
- stale porting-note / maintenance-comment reviewer heuristic

### 3.5 评测侧的两层形态

已完成：

- heuristic evaluation
- optional LLM semantic judge

并且现在单 PR CLI 和 batch eval CLI 都可以显式选择：

- `--evaluation-mode heuristic`
- `--evaluation-mode llm`

## 4. 部分完成的 reviewer 构件

这些不是没有做，而是还没有达到“我们设想中的强形态”。

### 4.1 Support Retrieval

现在已经有：

- LeanSearch HTTP client
- retrieval-backed support evidence
- existing API / public API / typeclass / proof-related retrieval hooks

但还只是部分完成，因为：

- 还没有 MCP-first 接线
- retrieval query formulation 还比较浅
- retrieval 对 finding 的抑制与升级逻辑还不够强

### 4.2 Policy Reviewer

现在已经有 policy pack 接入和少量 policy-sensitive finding。

但还只是部分完成，因为：

- abstraction / ownership / source-core-bridge 的高层 policy pass 还不够强
- 还没有形成真正独立、稳定的结构性 policy reviewer

### 4.3 Slot Reviewer Depth

现在的 reviewer 已经不是纯浅扫。

但还只是部分完成，因为：

- 有些 slot 仍然主要靠 diff-local heuristic
- theorem generalization / API shape / abstraction reasoning 还不够深
- 对“大 PR 里的真正结构性错误” recall 还不够高

### 4.4 Eval Harness Quality

现在 batch eval 已经足够支持调优。

但还只是部分完成，因为：

- 还没跑更大规模 benchmark
- 还没形成更稳定的 error taxonomy
- LLM judge 只是可用，还没成为常规批量评测基线

## 5. 还没有完成的 reviewer 构件

### 5.1 Repo-Connected Reviewer Mode

这在设计里明确存在，但当前仍未实现。

当前 reviewer 仍以 dataset mode 为主：

- `pr_x.json`
- `pr_x.diff`

repo-connected mode 需要的这些还没落地：

- changed files 全文读取
- base context 获取
- repo search / symbol search 的直接接入
- 非 dataset 输入适配

### 5.2 MCP-First LeanSearch Integration

LeanSearch 现在已经可用，但 reviewer 仍主要依赖本地 HTTP client。

MCP-first 路径还没完成：

- capability detection
- MCP 优先、HTTP fallback 的统一接线
- reviewer 内部 retrieval abstraction 的再收敛

### 5.3 Strong Semantic Existing-API / Abstraction Review

这还是当前 reviewer 最大的未完成块之一。

典型还没做透的能力：

- “为什么不直接定义成已有 canonical construction”
- “这里其实已经有更标准的 API surface”
- “这不是局部 style 问题，而是整体 abstraction 路径不对”

也就是说：

- existing API reuse
- public API shape
- abstraction / ownership

这三块还没有到我们设想中的最强形态。

### 5.4 Large Mechanical PR Recall

当前 reviewer 对大型机械 PR 已经比 baseline 好很多，但还没有完成。

仍然明显偏弱的主题包括：

- “remove this”
- stale cleanup comment removal
- broad semantic wrong-change detection
- large batch edits 中真正关键的一两个 structural mistakes

## 6. 当前 reviewer 最真实的定位

截至现在，reviewer 最准确的定位是：

`一个已经完成主骨架、已有 batch-eval 和 first tuning freeze、能够继续向强 reviewer 收敛的高质量 baseline`

而不是：

- 纯设计稿
- 只能 demo 的原型
- 已经全部完成的终局 reviewer

## 7. 如果只看 reviewer，下一阶段最合理的方向

在不切到 modifier 的前提下，reviewer-only 最合理的下一阶段是：

1. stronger semantic retrieval and reuse reasoning
2. stronger structural / abstraction / API-shape review
3. repo-connected reviewer mode
4. MCP-first LeanSearch 接线
5. 更大规模 batch-eval + error taxonomy

## 8. 一句话结论

reviewer 的核心构建已经大体完成，但 reviewer-only 的最高形态并没有全部完成；如果严格按我们原设想审计，当前状态应判定为：

`core reviewer complete, tuned reviewer operational, highest-form reviewer incomplete`
