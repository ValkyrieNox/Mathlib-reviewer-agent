# 01. Rule Lib 整合方案

> Parent: [DESIGN_V2.md](/volume/rhxie/tongwen-research/mathlib-review-agent/DESIGN_V2.md)
> Status: step-01 working plan
> Date: 2026-04-14
> Rule: if this file conflicts with `DESIGN_V2.md`, `DESIGN_V2.md` wins.

## 1. 这一步要解决什么

这一步只解决一件事：

把六份可直接服务运行时的材料，整理成一个新的 **rule lib**，供后面的：

- 手术刀式 review agent
- 受约束的 modify agent

共同使用。

这一步**不做**：

- 删除规则
- 压缩规则
- 改写规则原文
- 把规则“升华”为新的更抽象规则
- 引入新的复杂层级

这一步**只做**：

- 保留原文
- 统一收录
- 标注来源
- 给同类项做合并归组
- 产出运行时可检索视图

这里的“合并”不是把原文揉成一句新规则，而是把**同类项放进同一个 cluster**，保留全部原始变体。

## 2. 这一步整合的六份材料

进入 rule lib 的六份材料是：

1. `/volume/rhxie/tongwen-research/mathlib-official/style.md`
2. `/volume/rhxie/tongwen-research/lean4-skills/plugins/lean4/skills/lean4/references/mathlib-style.md`
3. `/volume/rhxie/tongwen-research/mathlib-conventions`
4. `/volume/rhxie/tongwen-research/mathlib-taste`
5. `/volume/rhxie/tongwen-research/lean4-skills/plugins/lean4/skills/lean4/references/mathlib-guide.md`
6. `/volume/rhxie/tongwen-research/mathlib-prompt/agent_b_prompt.core.txt`

### 2.1 明确排除项

`/volume/rhxie/tongwen-research/mathlib-taste-loop` **不进入这个 rule lib 的运行时主库**。

原因不是它没价值，而是它在 `DESIGN_V2.md` 中已经被定性为：

- 训练工厂
- 蒸馏工厂
- 评测工厂

所以它应当是未来 rule lib 的**上游生产/验证后台**，而不是这一步并库的六份直接来源之一。

## 3. rule lib 的目标形态

新的 rule lib 不是一份大 prompt，也不是一份大 Markdown。

它应当是一个**带 provenance 的规则库目录**，最少包含五种对象：

1. `raw source`
   - 原始文档镜像
   - 一字不改

2. `rule atom`
   - 从原文切出来的最小规则单元
   - 仍保留原始措辞

3. `policy atom`
   - 不是普通 lint 规则，而是高层审查政策
   - 主要来自 `agent_b_prompt`

4. `support atom`
   - 工具/流程/检索型条目
   - 主要来自 `mathlib-guide`

5. `merge cluster`
   - 同类项的并组
   - 保留多个来源变体，不生成新的改写版正文

## 4. 整合原则

### P1. 原文不动

所有来源都必须保留原文镜像。

### P2. 同类才合并

只有满足“同类项”条件的条目，才允许进入同一个 cluster。

### P3. 不跨对象类型合并

下列对象不能混合：

- 普通 review rule
- 高层 review policy
- workflow / tooling guidance
- metadata / process note

### P4. 不以“抽象程度”强行改写正文

例如：

- `mathlib-conventions` 的 community rule
- `mathlib-taste` 的经验条目
- `official style` 的规范条目

可以进入同一 cluster，但不能被改写成一条新的第三种文字。

### P5. provenance 是一等公民

后续 reviewer 输出必须能追溯到：

- 来自哪份文档
- 哪一段
- 属于哪个 layer
- 为什么会触发

## 5. “同类项” 的定义

“同类项”不是“看起来差不多”，而是必须同时满足以下四个维度中的前三个：

1. **对象类型相同**
   - review rule / policy / support guidance

2. **审查角度相同**
   - 比如都属于 naming，或都属于 generalization

3. **动作方向相同**
   - 都是 “prefer X”
   - 或都是 “avoid X”
   - 或都是 “use X when Y”

4. **作用对象足够接近**
   - 比如都在谈 `simp only`
   - 或都在谈 weakest typeclass
   - 或都在谈 canonical home

只要 1 不同，就不能合并。
只要 2 不同，就不能合并。
只要 3 明显相反，就不能合并，只能建立冲突关系。

## 6. 六份材料的入库方式

| 来源 | 入库对象类型 | 默认 layer | 默认 runtime_role | 是否允许进入 merge cluster |
|---|---|---|---|---:|
| `mathlib-official/style.md` | review rule | official | review_rule | 是 |
| `mathlib-style.md` | review rule | official-supplement | review_rule | 是 |
| `mathlib-conventions` | review rule | mined | review_rule | 是 |
| `mathlib-taste` | review rule | curated | review_rule | 是 |
| `mathlib-guide.md` | support atom | workflow | support_rule | 仅限 support cluster |
| `agent_b_prompt.core.txt` | policy atom | policy | policy_rule | 仅限 policy cluster |

### 6.1 `mathlib-guide.md`

它不能和普通 review rule 混并。

它只允许和下列 support 条目归组：

- search-before-prove
- existing API lookup
- import verification
- lemma search workflow

### 6.2 `agent_b_prompt.core.txt`

它不能和普通 naming / proof / doc 规则混并。

它只允许进入以下 policy family：

- source/core/bridge triage
- abstraction ownership
- recursive-vs-packaging
- public API shape
- non-mathematical control metadata exclusion

## 7. 新 rule lib 的组织结构

建议在后续执行中采用如下目录结构：

