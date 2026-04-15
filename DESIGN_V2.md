# Mathlib Review Agent — Design V2

> Status: authoritative working design
> Date: 2026-04-14
> Rule: if this document conflicts with `DESIGN.md` or `DESIGN_BRIEF.md`, this document wins.

## 1. 结论先行

基于七份真实材料的复核，结论是：

1. 现有规则**足够支撑一个 V1 的 Mathlib 审查 agent**。
2. 现有规则**还不足以直接支撑一个全自动、语义级、可放手运行的 auto-fix agent**。
3. 最大问题不是“规则不够多”，而是**规则没有完成分层、归一、例外管理和修复映射**。
4. 设计上不能把七份材料当成同一性质的“规则文件”。它们其实分成：
   - 官方规范层
   - 挖掘出的高频社区规范层
   - 人工整理的经验规则层
   - 高层审查策略层
   - 工具/工作流层
   - 训练与评测工厂层

因此，正确方案不是“把七份文档全部塞进一个 prompt”，而是：

- 先做一个**统一规则库**
- 再做一个**多手术刀审查 agent**
- 最后在小范围规则上加一个**受约束的 auto-fix agent**

## 2. 对七份材料的最终判定

| 来源 | 性质 | 是否可直接作为运行时规则源 | 主要价值 | 主要限制 |
|---|---|---:|---|---|
| `mathlib-official/style.md` | 官方规范 | 是 | 官方基线，适合作为 hard rules 来源 | 主要覆盖 style，不覆盖全部深层审查 |
| `mathlib-style.md` | 快速风格摘要 | 是，但只作补充 | 机械化、易机检、适合 hard-rule reviewer | 粒度偏表层，经验和官方混在一起 |
| `mathlib-conventions` | 从 PR/Zulip 挖掘的结构化规则库 | 是 | 792 条高价值社区隐性规范，带频次和来源 | 有样本偏差，且不是形式化真理 |
| `mathlib-taste` | 人工整理的一版知识库 | 是 | 已经做了 official/experience 的人工分层 | 仍有经验项、旧痕迹、领域依赖 |
| `mathlib-guide.md` | 搜索/工作流指南 | 否，作为辅助层 | 对“先搜再证”“先复用再新增”很重要 | 不是规则库，是工具层手册 |
| `mathlib-taste-loop` | 规则训练与评测工厂 | 否，不能直接当稳定规则库 | 很适合做训练、压缩、回放、评测 | 规则承载物很多、稳定性不足、类别漂移明显 |
| `agent_b_prompt.core.txt` | 高层审查策略 prompt | 是，但不应拆成普通规则直接混用 | 强化语义/抽象/API 形态审查 | 过强、偏策略层，不适合直接做自动修补器 |

### 2.1 最关键的三条判断

1. `mathlib-conventions` 应当是**主规则底座之一**。
   - 因为它最接近真实审稿实践。
   - 且自带 `frequency`、`source`、`doc_status`，天然适合做排序和置信度分层。

2. `mathlib-taste-loop` 不应被当成“第二版稳定规则文件”直接塞给运行时 agent。
   - 它更像规则工厂、规则压缩器、规则评测器。
   - 运行时应只消费它**蒸馏过、审核过、版本冻结过**的产物。

3. `agent_b_prompt.core.txt` 不应被并入普通规则库。
   - 它属于**高层审查政策**，不是普通 lint 规则。
   - 更适合做一个专门的 `Abstraction / Refactor` scalpel 的 system prompt。

## 3. 现有规则是否足够

### 3.1 对审查 bot

足够，但需要**收敛目标**。

适合先做的能力：

- 表面 style 审查
- 命名审查
- 文档/注释审查
- import / namespace / canonical home 审查
- proof shape / simp / rewrite 审查
- hypothesis minimization / weakest typeclass 审查
- existing API reuse 审查
- abstraction / source-core-bridge 审查

不应在 V1 承诺的能力：

- 全领域、低误报的语义正确性判断
- 自动识别所有“最佳数学抽象”
- 大规模自动重构
- 无人确认的结构性 patch

### 3.2 对 auto-fix agent

只够做**分层的 auto-fix**，不够做“看见评论就自动重写”。

可以做的：

- 纯格式修复
- imports 排序/删冗余
- docstring / header / line width / `by` / `calc` 等机械修复
- 某些局部 proof reshaping
- 某些标准 deprecation alias / 注释格式修复

暂时不应自动做的：

- 大范围 generalization
- 弱化 typeclass
- declaration 搬家到 canonical home
- 重新组织 public API
- source-facing / canonical / bridge 的语义级重构

## 4. 新的分层模型

运行时统一规则库必须分成六层，而不是一层。

### L1. Official Normative

来源：

- `mathlib-official/style.md`
- `mathlib-taste/09-official/*`
- `mathlib-style.md` 中与官方一致、且可机检的部分

用途：

- hard rules
- 高优先级
- auto-fix 首选来源

### L2. Mined Structural Community Rules

来源：

- `mathlib-conventions`

用途：

