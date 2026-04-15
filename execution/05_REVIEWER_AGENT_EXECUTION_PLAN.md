# 05. Reviewer Agent 完整执行方案

> Parent: [DESIGN_V2.md](/volume/rhxie/tongwen-research/mathlib-review-agent/DESIGN_V2.md)
> Refines: [04_REVIEWER_AGENT_DESIGN.md](/volume/rhxie/tongwen-research/mathlib-review-agent/execution/04_REVIEWER_AGENT_DESIGN.md)
> Depends on: [mathlib_rulelib.sqlite3](/volume/rhxie/tongwen-research/mathlib-review-agent/rulelib/mathlib_rulelib.sqlite3)
> Status: reviewer-execution freeze draft
> Date: 2026-04-14
> Rule: if this file conflicts with `04_REVIEWER_AGENT_DESIGN.md`, this file only wins on concrete reviewer execution and runtime contract. If it conflicts with `DESIGN_V2.md`, `DESIGN_V2.md` wins.

## 1. 本文件冻结什么

本文件冻结 reviewer agent 的完整执行方案：

1. reviewer 的真实输入形态
2. reviewer 的运行模式
3. reviewer 的系统结构与模块边界
4. reviewer 的输入输出 contract
5. reviewer 的执行阶段、排序逻辑、产物格式
6. reviewer 的离线评测与后续实施顺序

## 2. 已冻结的前提

本文件建立在以下前提之上：

1. 生产 reviewer 只保留一个 scalpel pack。
2. 这个 pack 已冻结为 `scalpel_13_default`。
3. reviewer runtime bundle 固定为：
   - [scalpel_13_default.json](/volume/rhxie/tongwen-research/mathlib-review-agent/rulelib/40_runtime/reviewer/scalpels/scalpel_13_default.json)
   - [reviewer_policy_default.json](/volume/rhxie/tongwen-research/mathlib-review-agent/rulelib/40_runtime/reviewer/policy/reviewer_policy_default.json)
   - [reviewer_support_default.json](/volume/rhxie/tongwen-research/mathlib-review-agent/rulelib/40_runtime/reviewer/support/reviewer_support_default.json)

## 3. reviewer 的目标函数

reviewer agent 的目标函数不是“尽量少说”，也不是“尽量多说”，而是：

> **在准确优先的前提下，尽可能多地产出独立、可定位、可解释、可行动的高信号 findings。**

所以 reviewer 的运行原则应当是：

- internal recall 尽量高
- public emission 严格控质

也就是：

1. 内部候选可以多找
2. 外部输出必须严格验证
3. 允许输出比 `04` 中更丰富的 findings
4. 但不允许为了“多”而输出低证据、低可执行性的建议

## 4. reviewer 的真实输入形态

你给出的真实输入样式是：

- `/volume/rhxie/tongwen-research/mathlib_dataset/prs_04000_to_04999/pr_4000.json`
- `/volume/rhxie/tongwen-research/mathlib_dataset/prs_04000_to_04999/pr_4000.diff`

基于样例检查，PR JSON 至少包含：

- PR 基本元数据：`number`, `title`, `body`, `state`, `author`, `baseRefName`, `headRefName`, `createdAt`, `updatedAt`
- 评论与 review：`comments.nodes`, `reviews.nodes`
- review threads：`reviewThreads.nodes`, `reviewThreadsEnriched`
- 历史事件：`timelineItems.nodes`
- commit 历史：`commits.nodes`
- labels, crossReferences 等附加上下文

样例 diff 是标准 unified diff，可直接抽出：

- changed files
- hunks
- additions / deletions
- 文件级路径
- diff 邻域上下文

## 5. reviewer 的两种运行模式

reviewer 应当从一开始就支持两种模式。

### 5.1 Dataset Mode

输入只有：

- `pr_x.json`
- `pr_x.diff`

用途：

- 离线开发
- 批量评测
- 与历史 review 线程做对比
- prompt / routing / ranking 调参

