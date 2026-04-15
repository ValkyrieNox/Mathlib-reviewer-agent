# 07. Reviewer Batch Eval and Tuning Plan

## 1. 本文件解决什么

在 reviewer V1 dataset-mode baseline 已经可运行的前提下，这一步不再重谈 runtime bundle、slot 设计或输入契约，而是补齐下一阶段最缺的能力：

1. 批量运行 reviewer
2. 聚合离线评测结果
3. 系统化暴露误报 / 漏报 / 重复 finding 压力
4. 为后续 reviewer 调优、modifier contract 收敛、repo-connected mode 提供证据基础

这一步严格限定在 Mathlib / Lean / Mathlib style reviewer 语境内，不做泛化 agent 评测平台。

## 2. 为什么当前最该先做这一步

在当前状态下，优先级判断应是：

1. `reviewer 批量评测与误报/漏报调优`
2. `reviewer finding -> modifier action contract`
3. `LeanSearch MCP 化接线`
4. `repo-connected reviewer mode`
5. `modifier agent 的设计与实现`

原因：

- reviewer baseline 已经实现，下一步最自然的是把单 PR 观察升级成 batch-level error analysis。
- modifier 依赖 reviewer finding 质量。如果 reviewer 还没有经过批量误报 / 漏报审视，就过早推进 modifier，会把噪声固化到下游。
- LeanSearch 是否 MCP 化是接线层问题，不会改变“我们现在缺少系统化调优回路”这个核心事实。
- repo-connected mode 是输入形态扩展，不是当前质量瓶颈。

## 3. 当前冻结边界

本阶段继续遵守这些已经冻结的前提：

- reviewer 生产 bundle 仍固定为：
  - `scalpel_13_default`
  - `reviewer_support_default`
  - `reviewer_policy_default`
- reviewer 仍以 dataset mode 为当前主战场。
- 输入仍以 `pr_x.json + pr_x.diff` 为准。
- 历史 review thread 只用于离线评测与 error analysis，不能泄漏到生产审查结论。

## 4. 这一阶段的交付物

应新增两个层面的产物。

### 4.1 代码交付

- 一个 batch eval CLI
- 一个批量聚合模块
- 统一的 reviewer output 写盘 helper

### 4.2 数据交付

每次 batch 运行至少应产出：

- `aggregate.json`
- `report.md`
- 可选 `per_pr/` 标准 reviewer 输出目录

## 5. batch eval 的核心目标函数

这一步不是追求一个单一分数，而是为 reviewer 调优提供可操作证据。

最低要回答：

1. 哪些 PR 上 reviewer 漏掉了历史 thread 指向的问题
2. 哪些 PR 上 reviewer 输出了很多没有对齐历史 thread 的 finding
3. 哪些 slot 的输出最容易变成重复评论
4. 哪些 PR 值得优先做误报审计
5. 哪些 PR 值得优先做漏报审计

## 6. 聚合层必须看的指标

### 6.1 全局指标

- processed PR count
- threaded PR count
- total finding count
- total historical thread count
- micro recall proxy
- micro precision proxy
- duplicate finding count

### 6.2 per-slot 指标

- slot 被 deep-review 的 PR 数
- slot 输出的 finding 数
- slot 对齐到历史 thread 的匹配数
- slot 对应的未命中历史 thread 数

### 6.3 审计优先队列

- false-negative priority PRs
- false-positive priority PRs
- duplicate-pressure PRs
- novel-finding PRs

## 7. 为什么要显式加入 duplicate-pressure 诊断

当前 reviewer V1 已经体现出一个非常现实的风险：

- 某些高敏感 slot，尤其是 `typeclass_instance_design`，可能在一个 PR 中输出多个高度同形的 finding
- 这些 finding 即使局部都“有道理”，在最终审查文本里也可能形成重复噪声

这和 `05_REVIEWER_AGENT_EXECUTION_PLAN.md` 中“根因优先去重”的冻结原则直接相关。

因此 batch eval 不应只看“有没有命中 thread”，还应显式暴露：

- 同 slot
- 同 file
- 同类标题

的重复 finding 压力。

## 8. 这一阶段不做什么

本阶段先不做：

- repo-connected mode
- modifier 自动改写
- LeanSearch MCP 强制替换 HTTP 客户端
- 全自动参数搜索或复杂学习型调优

换句话说，这一步的目标是先把 reviewer 的批量观察面建立起来，而不是一次性把所有后续模块都推进。

## 9. 完成这一步之后的直接受益

完成 batch eval 之后，下一步可以更有依据地推进：

1. reviewer merge / ranking / suppression 调优
2. finding -> modifier action contract 收紧
3. LeanSearch 接线替换的真实收益评估
4. repo-connected reviewer mode 的优先级判断

## 10. 一句话结论

在当前 session 的真实上下文里，最合理的 continuation 不是重开 modifier，也不是改 reviewer 运行模式，而是把 reviewer 的 batch eval 与 error-analysis 回路补齐，让后续所有演化都建立在 Mathlib reviewer 的真实行为证据上。