- 捕捉官方文档未写明、但高频出现的 community expectations
- 是 review agent 的第二底座

约束：

- 只在有明确频次和可解释证据时提升优先级
- 低频规则不能和官方规则同权

### L3. Curated Empirical Rules

来源：

- `mathlib-taste` 的经验章节

用途：

- 补充 mathlib 审稿实战偏好
- 多数应标记为 `soft` 或 `taste`

约束：

- 必须带适用范围
- 必须允许“不触发评论”

### L4. Review Policy

来源：

- `agent_b_prompt.core.txt`

用途：

- 专门服务于高层抽象、语义保真、source/core/bridge triage

约束：

- 不能拿来覆盖官方 style
- 不能直接驱动机械 auto-fix

### L5. Workflow / Tooling

来源：

- `mathlib-guide.md`

用途：

- 指导 search-before-prove
- 指导现有 API 检索、import 验证、lemma 搜索

约束：

- 作为 supporting service，不作为最终 finding 的唯一依据

### L6. Experimental / Distillation / Eval

来源：

- `mathlib-taste-loop`

用途：

- 训练新规则
- 评测规则有效性
- 蒸馏和压缩规则

约束：

- 不能直接暴露为生产 runtime 规则
- 必须先经过人工审核和版本冻结

## 5. 统一规则对象

现有 `DESIGN.md` 的 schema 方向是对的，但不够区分“规则”和“策略”，也没有把“例外”和“修复映射”提升到一等公民。

统一规则对象至少要有：

```json
{
  "rule_id": "R-...",
  "title": "short title",
  "canonical_text": "rule body",
  "layer": "official|mined|curated|policy|workflow|experimental",
  "confidence_class": "hard|soft|taste",
  "severity_default": "high|medium|low",
  "runtime_role": "review_rule|support_rule|policy_rule|disabled",
  "category_l1": "Naming|Proof|...",
  "category_l2": "specific subtype",
  "domains": ["general", "category_theory", "measure_theory"],
  "source_refs": [
    {"path": "...", "kind": "...", "evidence": "frequency=453"}
  ],
  "trigger_signals": ["new_theorem", "import_change", "instance_change"],
  "requires_repo_search": true,
  "auto_fix_class": "none|safe|guarded|manual_only",
  "fix_recipe_id": "optional",
  "exceptions": ["do not apply in porting-only PRs"],
  "conflicts_with": ["R-..."],
  "status": "active|experimental|deprecated"
}
```

### 5.1 必须新增的字段

相比现有 `DESIGN.md`，必须新增或强化：

- `layer`
- `runtime_role`
- `domains`
- `exceptions`
- `auto_fix_class`
- `status`

否则系统会把：

- 官方硬规则
- reviewer taste
- workflow 操作建议
- 高层抽象政策

混成一锅，最后 reviewer 和 fixer 都会失真。

## 6. 规则类别与“手术刀”设计

建议运行时有 12 把 scalpel，但不是 12 份独立文档，而是 12 个审查角度。

| Scalpel | 主要来源 | 输出类型 | 是否可 auto-fix |
|---|---|---:|---:|
| 1. Surface Style | official + mathlib-style | hard findings | 是 |
| 2. Naming | official + taste + conventions | hard/soft | 部分 |
| 3. Documentation | official + taste | hard/soft | 是 |
| 4. File / Import / Home / Namespace | conventions + guide + official | soft/high-value | 部分 |
| 5. Proof Shape & Tactics | taste + conventions + official | soft | 少量 |
| 6. Simp / Rewrite / Normal Form | official + taste + conventions | soft | 少量 |
| 7. Generalization | conventions + taste | soft | 否 |
| 8. Typeclass Design | conventions + taste | soft | 否 |
| 9. Existing API Reuse & Search | guide + conventions | soft | 否 |
| 10. API / Abstraction Design | conventions + taste | soft/high-value | 否 |
| 11. Source / Core / Bridge Refactor | `agent_b_prompt` | policy findings | 否 |
| 12. Deprecation / Porting / Meta / PR Hygiene | official + taste | mixed | 部分 |

### 6.1 不要把 `mathlib-guide` 做成普通 scalpel

它更适合作为所有 scalpel 共用的辅助服务：

- 查现有 lemma
- 查现有 API
- 验证 import
- 辅助判断是不是“重复造轮子”

### 6.2 `agent_b_prompt` 只服务 Scalpel 11

这是新设计里最重要的约束之一。

如果把 `agent_b_prompt` 的所有强规则全局施加：

- 会误伤普通 style reviewer
- 会让系统过度 canonicalize
- 会把很多 source-facing 结构当成“待清理包装”

它只能被用在：

- 抽象层次审查
- bridge vs owner 审查
- 包装/API/public surface 审查

## 7. 运行时架构

### 7.1 审查 agent

建议主流程：

1. Intake
   - 读 PR JSON / diff / changed files
   - 识别 PR 类型：feature / refactor / porting / mechanical / doc-only

2. Context Build
   - 构建 changed declarations、imports、namespace、instance 改动摘要
   - 运行 codebase search service