约束：

- 没有完整 repo 语义上下文
- 不能稳定做全局搜索
- 对 `existing_api_reuse_search`、`canonical home`、全局 import 精度的判断会弱一些

### 5.2 Repo-Connected Mode

输入除了 `json + diff`，还额外具备：

- 当前仓库文件读取能力
- 必要的 repo 搜索能力
- declaration / import / symbol 辅助定位能力

用途：

- 生产 reviewer
- 高精度 existing-API / canonical-home / import / ownership 判断

结论：

- **Dataset Mode 用来开发和评测 reviewer**
- **Repo-Connected Mode 用来真正上线 reviewer**

## 6. reviewer 的核心系统结构

reviewer V1 应拆成 8 个模块，而不是做成一段大 prompt。

### M1. Input Adapter

职责：

- 读取 `pr_x.json`
- 读取 `pr_x.diff`
- 组装统一的 `PRReviewCase`

### M2. Diff Parser

职责：

- 解析 unified diff
- 得到文件级 patch、hunk、增删统计、修改片段邻域
- 猜测受影响 declaration 和结构性信号

### M3. Signal Extractor

职责：

- 从 diff 和 PR metadata 中抽 `review_signals`
- 判断本次变更更像：
  - style cleanup
  - proof patch
  - API 变更
  - typeclass / instance 变更
  - porting / deprecation 变更
  - 大型结构重写

### M4. Rule Retriever

职责：

- 从 rule lib 中按 slot 检索候选 canonical rules
- 同时加载必要的 policy / support rules

### M5. Slot Reviewer

职责：

- 对每个被路由到的 slot 做候选 finding 生成
- 形成 `candidate findings`

### M6. Support Resolver

职责：

- 在需要时执行 search-before-prove / API reuse / import verification / home lookup 等支撑动作
- 只做证据补强，不单独产出 finding

### M7. Policy Reviewer

职责：

- 跑 abstraction / ownership / source-core-bridge / API 形态的高层检查
- 对 candidate findings 做升级、合并、否决

### M8. Finding Merger / Ranker / Renderer

职责：

- 去重
- 聚合
- 排序
- 生成结构化输出和最终 reviewer 文本输出

## 7. reviewer 的统一输入对象

建议把 `json + diff` 先规范化成一个统一对象：

```json
{
  "pr_id": 4000,
  "title": "...",
  "body": "...",
  "author": "...",
  "base_ref": "master",
  "head_ref": "...",
  "labels": ["..."],
  "is_draft": false,
  "commits": [...],
  "historical_comments": [...],
  "historical_reviews": [...],
  "historical_review_threads": [...],
  "diff": {
    "raw": "...",
    "files": [...]
  },
  "mode": "dataset|repo_connected"
}
```

这里有一个关键判断：

- `historical_comments / reviews / threads` 在生产 reviewer 中不是必需输入
- 但在离线开发与评测中非常有价值，因为它们可以当作银标注比较对象

## 8. reviewer 的运行哲学

### 8.1 广筛 + 严审

为了满足“准确基础上尽可能多”，reviewer 不应采用“先窄后窄”的极保守设计，而应采用：

1. 广筛候选
2. 严格验证
3. 只输出通过验证的 findings

### 8.2 全量轻扫 + 路由深审

不是每次只看几个 slot，也不是每次把 13 个 slot 全部重跑到最深。

正确策略是：

1. 13 个 slot 先做一轮轻量 skim
2. 根据 `review_signals` 和 skim 结果决定 deep-review slots
3. 对 deep-review slots 做更强的规则检索和证据验证

这样既能保 recall，也不会把所有 slot 都跑到同样昂贵。

## 9. 13-slot reviewer 的实际运行方式

### 9.1 13 个 slot 全部存在

生产 bundle 仍是 13 个 slot：

