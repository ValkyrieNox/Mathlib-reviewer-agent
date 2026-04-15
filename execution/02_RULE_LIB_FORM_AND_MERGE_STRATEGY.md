# 02. Rule Lib 最终形态与合并策略

> Parent: [DESIGN_V2.md](/volume/rhxie/tongwen-research/mathlib-review-agent/DESIGN_V2.md)
> Refines: [01_RULE_LIB_INTEGRATION_PLAN.md](/volume/rhxie/tongwen-research/mathlib-review-agent/execution/01_RULE_LIB_INTEGRATION_PLAN.md)
> Status: step-02 working plan
> Date: 2026-04-14
> Rule: if this file conflicts with `01_RULE_LIB_INTEGRATION_PLAN.md`, this file wins. If it conflicts with `DESIGN_V2.md`, `DESIGN_V2.md` wins.

## 1. 这一步修正什么

`01` 的方向是对的，但有一个关键限制过严：

- “原文不动”适合作为**保真层**
- 但不适合作为**运行时层**

因为 downstream 的 reviewer agent 和 modify agent 都不是在读史料，它们需要的是：

- 可稳定检索的规则
- 可排序的规则
- 可解释冲突的规则
- 可挂接 fix recipe 的规则
- 可按 scalpel 打包的规则

所以新的判断是：

**整合后的新 rule lib 不能只是“原文集合 + 同类 cluster”。**

它必须是一个三层产物：

1. **Source Archive**
   - 原文完整保留

2. **Canonical Rule Layer**
   - 规范化后的新规则库
   - 这是 reviewer / modifier 真正消费的核心层

3. **Runtime Delivery Layer**
   - 按 scalpel / patch 风险级别切出来的运行时包

这三层缺一不可。

## 2. 最终答案：整合后应该是什么形式

整合后的 rule lib 最合适的形式，不是一份大 Markdown，也不是一份只含原文的 JSONL，而是：

> **一个“保留原文证据 + 生成 canonical 规则 + 输出运行时包”的复合规则库。**

也就是：

- 原始六份材料全部保留
- 同类项先聚成 merge cluster
- 再从 cluster 生成一条新的 `canonical rule`
- 最后按 downstream 需求切出 reviewer packs 和 modifier packs

### 2.1 为什么不能只保留原文

如果只保留原文：

1. reviewer prompt 会太长
2. 同义规则会重复触发
3. official / mined / curated 的表述风格不一致
4. modifier 无法知道到底该执行哪条 fix recipe
5. conflict resolution 无法稳定工作

### 2.2 为什么不能只保留 canonical

如果只保留 canonical：

1. 会丢掉来源证据
2. 失去“这条规则为什么存在”的解释力
3. 无法回溯到官方文本或真实 review 语料
4. 后续很难继续训练、修订、审计

因此，最优形态不是二选一，而是：

- **原文保真**
- **canonical 可运行**
- **runtime 可投喂**

## 3. 新 rule lib 的五层对象

相比 `01`，这里正式引入一个新的核心对象：`canonical_rule`。

### L0. Source Document

原始文档镜像。

用途：

- 审计
- 回溯
- 再抽取

### L1. Source Atom

从原文切出来的最小可引用单元。

用途：

- 精确 provenance
- 进入 cluster 的原始材料

### L2. Merge Cluster

同类 source atom 的归组结果。

用途：

- 把不同来源的相近规则放在一起
- 识别补充、重复、冲突、上下位关系

### L3. Canonical Rule

这是新的运行时主对象。

它不是简单复制某个来源，而是：

- 以 cluster 为输入
- 生成一条标准化、短而清楚、可下游消费的规则
- 同时挂着全部 source variants

### L4. Runtime Pack

按 downstream 任务切出来的交付包：

- reviewer pack
- modifier pack
- support pack
- policy pack

## 4. “保留现有规则” 的正确理解

“保留现有规则”不应理解为“运行时只能读原文”。

正确理解应当是：

1. 现有规则**作为证据和来源全部保留**
2. 现有规则**作为 variants 进入 cluster**
3. 现有规则**共同支撑 canonical rule 的生成**
4. 运行时优先消费 canonical rule，而不是直接消费全部原文

所以：

- 原文不丢
- 现有规则不删
- 但可以被重新组织为一个更适合运行时的新规则对象

这才是真正能接上下游任务的做法。