3. Rule Retrieval
   - 按 scalpel 和触发信号检索候选规则
   - 不要全量塞 prompt

4. Scalpel Review
   - 每把 scalpel 只处理自己的角度
   - 输出结构化 findings，不直接输出最终评论

5. Aggregation
   - 去重
   - 合并相近 findings
   - 处理规则冲突
   - 降级低置信度 taste finding

6. Final Commenting
   - 先输出 hard/high-value findings
   - 再输出 soft findings
   - 最后才输出 taste suggestions

### 7.2 finding 对象

每条 finding 至少包含：

```json
{
  "finding_id": "F-...",
  "scalpel": "Generalization",
  "rule_ids": ["R-123", "R-456"],
  "span": {"file": "...", "line": 120},
  "severity": "high|medium|low",
  "confidence": 0.0,
  "kind": "hard|soft|taste",
  "message": "human-readable review comment",
  "why": "brief grounding",
  "fixability": "safe|guarded|manual_only",
  "needs_search_evidence": true
}
```

## 8. Auto-fix agent 的正确边界

V1 只能做两级。

### Level A: Safe Fixes

自动执行，无需人工确认，但必须验证：

- imports 整理
- docstring / header / whitespace / line width
- `by` / `calc` / `fun` / `<|` 这类版式与语法规范
- 明显的 deprecated annotation 格式问题

### Level B: Guarded Fixes

可生成 patch，但默认需要人工确认：

- 局部命名修正
- 局部 proof cleanup
- 简单 API reuse 替换
- 小范围 doc / comment rewrite

### Level C: Manual Only

只给建议，不自动 patch：

- generalization
- weakest typeclass
- declaration 搬家
- public API 改造
- source/core/bridge 重构

### 8.1 auto-fix 必须有双重验证

每个 patch 至少经过：

1. `lake env lean` 对目标文件编译
2. 重新跑 reviewer，确认高严重 finding 没有新增

后续再接：

- 子集测试
- lint
- 回放 benchmark

## 9. 与 `mathlib-taste-loop` 的关系

新设计里，`mathlib-taste-loop` 不再是运行时规则源，而是三个后台角色：

1. **Rule Discovery**
   - 从真实 PR 中挖新规则

2. **Rule Distillation**
   - 压缩、聚类、去重、标记 drift

3. **Rule Evaluation**
   - 看哪些规则真的提高 precision / recall

只有通过以下门槛的规则，才能进入生产规则库：

- 文本归一完成
- 类别归一完成
- 例外说明存在
- 至少一轮人工审核通过
- 被标记为 `active`

## 10. 对现有 `mathlib-review-agent` 文档的修正

### 10.1 现有文档可保留的部分

- 多 scalpel 架构方向是对的
- 统一 rule schema 的方向是对的
- orchestrator / auto-edit / conflict resolution 这些模块边界基本合理

### 10.2 现有文档需要修正的部分

1. `mathlib-taste-loop` 被写成了“一个稳定的规则源”。
   - 这不准确。
   - 它应降格为 training/eval factory。

2. `mathlib-guide` 被当成规则源而不是工具层。
   - 这会让规则检索和 review finding 混在一起。

3. 缺少 `layer` / `runtime_role` / `exceptions` / `domains`。
   - 这会直接导致误报和过度自动化。

4. 没有明确规定 `agent_b_prompt` 只归属于高层抽象 scalpel。
   - 这会导致系统过强、误伤高。

## 11. 分阶段落地路线

### Phase 0: Source Normalization

先不写 agent，先做统一规则库。

产物：

- `rules/source_registry.json`
- `rules/rules.jsonl`
- `rules/policies/abstraction_policy.md`
- `rules/fix_recipes.json`

### Phase 1: Reviewer MVP

只做 6 把 scalpel：

- Surface Style
- Naming
- Documentation
- File/Import/Home
- Proof Shape
- Existing API Reuse

目标：

- 高精度
- 低误报
- 暂不自动修改

### Phase 2: Structural Reviewer

新增：

- Generalization
- Typeclass Design
- API / Abstraction Design
- Source/Core/Bridge

目标：

- 开始覆盖 reviewer 真正常提的结构性意见
- 但输出默认仍偏建议型

### Phase 3: Auto-fix V1

只开放 `safe` 和部分 `guarded` 类 patch。

目标：

- 先证明 patch pipeline 稳
- 不碰高风险语义改写

### Phase 4: Loop-backed Continuous Improvement

把 `mathlib-taste-loop` 接进后台，用于：

- 发现新规则
- 评估老规则
- 清理漂移规则

## 12. 最终建议

最终建议只有三条：

1. **先做统一规则库，再做 reviewer。**
   - 否则七份材料会在运行时互相打架。

2. **先做高精度 reviewer，再做受约束的 auto-fix。**
   - 不要一开始就承诺“自动改 reviewer 意见”。

3. **把 `mathlib-taste-loop` 放到后台，把 `agent_b_prompt` 关进专门 scalpel。**
   - 这是这次材料审计后最重要的两条架构修正。

如果后续要继续推进，实现顺序应以本文件为准。
