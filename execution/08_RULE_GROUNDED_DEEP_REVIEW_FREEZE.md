# 08. Rule-Grounded Deep Review Freeze

> Parent: [05_REVIEWER_AGENT_EXECUTION_PLAN.md](/volume/rhxie/tongwen-research/mathlib-review-agent/execution/05_REVIEWER_AGENT_EXECUTION_PLAN.md)
> Refines: [06_REVIEWER_IMPLEMENTATION_FREEZE.md](/volume/rhxie/tongwen-research/mathlib-review-agent/execution/06_REVIEWER_IMPLEMENTATION_FREEZE.md)
> Status: reviewer-deep-review freeze draft
> Date: 2026-04-15

## 1. 本文件冻结什么

本文件冻结 reviewer 的一个关键中间目标：

> reviewer 在 deep-review slots 上，至少必须做到  
> **rule retrieval + rule-grounded judgment**

也就是：

1. 能从固定 runtime bundle 中检索出当前 slot 相关的 canonical rules
2. 能把这些 rules 和 diff-local context、semantic retrieval 证据一起使用
3. 最终给出的 finding 不是泛泛提醒，而是基于规则的具体判别

本文件不要求 reviewer 已经达到最终 ceiling，也不要求已经实现最高质量的 declaration-level 语义命中。

## 2. 为什么冻结这一层

在当前阶段，reviewer 的最大问题不是“有没有路由到正确 slot”，而是：

- deep slot 触发后仍然主要靠 hand-written heuristics
- rule lib 只是做了 retrieval backing，没有真正参与判别
- finding 常常停留在 generic warning，而不是 rule-grounded judgment

所以当前最重要的里程碑不是直接追求最终命中率，而是先确保 reviewer 真正具备：

- 检索规则
- 应用规则
- 给出有规则依据的判别

## 3. 本轮实现冻结的具体内容

### 3.1 新增共享 LLM client

新增：

- [llm_client.py](/volume/rhxie/tongwen-research/mathlib-review-agent/src/mathlib_review_agent/reviewer/llm_client.py)

用途：

- 统一 reviewer 深审和 LLM judge 的 provider 协议
- 支持 streaming chat completion
- 统一 JSON 提取逻辑

### 3.2 新增 deep slot reviewer

新增：

- [slot_llm.py](/volume/rhxie/tongwen-research/mathlib-review-agent/src/mathlib_review_agent/reviewer/slot_llm.py)

它负责：

1. 只在 deep-review slot 上运行
2. 收集 slot 相关 declaration、diff-local focus regions、retrieved rules、policy rules、support evidence
3. 把这些材料打包成严格的 reviewer prompt
4. 产出结构化 findings

### 3.3 现阶段支持的 deep-review slots

当前进入 rule-grounded deep review 的 slot 包括：

1. `file_import_namespace_home`
2. `simp_rewrite_normal_form`
3. `generalization_hypothesis_strength`
4. `typeclass_instance_design`
5. `existing_api_reuse_search`
6. `public_api_shape`
7. `abstraction_ownership_source_core_bridge`
8. `performance_transparency`

### 3.4 reviewer 运行模式新增

当前 reviewer 支持三种 deep review mode：

1. `heuristic`
   只跑原有 heuristic reviewer
2. `hybrid`
   优先使用 LLM-backed deep review；如果不可用或失败，回退到 heuristics
3. `llm`
   强制要求 deep-review slots 走 LLM-backed review

CLI 已接线：

- [run_reviewer.py](/volume/rhxie/tongwen-research/mathlib-review-agent/scripts/run_reviewer.py)

## 4. 这次 deep review 的判别输入由什么组成

每个 deep slot 的 LLM 判别现在不再只看 slot 名称或 PR metadata，而是联合使用：

1. slot 基本信息
   - `slot_key`
   - routing reasons
   - deep-review score

2. PR 基本信息
   - `title`
   - `body`
   - labels
   - changed files

3. slot 相关 declaration changes

4. diff-local focus regions
   - 按 declaration / heuristic anchor / slot markers 收集局部 hunk

5. retrieved canonical rules
   - `rule_id`
   - title
   - canonical statement
   - official basis
   - trigger signals
   - exceptions

6. policy rules

7. support evidence
   - 例如 LeanSearch semantic retrieval 结果

8. heuristic hints
   - 只作为弱提示，不作为真值

## 5. 这次冻结的关键标准

当前 reviewer 至少要满足下面这个标准：

### S1. 不是只“检索到规则”

仅仅把规则取出来不够。  
reviewer 还必须用这些规则来支持判别。

### S2. finding 必须是具体判断

不允许只输出：

- `needs scrutiny`
- `consider checking this`
- `review this instance carefully`

更合格的 finding 应该是：

- 指向具体 declaration 或具体 hunk
- 说明哪条或哪几条规则为什么适用
- 给出明确的 suggested action

### S3. deep slot 可以返回 0 findings

如果 evidence 不够强，LLM deep review 应该允许返回空，不要为了“有输出”而泛泛报问题。

### S4. reviewer 输出要能看出来源

finding 现在保留：

- `rule_ids`
- `policy_rule_ids`
- `evidence_kind`

其中 `evidence_kind = llm_rule_grounded` 时，表示该 finding 来自 rule-grounded deep review。

## 6. 当前实现相对旧 reviewer 的关键变化

旧 reviewer：

- 主要是 `rule retrieval + heuristics`
- deep slot 只是拿更多规则，并没有真正应用规则

当前 reviewer：

- non-deep slot 仍可保留 heuristics
- deep slot 会优先进入 `LLM-backed slot review`
- heuristic 现在更多承担：
  - fallback
  - focus hint
  - diff anchor 辅助

## 7. 当前边界

这次冻结解决的是：

- reviewer 能否真正利用规则做判别

还没有承诺已经完全解决：

- 最高质量 declaration-level 语义命中
- 大规模批量评测指标
- modifier handoff 最终 contract
- repo-connected mode 的完整增强

## 8. 当前最正确的阶段判断

现在 reviewer 的正确阶段判断应是：

> 已经从“纯 heuristics baseline”升级到  
> **具备 rule-grounded deep review 能力的 hybrid reviewer**

这比原来的 baseline 更接近我们讨论的 reviewer 目标，但仍然需要继续验证和调优。
