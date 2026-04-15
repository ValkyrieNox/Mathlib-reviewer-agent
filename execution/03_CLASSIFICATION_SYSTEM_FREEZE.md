# 03. 分类体系冻结

> Parent: [DESIGN_V2.md](/volume/rhxie/tongwen-research/mathlib-review-agent/DESIGN_V2.md)
> Refines: [02_RULE_LIB_FORM_AND_MERGE_STRATEGY.md](/volume/rhxie/tongwen-research/mathlib-review-agent/execution/02_RULE_LIB_FORM_AND_MERGE_STRATEGY.md)
> Status: business freeze draft
> Date: 2026-04-14
> Rule: if this file conflicts with `02_RULE_LIB_FORM_AND_MERGE_STRATEGY.md`, this file wins. If it conflicts with `DESIGN_V2.md`, `DESIGN_V2.md` wins.

## 1. 本文件冻结什么

本文件冻结三件事：

1. rule lib 的主分类轴 `review_angle`
2. rule lib 的 6 个辅助分类轴
3. 一条 canonical rule 如何被分类，以及不同角度之间如何划边界

本文件**不**处理：

- 原始来源如何切 atom
- cluster 如何生成
- canonical rule 的文案怎么写
- runtime pack 的具体文件格式

这些在后续文档里处理。

## 2. 最重要的业务决定

### D1. 数据库分类不等于手术刀分类

数据库本体按**稳定多轴分类**存储。  
手术刀只是从数据库里切出来的下游视图。

### D2. 每条 canonical rule 必须有且只有一个 primary `review_angle`

否则：

- reviewer 排序会混乱
- conflict resolution 会变脆
- pack 切分会反复争议

### D3. 每条 canonical rule 允许有 0 到 3 个 secondary `review_angle`

这允许：

- 同一条规则被多个 scalpel 复用
- 但数据库仍然有唯一主归属

### D4. 所有分类必须保持在当前 Lean / Mathlib / Mathlib style 范围内

允许适度抽象。  
不允许脱离当前讨论范围，抽象成通用软件工程元规则库。

## 3. 主分类轴：15 个 `review_angle`

这是数据库的主轴。  
以后无论做 10 把、12 把、13 把还是 15 把 scalpel，都从这 15 个角度派生。

### A1. Surface Style

**定义**：
纯表面、版式、空格、缩进、行宽、`by`/`calc`/`fun`/`<|` 等写法约束。

**包含**：

- line width
- whitespace
- delimiter style
- `by` placement
- `calc` 对齐
- `fun` vs `λ`
- `$` vs `<|`

**不包含**：

- docstring 内容质量
- naming 语义
- tactic 选择

**主来源**：

- official
- `mathlib-style.md`

### A2. Naming

**定义**：
声明名、token 顺序、大小写、family consistency、shadowing、namespace 下的命名习惯。

**包含**：

- theorem / lemma / def / class 命名
- token order
- protected / unprotected naming
- family 内一致性

**不包含**：

- declaration 放在哪个文件
- API 是否该存在

### A3. Documentation

**定义**：
module docstring、declaration docstring、注释风格、文档内容和书写规范。

**包含**：

- header / module docstring
- docstring 格式
- 注释是否讲 development history
- notation / references 文档

**不包含**：

- PR 描述
- commit message
- 单纯空格和排版

### A4. File / Import / Namespace / Home

**定义**：
文件归属、import 精度、namespace 放置、声明是否在 canonical home。

**包含**：

- canonical home
- import precision
- import minimization
- namespace placement
- `_root_` 污染

**不包含**：

- declaration 名字本身
- theorem statement 的强弱

### A5. Proof Structure

**定义**：
证明骨架、proof shape、term/tactic 组织方式、`have`/`let`/`suffices`/`obtain`/`induction` 等结构性选择。

**包含**：

- clear proof structure
- helper lemma 拆分
- `have` / `let` / `letI`
- `suffices`
- induction / case split 骨架

**不包含**：

- 某个具体 tactic 该不该用
- `simp` normal form

### A6. Tactic Choice

**定义**：
战术选择本身的好坏，而不是证明骨架。

**包含**：

- `refine` vs `apply`
- `exact` vs `aesop`
- `rfl`
- `omega` / `linarith` / `ring`
- `rwa`
- targeted automation

**不包含**：

- proof 声明是否应该拆 helper lemma
- theorem statement 的 generality

### A7. Simp / Rewrite / Normal Form

**定义**：
与 `simp`、`rw`、normal form、rewrite direction、canonical form 直接相关的规则。

**包含**：

- `simp only`
- squeeze / non-squeeze
- rewrite toward canonical form
- `erw` / `change` / unfolding discipline
- `mem_*_iff` 等 normal forms

**不包含**：

- 一般 tactic 优劣
- theorem statement generality

### A8. Generalization / Hypothesis Strength

**定义**：
结果陈述的强弱、假设是否过强、是否过度专门化、是否该补对偶/平行版本。

**包含**：

- weakest assumptions
- hypothesis minimization
- general vs special theorem ordering
- non-inferable 参数显式化