```text
rulelib/
  00_registry/
    source_manifest.json
    layer_manifest.json
    category_manifest.json

  10_raw/
    official/
    official_supplement/
    mined/
    curated/
    workflow/
    policy/

  20_atoms/
    review_rules.jsonl
    support_rules.jsonl
    policy_rules.jsonl

  30_clusters/
    review_clusters.jsonl
    support_clusters.jsonl
    policy_clusters.jsonl
    conflict_links.jsonl

  40_runtime_views/
    scalpels/
      01_surface_style.json
      02_naming.json
      03_documentation.json
      04_file_import_home.json
      05_proof_shape.json
      06_simp_rewrite.json
      07_generalization.json
      08_typeclass_design.json
      09_existing_api_reuse.json
      10_api_abstraction.json
      11_source_core_bridge.json
      12_deprecation_porting_meta.json
    modify/
      safe_fix_rules.json
      guarded_fix_rules.json
      manual_only_rules.json
```

这里最重要的是：

- `10_raw` 保存原文
- `20_atoms` 保存最小单元
- `30_clusters` 只做同类归组
- `40_runtime_views` 才是给 agent 用的检索视图

## 8. atom 级切分方式

### 8.1 对 `style.md` / `mathlib-style.md`

按“明确规则段落 / bullet / 小节规则”切 atom。

### 8.2 对 `mathlib-conventions`

每条结构化 convention 就是一个 atom，不再细切。

### 8.3 对 `mathlib-taste`

以 `SKILL.md` 为主索引，以详细章节为 source variant。

原则：

- 不丢详细文件
- 不只保留压缩版
- 同一条 taste 规则允许有 condensed 版和 detailed 版两个来源

### 8.4 对 `mathlib-guide.md`

按 workflow step 切成 support atom。

### 8.5 对 `agent_b_prompt.core.txt`

按 policy block 切成 policy atom。

切分粒度应以“后续能独立引用”为准，而不是以行数或 token 数为准。

## 9. cluster 级组织方式

### 9.1 review cluster

用于普通审查规则。

cluster 内允许同时出现：

- official variant
- mined variant
- curated variant

但必须满足“同类项”条件。

### 9.2 support cluster

只用于 workflow / tool guidance。

例如：

- `search existing lemma`
- `verify import directly`
- `use #check after finding candidate`

### 9.3 policy cluster

只用于高层审查政策。

例如：

- `source-facing item must not be collapsed into canonical owner`
- `recursive source object must remain public`
- `no non-mathematical control fields in public API`

## 10. category 轴：如何支撑后面的 scalpel

新的 rule lib 必须同时有两条正交轴：

1. **layer 轴**
   - official
   - official-supplement
   - mined
   - curated
   - workflow
   - policy

2. **scalpel 轴**
   - 12 个审查角度

也就是说，一个 atom / cluster 既要知道自己来自哪一层，也要知道自己服务哪把 scalpel。

建议 category 对齐 `DESIGN_V2.md` 的 12 把 scalpel：

1. Surface Style
2. Naming
3. Documentation
4. File / Import / Home / Namespace
5. Proof Shape & Tactics
6. Simp / Rewrite / Normal Form
7. Generalization
8. Typeclass Design
9. Existing API Reuse & Search
10. API / Abstraction Design
11. Source / Core / Bridge Refactor
12. Deprecation / Porting / Meta / PR Hygiene

## 11. review agent 如何消费这个 lib

review agent 不直接读六份源文档，而是读：

- 对应 scalpel 的 runtime view
- 按 layer 做优先级筛选

### 11.1 每把 scalpel 的取数顺序

默认顺序：

1. official
2. official-supplement
3. mined
4. curated
5. support
6. policy

但第 11 把 scalpel 例外：

1. policy
2. mined
3. curated
4. official

因为它本来就是高层抽象审查。

### 11.2 输出要求

每条 finding 至少应能回链到：

- cluster id
- atom id
- source path
- layer

这样后面 reviewer comment 才能“有出处”，而不是模型凭感觉说。

## 12. modify agent 如何消费这个 lib

modify agent 只读 `40_runtime_views/modify/`。

它不应直接读：

- workflow cluster
- policy cluster
- 全量 review cluster

原因很简单：

- workflow 不是 patch recipe
- policy 是验收约束，不是直接修补指令

### 12.1 modify 视图的三档

1. `safe_fix_rules`
   - 可机械执行

2. `guarded_fix_rules`
   - 可产出 patch，但默认人工确认

3. `manual_only_rules`
   - 只允许生成建议，不允许直接修改

## 13. 第一步执行产物

这一步完成后，至少应当有以下产物定义完成：

1. 六份来源的 `source_manifest`
2. rule atom / support atom / policy atom 三类对象定义
3. “同类项合并”规则
4. review/support/policy 三类 cluster 设计
5. 12 scalpel runtime view 设计
6. modify agent 三档视图设计

注意，这一步仍然是**并库设计**，不是实现 patch pipeline。

## 14. 验收标准

这一步完成的标准不是“规则已经能审稿”，而是：

1. 任意一条运行时规则都能回溯到原始来源。
2. 六份材料的对象类型边界清晰，不会互相污染。
3. `mathlib-guide` 没有被误当成普通审查规则。
4. `agent_b_prompt` 没有被误当成普通 lint 规则。
5. 同类项可以被 cluster 化，但原文没有丢失。
6. 后续 12 把 scalpel 都能从 lib 中切出自己的 runtime view。
7. modify agent 只会看到适合它的那部分规则，而不是整个规则宇宙。

## 15. 一句话总结

第一步不是“发明更好的规则”，而是把六份异质材料整理成一个：

- 分层清楚
- provenance 完整
- 只合并同类项
- 能切出 scalpel 视图
- 能切出 modify 视图

的统一 rule lib。