1. `surface_style`
2. `naming`
3. `documentation`
4. `file_import_namespace_home`
5. `proof_work`
6. `simp_rewrite_normal_form`
7. `generalization_hypothesis_strength`
8. `typeclass_instance_design`
9. `existing_api_reuse_search`
10. `public_api_shape`
11. `abstraction_ownership_source_core_bridge`
12. `performance_transparency`
13. `compat_meta`

### 9.2 但每次执行分两层

#### Layer A. Skim Pass

13 个 slot 都跑，但每个 slot：

- 只看轻量 signals
- 只取少量 top rules
- 只生成粗候选

#### Layer B. Deep Pass

只对命中的重点 slot 深审：

- 取更多规则
- 读更多局部上下文
- 必要时调用 support resolver
- 生成可输出 findings

## 10. Signal Extractor 要抽什么

Signal extractor 至少抽以下信号：

### File-Level Signals

- changed file path
- additions / deletions
- hunk count
- 是否新增文件
- 是否只有 imports 改动
- 是否有 docstring / header 改动
- 是否有 instance / class / theorem / def 关键字变化

### Syntax/Keyword Signals

- `simp`, `rw`, `erw`, `change`, `rfl`
- `instance`, `class`, `inferInstance`, `priority`
- `namespace`, `_root_`, `open`, `import`
- `_iff`, `_apply`, notation, coercion
- `deprecated`, `#align`, porting note

### PR-Level Signals

- title 是否包含 `fix`, `port`, `refactor`, `cleanup`
- labels 是否包含 `mathlib-port`
- body 是否声明依赖 PR 或 porting 背景
- commit history 是否显示大规模机械迁移

### Review-History Signals

仅在 dataset/eval 中使用：

- 该 PR 历史上是否已有 reviewer thread
- 历史 reviewer 关切集中在哪个文件和哪种问题

注意：历史 review 只能用于离线评测或 error analysis，**不能在生产 reviewer 中泄漏成当前审查结论**。

## 11. slot routing 规则

### 11.1 Always-on skim slots

以下 slot 默认总要进行 skim：

- `surface_style`
- `documentation`
- `proof_work`
- `compat_meta`

因为它们在 Lean / Mathlib diff 中命中率高，且轻扫成本低。

### 11.2 Signal-driven deep slots

以下 slot 在相关信号出现时强开 deep review：

- `naming`
  - 新增 declaration
  - 旧名改名
  - companion lemma 变化

- `file_import_namespace_home`
  - import 改动
  - namespace 改动
  - 文件移动 / 新 declaration 归属变化

- `simp_rewrite_normal_form`
  - `simp`, `rw`, `erw`, `change`, `simp only` 出现

- `generalization_hypothesis_strength`
  - theorem statement 变化
  - 参数 / assumptions 变化

- `typeclass_instance_design`
  - `instance`, `class`, inferInstance 相关变化

- `existing_api_reuse_search`
  - 新增 helper / theorem / wrapper
  - 大量重复样式片段

- `public_api_shape`
  - 新 public theorem / def / notation / coercion

- `abstraction_ownership_source_core_bridge`
  - source/core/bridge 层改动
  - wrapper / packaging / recursive 结构重写

- `performance_transparency`
  - reducibility / transparency / computational footprint 风险

### 11.3 Promotion rule

某个 slot 即使起初只被轻扫命中，也可以在以下情况下提升到 deep pass：

- skim 发现高置信候选
- 其他 slot 指向它作为 secondary angle
- policy pass 需要它补证据

## 12. Rule Retriever 的 contract

对每个 slot，Rule Retriever 都不应把整个 pack 原样塞给模型。

正确做法是：

1. 先按 `slot_key` 限定主候选集
2. 再按以下因素排序：
   - `official_basis`
   - `severity_default`
   - `confidence_class`
   - `trigger_signals` 命中度
   - 与 diff / snippet / file path 的 lexical overlap
   - `primary_domain_scope` 是否匹配
   - `secondary_review_angles` 是否补强
