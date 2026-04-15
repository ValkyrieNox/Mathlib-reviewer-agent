# 04. Reviewer Agent 设计

> Parent: [DESIGN_V2.md](/volume/rhxie/tongwen-research/mathlib-review-agent/DESIGN_V2.md)
> Refines: [03_CLASSIFICATION_SYSTEM_FREEZE.md](/volume/rhxie/tongwen-research/mathlib-review-agent/execution/03_CLASSIFICATION_SYSTEM_FREEZE.md)
> Depends on: [mathlib_rulelib.sqlite3](/volume/rhxie/tongwen-research/mathlib-review-agent/rulelib/mathlib_rulelib.sqlite3)
> Status: reviewer-design freeze draft
> Date: 2026-04-14
> Rule: if this file conflicts with `03_CLASSIFICATION_SYSTEM_FREEZE.md`, this file only wins on reviewer-agent runtime design. If it conflicts with `DESIGN_V2.md`, `DESIGN_V2.md` wins.

## 1. 本文件冻结什么

本文件冻结三件事：

1. reviewer 侧到底保留多少种 scalpel pack 方案
2. 生产 reviewer agent 应该使用哪一个默认 scalpel pack
3. reviewer agent 的职责、输入、执行流程、输出协议

本文件不处理：

- modifier agent 的实现细节
- auto-fix recipe 设计
- 训练 / 蒸馏 / 评测工厂

## 2. 结论先行

### D1. 生产 reviewer 只保留一个 scalpel pack

生产运行时不应同时维护 `10 / 12 / 13 / 15` 四种 reviewer pack。

这些 pack 可以保留在数据库里作为：

- 设计比较产物
- 离线评测产物
- 调参参考产物

但**生产 reviewer contract 只保留一个默认 pack**。

### D2. 推荐的生产 pack 是 `scalpel_13_default`

生产 reviewer 的默认 scalpel pack 应冻结为：

- [scalpel_13_default.json](/volume/rhxie/tongwen-research/mathlib-review-agent/rulelib/40_runtime/reviewer/scalpels/scalpel_13_default.json)

原因是它在 granularity 和 orchestration cost 之间最平衡：

- 比 `15` 更省调度和 prompt 预算
- 比 `10` 保留更多关键边界
- 比 `12` 少做了一次不自然的 `public_api_shape + performance` 合并

### D3. reviewer 运行时实际消费的是一个三件套，而不是只读一份文件

虽然生产只保留一个 scalpel pack，但 reviewer agent 实际运行时要读三类 reviewer 侧材料：

1. `scalpel_13_default`
   - 普通审查主包
2. `reviewer_policy_default`
   - 高层语义 / abstraction / ownership / source-core-bridge 政策包
3. `reviewer_support_default`
   - search / reuse / import verification / workflow 支撑包

这三者一起组成 reviewer runtime bundle。

## 3. “多少种方案比较合理” 的最终判断

### 3.1 设计讨论阶段：保留 3 种候选就够了

合理的候选不是 4 种，也不是 1 种都不比较。

设计阶段只需要比较：

1. `10-slot compact`
2. `13-slot balanced`
3. `15-slot full-fidelity`

`12-slot` 当前不需要作为长期候选，因为它相对于 `13-slot` 没有形成更清晰的产品定位。
它主要是一个中间试验产物。

### 3.2 生产阶段：只保留 1 种

生产阶段只保留：

- `13-slot balanced`

其他 pack 不删除，但不进入 reviewer 的稳定接口，不写进 agent contract，不作为默认运行模式。

## 4. 三种候选方案的比较

| 方案 | 适用场景 | 优点 | 缺点 | 结论 |
|---|---|---|---|---|
| `10-slot compact` | 极端追求低 token / 低 latency | 路由简单、执行快 | 合并过多，容易把 proof/tactic/simp、generalization/typeclass、api/ownership 混成大桶 | 不作为默认方案 |
| `13-slot balanced` | 通用 reviewer 主模式 | 关键边界保留得足够多，执行复杂度仍可控 | 比 `10` 更贵，比 `15` 少部分诊断粒度 | **推荐默认方案** |
| `15-slot full-fidelity` | 离线深审、诊断、规则调试 | 与数据库主分类 1:1 对齐，解释最清楚 | orchestrator 更重，许多 PR 不需要 15 个独立 pass | 不作为默认生产方案 |

