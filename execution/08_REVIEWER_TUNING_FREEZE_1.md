# 08. Reviewer Tuning Freeze 1

## 1. 本文件冻结什么

本文件冻结 reviewer V1 baseline 之后的第一轮实证调优结论。

这不是重新设计 reviewer，也不是切换运行模式，而是在以下前提不变的情况下，对当前 dataset-mode reviewer 做精度和去重强化：

- runtime bundle 仍固定为 `13-slot balanced`
- 输入仍是 `pr_x.json + pr_x.diff`
- 评测仍基于历史 `reviewThreadsEnriched` 的离线 proxy
- 语境仍严格限定在 Mathlib / Lean / Mathlib style reviewer

## 2. 这一轮实际做了什么

### 2.1 批量评测闭环落地

新增：

- `src/mathlib_review_agent/reviewer/batch_eval.py`
- `scripts/run_reviewer_batch_eval.py`

批量评测输出：

- `aggregate.json`
- `report.md`
- 可选 `per_pr/` 标准 reviewer 输出目录

### 2.2 评测口径修正

修正了两处会误导调优判断的口径：

1. `false_positive_priority` 不再把没有历史 thread 的 PR 混进去
2. slot-level `matched/finding ratio` 改为按 `matched_finding_count / finding_count` 计算，而不是直接用 thread 数

### 2.3 declaration 检测更接近 Lean / Mathlib 实际写法

`diff_parser.py` 的 declaration regex 现在额外覆盖：

- `nonrec`
- `unsafe`
- `private`
- `scoped`
- `local`
- `noncomputable`

这让 reviewer 对真实 Mathlib declaration header 的覆盖更稳。

### 2.4 naming reviewer 收紧到高精度模式

此前 reviewer 会把：

- namespace 前缀里的 CamelCase
- `SemiRingCat` / `RingCat` 这种 type-level def 名

误判成 naming finding。

现在冻结为：

- theorem / lemma 只检查 local name 是否以 lower-case 开头
- namespace 前缀不参与 theorem/lemma local naming 判断
- 不再对一般 `def` / `abbrev` 机械套 lower-case heuristic

这一步是明显的 precision-first 调优。

### 2.5 typeclass reviewer 从“逐个 instance 报警”改为“按文件聚合 design finding”

此前 reviewer 会对一个文件里一串新 `instance` 逐条输出同形 finding。

现在冻结为：

- 单个 `instance`：仍可输出单条 finding
- 同一文件多个新 `instance`：合并为一个 file-level typeclass design finding
- `class` / `structure` 仍保留独立 typeclass-related declaration finding

这更符合 Mathlib 中对 global inference surface 的实际审查方式。

### 2.6 root-cause dedupe 进入 reviewer merge 层

reviewer merge 现在会做：

- exact dedupe
- nearby dedupe

其中 nearby dedupe 的目标是：

- 同 slot
- 同 file
- 同 summary
- 相邻局部位置

的重复候选只保留一个 root-cause finding。

### 2.7 finding contract 增加 `related_line_hints`

为了解决“去重后丢掉覆盖行集合”的问题，finding 现在保留：

```json
{
  "line_hint": 392,
  "related_line_hints": [392, 398, 404]
}
```

这直接服务于两件事：

1. 离线评测在 dedupe 后仍能按相关行匹配历史 thread
2. 后续 reviewer -> modifier contract 可以保留一个 finding 覆盖的局部 patch 区域

## 3. 本轮调优后的实际效果

我们在以下 threaded subset 上做了 A/B 对照：

- dataset root: `prs_04000_to_04999`
- PR subset: `4000, 4004, 4008, 4009`
- mode: dataset
- retrieval: `--disable-leansearch`

### 3.1 调优前

- total findings: `32`
- micro recall proxy: `0.25`
- micro precision proxy: `0.062`
- duplicate finding count: `21`

### 3.2 调优后

输出目录：

- `outputs/reviewer_batch/prs_04000_to_04999_threaded_4000_4010_tuned_v5`

指标：

- total findings: `22`
- micro recall proxy: `0.292`
- micro precision proxy: `0.136`
- duplicate finding count: `0`

### 3.3 解释

这说明这轮调优不是单纯“少报了所以噪声少”。

实际结果是：

- finding 总量下降
- 重复 finding 压力被基本清空
- precision proxy 明显上升
- recall proxy 没有塌，反而略有上升

因此这轮 reviewer 调优是有效的、方向正确的。

## 4. 当前 reviewer 的更真实状态

截至这一步，reviewer 不再只是“能跑的 baseline”，而是已经具备：

- dataset-scale batch eval
- false positive / false negative audit queue
- duplicate-pressure audit
- root-cause dedupe
- 对 typeclass-heavy PR 更像 Mathlib reviewer 的输出形态

## 5. 仍然明显没解决的地方

当前最突出的剩余问题不是 naming 或重复 instance spam，而是以下两类：

### 5.1 大型机械 PR 的 comment-cleanup / porting-note cleanup recall 仍弱

例如 `pr_4009` 这类大规模 forward-port / cleanup PR，历史 thread 中常见：

- `Remove.`
- `Should also remove the porting note?`
- `Some comments to remove here.`

这些问题很多不是简单 lexical rule 能稳抓到的。

### 5.2 semantic simplification / existing API reasoning 仍偏弱

例如 `pr_4004` 的未命中 thread 仍显示：

- simplification suggestion
- 更 canonical 的 API / construction route

这类问题更依赖 deeper semantic retrieval 与结构推理，而不仅是 diff-local heuristics。

## 6. 这一步之后最合理的下一阶段

在当前状态下，reviewer 侧最合理的下一步优先级是：

1. reviewer 批量误报 / 漏报继续调优
2. reviewer finding -> modifier action contract
3. LeanSearch retrieval 质量继续加强

而不是立刻跳去：

- repo-connected reviewer mode
- modifier agent 自动改写主线

## 7. 一句话结论

reviewer 现在已经从“可运行 V1”推进到“有 batch eval 闭环、能按 Mathlib reviewer 方式压噪并保留 evidence span 的 tuned reviewer baseline”，后续工作应继续围绕 recall 强化与 modifier handoff 收敛，而不是回头重做 reviewer 形态设计。