3. 输出分层候选：
   - `primary_rules_top_k`
   - `secondary_rules_top_k`
   - `policy_rules_top_k`
   - `support_rules_top_k`

推荐的默认值：

- skim: `top_k = 6`
- deep review: `top_k = 12`
- policy pass: `top_k = 8`

## 13. Slot Reviewer 应该怎样工作

每个 slot reviewer 都应产出同一种内部对象：`CandidateFinding`。

它要回答的不是“这个 rule 讲了什么”，而是：

- 当前 diff 是否真正触发了这个 rule
- 触发位置在哪里
- 证据够不够强
- 是否需要 support resolver 补证据
- 这条问题是否值得输出

### 13.1 CandidateFinding 的最低字段

```json
{
  "candidate_id": "CF-...",
  "slot_key": "proof_work",
  "rule_ids": ["CR-..."],
  "severity": "high|medium|low",
  "confidence": "high|medium|low",
  "file": "Mathlib/...",
  "line_hint": 123,
  "evidence_kind": "diff_only|diff_plus_context|repo_search_backed",
  "summary": "...",
  "rationale": "...",
  "suggested_action": "...",
  "needs_support_resolution": true,
  "needs_policy_review": false,
  "status": "draft|validated|suppressed"
}
```

## 14. Support Resolver 的边界

Support Resolver 只在以下问题上参与：

- existing API reuse
- theorem / lemma 是否已存在
- import 是否明显不精确
- declaration 是否疑似不在 canonical home

它输出的是：

- `support evidence`
- `support uncertainty`
- `candidate suppression reason`

它不能单独生成 finding。

## 15. Policy Reviewer 的边界

Policy Reviewer 只看高层问题：

- abstraction 是否正确
- ownership 是否正确
- source-facing / core / bridge 边界是否合理
- public API 的组织是否明显失真

它的动作只有三种：

1. 升级一个 existing candidate
2. 合并多个 candidate 到一个更高层 finding
3. 生成少量新的高层 finding

它不负责补充大量表层 style 评论。

## 16. 准确优先、同时尽量多的具体实现办法

要同时满足“准”和“多”，推荐冻结以下策略。

### 16.1 内部候选不限太死

不要过早把内部候选截成很小的数。

建议：

- 每个 deep slot 可保留 `3-8` 个候选
- 汇总后再统一去重和压制

### 16.2 输出阈值分层

- `high confidence + clear evidence`：应输出
- `medium confidence + actionable`：通常输出
- `low confidence + weak evidence`：默认压制

### 16.3 不设死板的小上限

不要硬性规定“每个 PR 只能有 5 条 finding”。

更合理的是：

- 默认目标区间 `6-12`
- 如果某个 PR 确实有更多独立高质量问题，可以超过这个区间
- 但不能因为想“多”而让相近问题重复输出

### 16.4 根因优先去重

两个 finding 只要根因相同，就应合并。

例如：

- `proof_work` 说 proof 结构过碎
- `simp_rewrite_normal_form` 说局部 rewrite 混乱

如果本质都是“proof organization 不佳导致 rewrite 噪声”，可以合并成一个主 finding，并在 rationale 中保留两个角度。

## 17. reviewer 的最终输出 contract

reviewer 最终应同时产出三层结果。

### 17.1 Internal Trace

给系统自身使用：

- routing trace
- candidate list
- suppression reasons
- support evidence
- policy adjustments

### 17.2 Structured Findings

给后续 modifier / evaluation 使用：

```json
{
  "pr_id": 4000,
  "mode": "dataset",
  "findings": [
    {
      "finding_id": "F-...",
      "slot_key": "typeclass_instance_design",
      "severity": "high",
      "confidence": "high",
      "rule_ids": ["CR-..."],
      "policy_rule_ids": [],
      "file": "Mathlib/Init/Algebra/Order.lean",
      "line_hint": 172,
      "title": "incorrect instance introduction",
      "rationale": "...",
      "suggested_action": "...",
      "modifier_class_hint": "manual_only"
    }
  ]
}
```