## 5. 合并后的 canonical rule 应该长什么样

一个 canonical rule 至少应包含：

```json
{
  "rule_id": "CR-...",
  "title": "short stable title",
  "canonical_statement": "normalized rule text",
  "kind": "review_rule|policy_rule|support_rule",
  "category_l1": "Naming|Proof|...",
  "category_l2": "specific subtype",
  "priority_layer": "official|mined|curated|policy|workflow",
  "confidence_class": "hard|soft|taste",
  "severity_default": "high|medium|low",
  "source_cluster_id": "MC-...",
  "source_variants": ["SA-1", "SA-2", "SA-3"],
  "official_basis": true,
  "empirical_support": {
    "variant_count": 0,
    "frequency_total": 0
  },
  "scope": {
    "domains": ["general"],
    "pr_types": ["feature", "refactor"],
    "declaration_types": ["theorem", "lemma"]
  },
  "trigger_signals": ["import_change", "new_public_decl"],
  "exceptions": [],
  "conflicts_with": [],
  "downstream_targets": {
    "reviewer": true,
    "modifier": "safe|guarded|manual_only|no",
    "support_service": false
  },
  "fix_recipe_id": "optional",
  "citation_mode": "quote_variant|cite_cluster|cite_source"
}
```

## 6. canonical rule 的生成原则

这里允许“生成新规则”，但有严格边界。

### G1. 不是凭空发明

canonical rule 必须从 cluster 中来。

### G2. 不是重写为更抽象的全新理论

canonical rule 只做：

- 术语统一
- 冗余去除
- 适用对象明确
- 动作语义明确

不做：

- 脱离来源的抽象升华
- 额外引入来源里没有的约束

### G3. 优先官方措辞

如果 cluster 里同时有：

- official 版本
- mined / curated 版本

则 canonical rule 的主陈述应优先贴近 official 版本；
minded / curated 版本进入：

- empirical support
- extension note
- variant evidence

### G4. mined / curated 可以补官方没写清的操作细节

如果官方只给基线，经验规则提供了稳定的操作细节，则 canonical rule 可以采用：

- official main statement
- empirical extension note

### G5. policy 和 support 不进入普通 review rule

这是硬边界。

## 7. 六份材料分别如何进入 canonical layer

### 7.1 `mathlib-official/style.md`

角色：

- canonical rule 的主要基线来源

处理方式：

- 能直接生成 hard rule 的，优先入 canonical
- 与经验规则重合时，作为主依据

### 7.2 `mathlib-style.md`

角色：

- official-supplement
- 快速、可机检、可操作化

处理方式：

- 与 official 同类时，多作为补充 variant
- 若它给出更可执行的 wording，可用于 canonical 的表述层

### 7.3 `mathlib-conventions`

角色：

- mined evidence layer
- 社区高频隐性规则来源

处理方式：

- 进入 cluster 时保留 frequency/source/doc_status
- 在 canonical rule 中主要提供：
  - empirical support
  - frequency weight
  - official 缺失时的主文本来源

### 7.4 `mathlib-taste`

角色：

- curated empirical layer

处理方式：

- 适合补充适用范围、例外、细节经验
- 当 official 缺位、mined 过于粗时，可作为 canonical wording 的主要来源

### 7.5 `mathlib-guide.md`

角色：

- support layer

处理方式：

- 生成 `support_rule`
- 不进入普通 canonical review rule
- 只进入 reviewer 的辅助检索服务，或 `Existing API Reuse & Search` scalpel 的 support pack

### 7.6 `agent_b_prompt.core.txt`

角色：

- policy layer

处理方式：

- 生成 `policy_rule`
- 不进入普通 canonical review rule
- 只进入 `Source / Core / Bridge Refactor` pack 和 modify 验收约束层

## 8. merge cluster 里要区分的五种关系

同类项归组以后，不能只说“它们属于一组”，还要标关系。

### R1. exact duplicate

几乎同一句话。

处理：

- 合成 1 条 canonical
- variants 全挂上

### R2. near duplicate

核心动作一致，但措辞或粒度不同。

处理：

- 合成 1 条 canonical
- 细粒度差异进 notes / variants

### R3. official + extension

官方给基线，经验规则给更具体做法。

处理：

- official 当 main statement
- 经验版本当 extension evidence

### R4. parent + child

一条更宽，一条更窄。

处理：

