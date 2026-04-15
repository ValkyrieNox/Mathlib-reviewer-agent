# 10-official/ — 官方 Lean Community 规则

> ✅ 本目录内容已从官方来源页面提取完成。
> 上次更新：2026-03-26

## 来源页面

| 页面 | URL | 状态 |
|------|-----|------|
| Library Style Guidelines | https://leanprover-community.github.io/contribute/style.html | ✅ 已填充 → `code-style.md` |
| Naming Conventions | https://leanprover-community.github.io/contribute/naming.html | ✅ 已填充 → `naming-conventions.md` |
| Documentation Style | https://leanprover-community.github.io/contribute/doc.html | ✅ 已填充 → `documentation-style.md` |
| PR Review Guide | https://leanprover-community.github.io/contribute/pr-review.html | ⬜ 未填充 |
| Commit Conventions | https://leanprover-community.github.io/contribute/commit.html | ✅ 已填充 → `commit-conventions.md` |

---

## 规则分层说明

| 层 | 定义 | 处理方式 |
|----|------|---------|
| 官方规则 | 直接来自官方来源页面 | 直接使用，以官方为准 |
| 经验规则 | 从 57 批 PR review 中提炼 | 需对照官方，标注适用范围 |
| 实现细节 | 与库贡献 taste 无关的内部实现 | 删除或移出 skill |

---

## 与官方冲突的 SKILL.md 规则（需修正）

以下 SKILL.md 规则与官方规则矛盾，已在 SKILL.md 中修正：

| SKILL.md 规则 | 官方规定 | 冲突说明 |
|-------------|---------|---------|
| "Multi-word identifiers: snake_case for ALL" | Type-returning functions → UpperCamelCase | 第一条规则过宽，已修正 |
| "Internal Persistent Commands Use `%` suffix" | 代码风格规范中无此规则 | 内部实现细节，非 taste 规范，已删除 |
| "Unicode operators unless universally established" | 官方明确允许 `∃ ⊓ ∘ ₓ ⊤ ⊥ ↥` 等符号 | 过于宽泛，已修正表述 |
| "`abbrev` over `def`" (unconditional) | 官方：`abbrev` 用于 transparency，性能证据 required | 缺少前提条件，已标注适用范围 |
| "6 months" deprecation rule | 官方：deprecated declarations 可在 6 个月后删除 | SKILL.md 未提及此规则，已补充 |

---

## 官方规则摘要

### naming-conventions.md 要点

- **大小写分类型**：
  - Props / predicates / 返回 `Prop` 的函数 → `snake_case`
  - Types / Sort / 返回 `Type` 的函数 → `UpperCamelCase`
  - 例外：数学符号 `∃ ⊓ ∘ ₓ ⊤ ⊥ ↥` 等可用于 lemma names
- **Lemma 命名**：描述结论而非证明方法；包含关键变量名
- **变量命名**：G/H=群，R=环，K/𝕜=域，E/V=向量空间，μ/ν=测度
- **Token 顺序**：`exists_j_of_forall_i` 而非 `forall_i_exists_j`

### code-style.md 要点

- **Line length**：≤ 100 字符
- **`have` / `let`**：`by` 与 `have` 同行，不关长度
- **匿名函数**：用 `·` 而非 `λ`；用 `fun` 而非 `λ`
- **`calc`**：左对齐，`·` 不缩进
- **simp**：非终局 simp 不要 squeeze；终局 simp 可 squeeze
- **Transparency**：`def` = semireducible；`abbrev` = reducible（需性能证据）
- **Normal forms**：`s.Nonempty` 而非 `∃ x, x ∈ s`
- **Deprecation**：6 个月后可删除 deprecated declarations

### documentation-style.md 要点

- 每个 definition 和主要 theorem 必须有 docstring
- 完整句以句号结尾；祈使描述不结尾
- Lean 标识符用反引号：`` `foo` ``
- 引用 theorem 用粗体：``Use `@[mul_left_inv]`.``
- 数学术语正确大小写：`subgroup` 而非 `SubGroup`