### 17.3 Human Review Rendering

给最终人类阅读的审查文本：

- findings 按严重性排序
- 每条 1 个核心标题 + 1 段理由 + 1 个建议动作
- 不输出内部置信度推理细节

## 18. reviewer 的评测设计

当前数据集天生适合 reviewer 的离线评测。

### 18.1 可以拿什么做银标注

- `reviewThreadsEnriched`
- `reviews.nodes`
- `comments.nodes`

其中最有价值的是：

- file-anchored review threads
- 明确指出问题的 inline comments

### 18.2 评测不应做什么

不能把“没被历史 reviewer 提到”直接当作错误。

因为：

- 历史 reviewer 可能漏看
- reviewer 风格不同
- 有些 PR 是快速通过

### 18.3 更合理的评测指标

建议至少评测：

1. `thread hit rate`
   - 是否命中了历史 reviewer 提过的问题文件和主题
2. `path overlap precision`
   - finding 的路径是否和真实 review thread 对齐
3. `topic overlap`
   - finding 的角度是否和历史问题语义接近
4. `false positive audit`
   - 人工抽检 reviewer 新增 findings 的质量
5. `suppression quality`
   - 是否成功压住了低价值重复评论

## 19. reviewer 的实施顺序

### Phase 1. Input Normalization

先实现：

- `PRReviewCase` schema
- PR JSON parser
- unified diff parser
- file/hunk model

### Phase 2. Rule Access Layer

实现：

- 读取 `scalpel_13_default`
- 读取 policy/support packs
- slot-based rule retrieval

### Phase 3. Signal and Routing

实现：

- signal extractor
- skim routing
- deep-pass promotion

### Phase 4. Candidate Generation

实现：

- 13-slot skim reviewers
- deep reviewers
- candidate schema

### Phase 5. Support + Policy

实现：

- support resolver
- policy reviewer
- candidate suppression / promotion

### Phase 6. Merge and Render

实现：

- dedupe
- ranking
- structured JSON output
- human-readable review output

### Phase 7. Offline Eval Harness

实现：

- 对接 `reviewThreadsEnriched`
- 批量跑 dataset PRs
- 输出评测报告

## 20. 当前最推荐的 V1 落地范围

如果现在立刻开始实现，最合理的 V1 范围是：

1. 只做 Dataset Mode
2. 单 orchestrator
3. `13-slot skim + routed deep pass`
4. 先实现 6 个高价值 slot 的 deep reviewer：
   - `proof_work`
   - `simp_rewrite_normal_form`
   - `generalization_hypothesis_strength`
   - `typeclass_instance_design`
   - `public_api_shape`
   - `compat_meta`
5. 其他 slot 先做 skim + limited deep
6. 产出 structured findings + markdown rendering
7. 接上 review thread 离线评测

这样最符合现在的目标：

- 尽快做出可跑 reviewer
- 尽快拿真实 PR 数据做误报分析
- 为下一步 repo-connected 生产 reviewer 留好接口

## 21. 最终冻结结论

冻结如下：

1. reviewer 的真实输入基线是：`pr_x.json + pr_x.diff`。
2. reviewer 必须同时支持：
   - `dataset mode`
   - `repo_connected mode`
3. reviewer 的目标函数是：
   - **准确优先，内部高 recall，外部高质量输出**
4. reviewer 的运行策略冻结为：
   - `13-slot all-skim + signal-driven deep review`
5. reviewer 的结构冻结为 8 个模块：
   - input adapter
   - diff parser
   - signal extractor
   - rule retriever
   - slot reviewer
   - support resolver
   - policy reviewer
   - finding merger/ranker/renderer
6. reviewer 的输出冻结为三层：
   - internal trace
   - structured findings
   - human review rendering
7. 实施顺序冻结为：
   - 先做 Dataset Mode reviewer
   - 再做 offline eval
   - 最后升级到 repo-connected reviewer