- 原则上拆成两条 canonical rule
- 通过 `parent_rule_id` 建关系

### R5. tension / conflict

例如：

- generalize more
- do not speculate

处理：

- 不能合成一条简单 canonical
- 必须保留两个 canonical rule
- 并在 conflict graph 中显式建边

## 9. 新 rule lib 的推荐目录结构

基于上面的判断，最终推荐结构不是 `01` 里的四层，而是五层：

```text
rulelib/
  00_registry/
    source_manifest.json
    category_manifest.json
    layer_manifest.json

  10_sources/
    raw/
    atom_index/

  20_clusters/
    merge_clusters.jsonl
    cluster_relations.jsonl
    conflict_graph.jsonl

  30_canonical/
    review_rules.jsonl
    policy_rules.jsonl
    support_rules.jsonl

  40_runtime/
    reviewer/
      scalpels/
      support/
      policy/
    modifier/
      safe/
      guarded/
      manual_only/

  50_audit/
    provenance_map.json
    dropped_items.json
    unresolved_clusters.json
```

### 9.1 为什么要加 `30_canonical`

因为这才是“新 rule 库”的核心。

没有它，就只有文献归档，没有真正能投喂 agent 的规则库。

## 10. reviewer downstream 的真实需求

reviewer agent 真正需要的不是“六份文档”，而是：

1. 一条稳定短规则
2. 一个明确类别
3. 一个明确触发条件
4. 一个优先级
5. 一个可引用来源
6. 一个冲突处理入口

这意味着 reviewer 读取的主对象必须是 `canonical review rule`。

原始 variants 只在：

- 解释
- 引用
- confidence boosting
- 生成更自然评论

时再被拉出来。

## 11. modifier downstream 的真实需求

modify agent 的需求更苛刻。

它真正需要的是：

1. 这条规则能不能转 patch
2. patch 风险是什么
3. 需要哪些前置条件
4. 修完后怎么验证
5. 哪些规则只可建议、不可执行

因此 modifier 不能直接消费“普通 canonical rule”，还需要：

- `modifier eligibility`
- `fix_recipe`
- `validation recipe`

这说明 rule lib 的 canonical 层必须预留 patch 对接字段。

## 12. reviewer 和 modifier 的最小交付包

### 12.1 reviewer pack

每条记录最少包含：

- canonical rule
- short rationale
- source citation handle
- severity
- confidence
- trigger signals

### 12.2 modifier pack

每条记录最少包含：

- canonical rule
- modifier eligibility
- fix recipe id
- safety class
- validation requirements
- forbidden contexts

### 12.3 support pack

只给 reviewer 和 orchestrator：

- search workflow
- API lookup workflow
- import verification workflow

### 12.4 policy pack

只给：

- scalpel 11 reviewer
- modify validator

## 13. 这一步应该如何具体合并

实际操作上，建议按下面顺序合并：

1. 先切 source atoms
2. 再做 type separation
   - review / support / policy
3. 再做同类 cluster
4. 再做 cluster relation
   - duplicate
   - extension
   - parent-child
   - conflict
5. 再生成 canonical rules
6. 最后切 runtime packs

顺序不能反。

如果先切 runtime pack，再倒推 canonical，会把很多冲突和 provenance 信息做丢。

## 14. 对 `01` 的具体修正

`01` 里这些内容继续成立：

- 六份来源边界
- support / policy 不可混入普通 review rule
- scalpel 轴是核心下游轴
- provenance 必须保留

`01` 里这些内容需要升级：

1. `30_clusters` 之后不能直接进 `40_runtime_views`
   - 中间必须加入 `30_canonical`

2. “不生成新的改写版正文”不再成立
   - 对 source preservation 成立
   - 对 runtime canonical layer 不成立

3. runtime 的主消费对象不应是 atom / cluster
   - 应是 canonical rule

## 15. 最终建议

关于“整合后的应该是什么形式”，最终建议是：

**不是原文库，不是 prompt 库，不是 flat JSON 库。**

而是：

> **一个保留全部来源证据、以 canonical rule 为核心、能向 reviewer 和 modifier 分发不同运行时包的新规则库。**

一句更短的话：

> **保留原规则，重组为 canonical 规则，再按 downstream 任务打包。**

这才同时满足：

- 不丢现有规则
- 和下游任务接上
- 支持手术刀 reviewer
- 支持分层 modifier