**不包含**：

- 纯 typeclass engineering
- public API ownership

### A9. Typeclass / Instance Design

**定义**：
类型类假设、instance 设计、instance 优先级、inference 友好性。

**包含**：

- weakest sufficient typeclass
- instance or lemma
- typeclass search
- priority / coherence
- inferInstanceAs / ascription

**不包含**：

- 一般非-typeclass 假设强弱
- declaration 命名

### A10. Existing API Reuse / Search

**定义**：
是否在重复造轮子、是否应先搜索现有 theorem / def / constructor / import。

**包含**：

- search before prove
- reuse existing theorem / API
- avoid duplicate wheel
- import after verification

**不包含**：

- canonical home
- public API shape 本身

### A11. Public API Shape

**定义**：
public declaration 的表层 API 是否清晰、可预期、可使用。

**包含**：

- companion lemmas 是否齐
- `_apply` / `_iff` / ext / coercion / notation API
- 参数表面形状
- wrapper API 是否多余

**不包含**：

- 更高层 owner abstraction 判断
- source/core/bridge triage

### A12. Abstraction / Ownership / Source-Core-Bridge

**定义**：
高层抽象归属、owner object、source-facing vs canonical vs bridge 的关系。

**包含**：

- owner abstraction
- intrinsic vs model
- recursive vs packaging
- source/core/bridge triage
- public API 是否落在正确层次

**不包含**：

- 纯 companion lemma 是否齐
- 一般 naming / style

### A13. Performance / Transparency

**定义**：
透明性、reducibility、performance regression、simp scope、profiling 相关规则。

**包含**：

- `abbrev` vs `def`
- transparency choices
- profiling / benchmark awareness
- expensive automation avoidance

**不包含**：

- 一般 tactic preference
- 文件组织

### A14. Deprecation / Porting / Compatibility

**定义**：
弃用、迁移、porting note、兼容性、alias 维护。

**包含**：

- `@[deprecated]`
- rename strategy
- deprecation window
- `#align`
- porting note

**不包含**：

- 纯新代码 style
- PR hygiene

### A15. Meta / Automation / PR Hygiene

**定义**：
meta code、automation glue、PR 流程和卫生规则。

**包含**：

- meta-level Lean conventions
- automation boundary
- PR size / split
- move-only vs semantic changes
- review hygiene

**不包含**：

- ordinary theorem/proof style
- deprecation mechanics

## 4. 6 个辅助分类轴

## X1. `object_kind`

**作用**：
先决定对象属于哪一类，再决定怎么被下游消费。

**固定取值**：

- `review_rule`
- `support_rule`
- `policy_rule`

**解释**：

- `review_rule`：普通审查规则
- `support_rule`：辅助搜索/验证/工作流规则
- `policy_rule`：高层审查政策

## X2. `source_layer`

**作用**：
表达规则的来源层次和证据地位。

**固定取值**：

- `official`
- `official_supplement`
- `mined`
- `curated`
- `workflow`
- `policy`

**说明**：

- canonical rule 允许有一个 `primary_source_layer`
- 同时保留 `source_layers_present`

## X3. `action_intent`

**作用**：
表达这条规则的动作语义，便于 reviewer 生成评论，也便于 modifier 判断是否有 patch 空间。

**固定取值**：

- `require`
- `prefer`
- `avoid`
- `use_when`
- `search_before`
- `preserve`
- `separate`
- `validate`

**解释**：

- `require`：硬性要求
- `prefer`：软性偏好
- `avoid`：避免某做法
- `use_when`：在特定条件下采用
- `search_before`：先检索再新增
- `preserve`：保持某层语义/结构不被破坏
- `separate`：应分离、不要混合
- `validate`：执行前要验证

## X4. `target_scope`

**作用**：
表达规则主要作用在哪个对象层级。

**固定取值**：

- `file`
- `import_block`
- `namespace_block`
- `declaration_header`
- `declaration_body`
- `proof_block`
- `instance_decl`
- `public_api_surface`
- `pr_level`

## X5. `domain_scope`

**作用**：
防止局部领域经验被误提升为 general rule。

**形式**：

- 一个 primary domain
- 可附带多个 secondary domain tags

**初始受控词表**：

- `general`
- `algebra`
- `order`
- `topology`
- `analysis`
- `measure_theory`
- `probability`
- `category_theory`
- `logic`
- `data`
- `metaprogramming`
- `porting`
- `automation`

**扩展规则**：

- 只能增加 Lean / Mathlib 内部领域词
- 不能引入脱离当前范围的抽象标签

## X6. `execution_class`

**作用**：
给下游交付层做切包。

**固定取值**：

- `reviewer_only`
- `support_only`
- `policy_only`
- `safe_fix`
- `guarded_fix`
- `manual_only`

**解释**：

- `reviewer_only`：用于 reviewer，不直接给 modifier
- `support_only`：仅供支持服务
- `policy_only`：仅供高层 policy 检查
- `safe_fix`：可机械修复
- `guarded_fix`：可生成 patch，但默认人工确认
- `manual_only`：只能提建议