## 5. 为什么推荐 `13-slot balanced`

`13-slot balanced` 当前最合理，核心原因有四个。

### 5.1 它只合并了强相关的角度

它只做了两处明显合理的合并：

- `proof_structure + tactic_choice -> proof_work`
- `deprecation_porting_compatibility + meta_automation_pr_hygiene -> compat_meta`

这两组合并在 reviewer 语义上是自然的。

### 5.2 它保留了必须独立判断的几类问题

这些角度如果过早合并，误报和解释成本都会上升：

- `simp_rewrite_normal_form`
- `generalization_hypothesis_strength`
- `typeclass_instance_design`
- `public_api_shape`
- `abstraction_ownership_source_core_bridge`
- `performance_transparency`

### 5.3 它比 `15-slot` 更适合 V1 reviewer

V1 reviewer 的主要风险不是“查得不够细”，而是：

- 找到太多低信号问题
- 同一问题从多个角度重复输出
- orchestration 太复杂，导致输出不稳定

`13-slot` 比 `15-slot` 更适合先做稳定 reviewer。

### 5.4 它比 `10-slot` 更适合后续 modifier 对接

如果 reviewer 过早把多个角度合成大桶，后面的 modifier 很难判断：

- 这是 proof restructuring 问题
- 还是 simp normal form 问题
- 还是 typeclass / generalization 问题

`13-slot` 留下了足够细的语义边界，方便以后把 finding 映射给 modifier。

## 6. 生产 reviewer 的固定 runtime bundle

生产 reviewer 应固定消费下面三份运行时包：

### 6.1 主 scalpel pack

- [scalpel_13_default.json](/volume/rhxie/tongwen-research/mathlib-review-agent/rulelib/40_runtime/reviewer/scalpels/scalpel_13_default.json)

包含 13 个 slot：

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

### 6.2 reviewer policy pack

- [reviewer_policy_default.json](/volume/rhxie/tongwen-research/mathlib-review-agent/rulelib/40_runtime/reviewer/policy/reviewer_policy_default.json)

用途：

- 做高层 abstraction / ownership / source-core-bridge 审查
- 做 API 形态和结构性判断的最后一跳
- 作为高层“否决 / 升级”依据，而不是普通 lint 来源

### 6.3 reviewer support pack

- [reviewer_support_default.json](/volume/rhxie/tongwen-research/mathlib-review-agent/rulelib/40_runtime/reviewer/support/reviewer_support_default.json)

用途：

- search-before-prove
- existing API lookup
- import / reuse / workflow 支撑

注意：support pack 不能直接变成 finding，它只能作为 reviewer 的证据补强或检索动作指南。

## 7. reviewer agent 的目标与非目标

### 7.1 目标

reviewer agent 的目标是：

- 对变更做 rule-grounded 审查
- 输出高信号、可解释、可定位的 findings
- 按 severity / confidence 排序
- 为后续 modifier 留下结构化、可路由的 finding 结果

### 7.2 非目标

reviewer agent 当前不负责：

- 全局数学正确性证明
- 发现所有可能的最优抽象
- 自动重构或自动修复
- 对每条 taste rule 都发表评论
- 把 workflow/support guidance 当作最终 finding 直接输出

## 8. reviewer agent 的总体结构

建议 reviewer V1 采用：

- 一个 `Reviewer Orchestrator`
- 一个固定的 `13-slot reviewer pack`
- 一个 `policy pass`
- 一个 `support retrieval layer`
- 一个 `finding dedupe + ranking layer`

### 8.1 先不要做 13 个独立常驻 agent

V1 不建议一开始就做 13 个完全独立、长期存在的 reviewer 子 agent。

更合理的方式是：