## 5. 一条 canonical rule 的分类标准

每条 canonical rule 必须满足：

1. `primary_review_angle` 恰好 1 个
2. `secondary_review_angles` 最多 3 个
3. `object_kind` 恰好 1 个
4. `primary_source_layer` 恰好 1 个
5. `action_intent` 恰好 1 个
6. `target_scope` 恰好 1 个
7. `primary_domain_scope` 恰好 1 个
8. `execution_class` 恰好 1 个

这样做的目的，是保证：

- 数据可排序
- pack 可切分
- conflict 可解析

## 6. primary `review_angle` 的判定规则

primary `review_angle` 按下面顺序判定：

1. 先看规则要求审查者“主要在看什么”
2. 不看修复动作有多方便
3. 不看来源文件归在什么目录
4. 不看某条规则在 cluster 中出现了多少次

### 6.1 示例

- “Use weakest sufficient typeclass assumptions”
  - primary = `A9 Typeclass / Instance Design`
  - 不是 `A8`

- “State results under weakest assumptions actually used”
  - primary = `A8 Generalization / Hypothesis Strength`
  - 不是 `A9`

- “Search for an existing theorem before proving a variant”
  - primary = `A10 Existing API Reuse / Search`

- “Put declarations in their canonical home”
  - primary = `A4 File / Import / Namespace / Home`

- “Do not collapse source-facing recursive objects into package wrappers”
  - primary = `A12 Abstraction / Ownership / Source-Core-Bridge`

## 7. 关键边界规则

### B1. A5 vs A6

- 如果关注的是证明骨架、结构、层次，归 `A5`
- 如果关注的是具体 tactic 取舍，归 `A6`

### B2. A6 vs A7

- 如果关注的是一般 tactic 选择，归 `A6`
- 如果核心对象是 `simp` / `rw` / normal form，归 `A7`

### B3. A8 vs A9

- 如果核心是 theorem statement 的一般强弱，归 `A8`
- 如果核心是 typeclass / instance engineering，归 `A9`

### B4. A10 vs A4

- 如果关注的是“有没有现成 API / theorem 可复用”，归 `A10`
- 如果关注的是“声明应该放在哪个文件/namespace/import 结构里”，归 `A4`

### B5. A11 vs A12

- 如果关注的是 public API 表层可用性和 companion surface，归 `A11`
- 如果关注的是 owner abstraction、source/core/bridge、intrinsic vs model，归 `A12`

### B6. A13 vs A11 / A12

- 如果关注的是性能、透明性、reducibility，归 `A13`
- 即便它影响 API，也不改 primary angle

### B7. A14 vs A15

- 如果关注的是兼容性、deprecated、porting，归 `A14`
- 如果关注的是 PR 过程、meta hygiene、automation discipline，归 `A15`

## 8. 支持 10 / 12 / 13 / 15 把 scalpel 的方式

数据库只存 15 个 `review_angle`。  
下游通过 pack manifest 做合并。

### 8.1 15 scalpel

一对一直接映射。

### 8.2 13 scalpel

建议合并：

- `A5 Proof Structure` + `A6 Tactic Choice`
- `A14 Deprecation / Porting / Compatibility` + `A15 Meta / Automation / PR Hygiene`

### 8.3 12 scalpel

建议合并：

- `A5 Proof Structure` + `A6 Tactic Choice`
- `A14 Deprecation / Porting / Compatibility` + `A15 Meta / Automation / PR Hygiene`
- `A11 Public API Shape` + `A13 Performance / Transparency`

### 8.4 10 scalpel

建议合并：

- `A5` + `A6` + `A7`
- `A8` + `A9`
- `A11` + `A12` + `A13`
- `A14` + `A15`

这里的原则是：

- 数据库不变
- 只改 pack

## 9. 为什么这样足够支持下游

因为 downstream 需要的不是“更多文档分类”，而是：

- 一个稳定主轴
- 一组辅助过滤轴
- 一条规则能否切进某把 scalpel 的确定标准

这套冻结后的分类体系已经满足：

1. 不同来源的六份内容可以先按内容和角度归类
2. 可以明确区分 review / support / policy
3. 可以避免局部领域规则误升格
4. 可以支持不同数量的 scalpel 组合
5. 可以让 reviewer 和 modifier 共用一套 canonical rule 分类

## 10. 这一步冻结后的后续前置任务

在真正实施前，后面还需要继续冻结：

1. `04` merge relation 与 canonicalization 边界
2. `05` downstream contract
3. `06` governance 与更新机制

但从这一刻起，分类体系本身应视为已定版：

- 15 个 `review_angle`
- 6 个辅助分类轴
- primary / secondary 规则
- 边界判定标准
- 10 / 12 / 13 / 15 scalpel 的派生方式

## 11. 一句话总结

从现在开始：

**rule lib 按 15 个 `review_angle` + 6 个辅助分类轴建模；scalpel 数量只是下游 pack 的选择，不再反向决定数据库分类。**