- 先做一个 orchestrator
- 13 个 slot 先作为 13 个逻辑 pass / review lens
- 后续如果发现某些 slot 足够稳定，再把它们外提成独立 worker

这样能减少：

- prompt 管理复杂度
- 结果去重成本
- 多 agent 协调噪音

## 9. reviewer agent 的输入协议

reviewer agent 至少需要这些输入：

1. `diff / patch`
   - Git diff 或文件级 patch
2. `changed_files`
   - 变更文件列表
3. `file_contents`
   - 受影响文件的当前全文
4. `base_context`
   - 必要时的旧版本上下文
5. `reviewer_runtime_bundle`
   - `scalpel_13_default + reviewer_policy_default + reviewer_support_default`
6. `repo_access_tools`
   - 本地搜索、读文件、必要的符号检索能力

可选输入：

- PR title / body
- commit message
- 用户指定的重点审查角度

## 10. reviewer agent 的执行流程

### Stage 0. Intake

收集：

- diff
- changed files
- 文件全文
- 受影响 declaration 列表
- import 变化
- public API 变化信号

### Stage 1. Structural Analysis

从 diff 中抽取结构信号：

- 是否新增 declaration
- 是否新增 public theorem / def / instance
- 是否改动 import
- 是否改动 docstring
- 是否改动 proof body
- 是否改动 typeclass / instance
- 是否改动 notation / coercion / companion lemma

这一步的产物是 `review_signals`。

### Stage 2. Slot Routing

根据 `review_signals` 决定本次要跑哪些 slot。

不是每个 PR 都完整跑 13 个 slot。

路由原则：

- `surface_style` 基本常开
- `documentation` 在 docstring / header / 注释变化时强开
- `file_import_namespace_home` 在 import / namespace / file placement 变化时强开
- `proof_work` 在 proof body 变化时强开
- `simp_rewrite_normal_form` 在 `simp` / `rw` / normal form 变化时强开
- `generalization_hypothesis_strength` 在 theorem statement / assumptions 变化时强开
- `typeclass_instance_design` 在 instance / typeclass 变化时强开
- `existing_api_reuse_search` 在新增 theorem / helper / duplicated code 风险时强开
- `public_api_shape` 在新增 public API 时强开
- `abstraction_ownership_source_core_bridge` 在结构性重写、包装层、bridge 层变化时强开
- `performance_transparency` 在 reducibility / transparency / heavy computation 风险时强开
- `compat_meta` 在 deprecation / porting / meta / review-hygiene 变化时强开

### Stage 3. Rule Retrieval

对每个被选中的 slot，从 rule lib 中检索候选规则，而不是把整个 pack 全塞进 prompt。

推荐检索逻辑：

1. 先按 `slot_key` 限定候选集
2. 再按这些因素排序：
   - `official_basis`
   - `severity_default`
   - `primary_source_layer`
   - `trigger_signals` 是否命中
   - 与 diff / declaration 的 lexical overlap
   - `secondary_review_angles` 是否补强命中
3. 每个 slot 只取 top-K 规则进入本轮审查

### Stage 4. Slot Review

每个 slot 都回答同一类问题：

- 当前变更是否触发了该角度下的规则
- 是否有具体、可定位、可解释的问题
- 这个问题是 hard finding 还是 soft suggestion
- 是否需要引用 support retrieval 进一步验证

### Stage 5. Support Retrieval

只有在这些情况下才调用 support pack 指导检索：

- 怀疑存在已有 API 可复用
- 怀疑 theorem / helper 在库中已存在
- 怀疑 import 不精确
- 怀疑 declaration 不在 canonical home

support retrieval 的结果只能作为：

- finding 的证据
- finding 的置信度提升
- finding 的抑制依据

不能单独直接输出成 finding。

### Stage 6. Policy Pass

在普通 slot review 之后，再做一轮 policy pass。

policy pass 只看：

- abstraction / ownership / source-core-bridge
- 大的 API 形态问题
- 包装层 / bridge 层是否合理
- 是否出现“看似通过 style，但整体结构不对”的情况

policy pass 的职责不是补充大量小意见，而是：

- 发现高层结构性问题
- 对前面 findings 做升级 / 合并 / 否决

### Stage 7. Finding Merge and Ranking

这一步要做三件事：

1. 跨 slot 去重
2. 合并同一根因的 findings
3. 按 severity / confidence / user impact 排序

排序优先级建议：

1. 官方 hard rule 且有明确局部证据
2. 高价值结构性问题
3. 高频社区规则支持的问题
4. taste / soft suggestion

### Stage 8. Output Rendering

最终输出应只保留高信号 findings。

不应出现：

- 同一问题重复说三次
- 每个 slot 都机械吐一条
- 无法定位、无法解释、无法行动的评论

## 11. reviewer finding 的结构

reviewer agent 输出的 finding 至少应包含：

```json
{
  "finding_id": "F-...",
  "slot_key": "proof_work",
  "severity": "high|medium|low",
  "confidence": "high|medium|low",
  "rule_ids": ["CR-..."],
  "policy_rule_ids": ["CR-..."],
  "title": "short finding title",
  "rationale": "why this is a problem",
  "evidence": {
    "file": "Mathlib/...",
    "line_hint": 123,
    "snippet_summary": "..."
  },
  "suggested_action": "what should change",
  "modifier_class_hint": "safe_fix|guarded_fix|manual_only|none"
}
```

其中：

- `rule_ids` 用于追溯到 canonical rules
- `policy_rule_ids` 用于记录高层策略依据
- `modifier_class_hint` 用于以后接 modifier agent

## 12. finding 输出阈值

reviewer 不能变成“凡触发规则就评论”。

### 12.1 应输出的 finding

满足以下条件时才应输出：

- 有具体局部证据
- 能定位到文件 / declaration / proof block
- 能清楚说明为什么是问题
- 能给出明确改进方向

### 12.2 应压制的 finding

以下情况应压制或降格：

- 只是弱 taste 偏好，没有具体害处
- 只是 support guideline，没有直接证据
- 存在规则但不确定是否适用当前 domain
- 高层 policy 只有模糊直觉，没有明确结构理由

### 12.3 单个 PR 的 finding 数控制

V1 reviewer 应限制输出上限。

建议：

- 默认只输出最重要的 `5-10` 条 finding
- 其余内容进入 internal notes，而不是直接评论给用户

## 13. reviewer 与未来 modifier 的接口关系

reviewer agent 自己不改代码，但它的输出必须天然支持 modifier。

因此 reviewer finding 里必须保留：

- `rule_ids`
- `modifier_class_hint`
- 受影响文件 / 行 / declaration
- 建议动作

后续 modifier 只需要读取 reviewer finding 和对应的 canonical rules，就能决定：

- 是否可以自动修
- 需要 guarded patch
- 还是只能给人工建议

## 14. 实施建议

### 14.1 V1 的最小可行实现

V1 reviewer 只做：

1. 单 orchestrator
2. 固定 `scalpel_13_default`
3. 固定 `reviewer_policy_default`
4. 固定 `reviewer_support_default`
5. diff-driven slot routing
6. structured finding output

### 14.2 V1 不做的事

V1 不做：

- 13 个独立 reviewer worker 常驻并发
- 多 pack 动态切换
- 自动评论全量生成
- 复杂 memory / self-play / reflection loops

### 14.2 为什么这样最合理

因为当前最关键的不是把 reviewer 做得“像一个复杂 agent 系统”，而是先把三件事做稳：

- 找对规则
- 找准触发点
- 输出少而准的 finding

## 15. 最终冻结结论

冻结如下：

1. 生产 reviewer 只保留 **一个** scalpel pack。
2. 这个 pack 定为 `scalpel_13_default`。
3. reviewer runtime bundle 固定为：
   - `scalpel_13_default`
   - `reviewer_policy_default`
   - `reviewer_support_default`
4. reviewer V1 采用：
   - 单 orchestrator
   - diff-driven slot routing
   - policy pass
   - support retrieval
   - structured findings
5. 其余 `10 / 12 / 15` pack 保留为数据库和评测产物，不进入生产 reviewer contract。
