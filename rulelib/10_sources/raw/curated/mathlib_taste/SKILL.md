# Mathlib Taste — Skill Reference

> Condensed from Official Lean Community Guidelines + 57 batches of PR review analysis
> Last updated: 2026-03-26

---

## 1. Naming

### Official Lean Convention

**Capitalization follows return type:**
- `Prop`-valued predicates → `snake_case` (`Set.Subsingleton`, `Set.Infinite`)
- `Type`-valued definitions / bundled types → `UpperCamelCase` (`QuotientGroup.lift`, `Set.Union`)

**Lemma names describe conclusions, not proof methods.** Include key variable names from the statement.

**`_iff` suffix** for equivalence lemmas (`↔`). Exception: `eq_comm`.

**Variable conventions** (official):
- `G, H` = Groups，`R` = Rings，`K, 𝕜` = Fields，`E, V` = Vector spaces
- `μ, ν` = Measures，`f, g, h` = Functions
- `α, β, γ` = Generic types，`x, y, z` = Elements，`h, h₁` = Hypotheses

**Token ordering**: put the most important variable first. For `∀ i, ∃ j, P i j` → `exists_j_of_forall_i`

**Unicode in lemma names**: ✅ Official允许：`∃ ⊓ ∘ ₓ ⊤ ⊥ ↥` ｜ ❌ Official禁止：`λ ∀ → ×`

**Distinct names for distinct declarations.** Disambiguate with prime suffixes or type tokens, not underscore collision.

**Avoid Unicode operators in lemma names** unless universally established.

### 🔶 Experience Rules (Limited Scope)

**`_of_` pattern**: hypothesis-as-conclusion, e.g., `rank_mul_eq_right_of_isUnit_det`

**`Nat.cast` over `Int.ofNat`** in the surface API

**`deriving` preferred** over manual instance construction

**`uIcc`/`uIoc` tokens** for unordered interval APIs

**`nnnorm`** for non-negative norm notation

**`mulEquiv`/`ofMulEquiv`** over `repr`/`ofRepr` for group representation maps

**Instance names**: `inst<Type>` pattern; base-class instances use `to*`

**Protected aliases** for constructor aliases needing namespace protection

**Keep base name for general form; suffix specialized versions.**

**Explicit named universe parameters** (`u v`) over anonymous `Type _` or `Type*`

**`Is` prefix** for Prop-valued classes where X is a noun. ⚠️ Community convention, not in official naming doc.

---

## 2. Proofs

### Official Lean Convention

**`rfl`** for definitional equality goals; `dec_trivial` for simple constructive proofs.

**`omega`** for Presburger arithmetic; `lia` for linear integer; `ring`/`ring_exp` for ring/field.

**`simp`** as default cleanup tactic; `simp only [...]` when non-terminal; `simp?` for diagnosis.

**Do not squeeze terminal `simp` calls** — squeezed calls are longer and break when lemmas are renamed.

**`calc`** for chained equalities/inequalities: left-aligned, end with simplest expression. `·` bullet for side goals, not indented.

**`have ... := by`** — Official Lean 4: `by` on same line as `have`, regardless of length:
  ```lean
  have h1 : n ≠ k := by apply ne_of_lt; exact h
  ```

**`·` bullet** for separate subgoals in `suffices` and `calc`.

**`fun` over `λ`** in theorem bodies.

**`<|` over `$`** for function application pipes.

**Use `·` over anonymous `_`** in binders: `(· + 1)` not `(_ + 1)`.

### ⚠️ Nuance / Experience

**`erw`** — avoid; prefer `have` inside `rw` directly. Community convention, not officially banned.

**`change`** — avoid; prefer `haveI` + `simp` instead.

**`haveI`** when typeclass instance affects elaboration; `have h :=` for named hypothesis; `let x :=` for simple bindings.

**`ext1`/`ext`** for structure extensionality; `@[ext]` on base extensionality lemmas.

**`rw`** each step should advance; `rwa [h]` when rewrite closes the goal.

**`refine foo ?_`** (not `refine' foo _`); `exact` preferred over leaving subgoals.

**`unfold`** for definitions; `dsimp` for simplifiable parts only.

**🔶 `rintro` over `intro; cases`** — only for specific induction patterns.

**🔶 `omega after dsimp`** — only for Nat bit manipulation.

---

## 3. Generalization

### Core Principles

**Minimize hypotheses** — delete unnecessary ones; prefer weaker typeclasses.

**Prefer typeclass over explicit hypothesis** when both suffice.

**When generalizing**:必须有明确数学动机；已有引理支持；不破坏现有API。

### 🔶 Experience Rules (Domain-Specific)

**泛化层级** (generalization ladder):
- Prop-valued hom → prefer `[Mono/Epi]`
- Type-valued hom → prefer `[Mono/Epi]`
- Set/metric → `[Continuous]`
- Group/Ring → `[AddCommGroup]`

**`FunLike` over `CoeFun`** for new typeclass design.

**`IsCobounded` over `IsBounded`** — only for BoundedFilter API.

**`SFinite` over `SigmaFinite`** — for measure theory API.

**`NullMeasurableSet` over `MeasurableSet`** — specific measure theory migrations only.

**`Submonoid` reuse principle** — prefer `AddSubmonoid` over custom inductive subtypes.

**`MonoidHomClass` generalization** for homomorphism APIs.

**Incremental algebra structure instances** over monolithic ones (faster TC inference).

**`borelize E`** — only to avoid explicit `[MeasurableSpace E]` when only needed in proof.

**Do not define `Classical.choose`-based canonical embeddings** — creates misleading API.

**Add both `On` and non-`On` variants upfront** — retrofitting `On` variants later is painful.

**🔶 `Finite` over `Fintype`** — only in universe-polymorphic contexts, and only with clear mathematical motivation. Not a universal upgrade.

---

## 4. API Design

### Official Lean Convention

**`@[deprecated]` on rename** — always add deprecated alias with `since` date.

**`noncomputable` does not propagate upward.**

**`abbrev` over `def`** when transparency is needed. ⚠️ Requires performance evidence; not unconditional.

**Avoid priority conflicts** in typeclass instances; use `priority` for disambiguation.

**Avoid defeq abuse** — different structure types should not use defeq equivalence.

**Keep canonical names and disambiguate locally** rather than renaming.

**`#align` is obsolete** in new code — only for Lean 3 porting.

### 🔶 Experience Rules (Limited Scope)

**`@[simps]` on projections** by default, especially for category theory structures.

**`assert_not_exists`** to prevent unintended transitive imports.

**`@[(reassoc (attr := simp))]`** on naturality/commutativity lemmas. 🔶 Only in category theory API contexts.

**`@[mk_iff]` on inductives** for auto-generated `iff` lemmas.

**`@[reducible]` on projection helpers** 🔶 Only in SetLike/Mem scenarios.

**`RingHomProperty` as `abbrev`** for dot notation in ring morphisms.

**`copy` function with explicit `LE` args** for order.copy generalizations.

**Protect `Function.Commute`** to avoid ambiguous overloads.

**Attribute conventions**: `@[ext]`, `@[simp]`, `@[simps]`, `@[norm_cast]`, `@[gcongr]`, `@[reassoc]`, `@[deprecated]`.

**Notation**: define with `notation` command; document notation definitions; avoid overloading `+`, `*` without justification.

**`IsDenseSubsite`** for unifying multi-hypothesis typeclasses.

**`of_map` + `map_iff` lemma pair** for square preservation properties.

---

## 5. Documentation

### Official Lean Convention

**Complete sentences** end with periods; imperative descriptions (e.g., "Apply...") do not.

**Mathematical terms** in correct case (`subgroup`, not `SubGroup`).

**Capitalize** sentence beginnings and lemma name references: ``Use `@[mul_left_neg]`.``

**Docstring format**:
```
/--
Description of what the declaration does.

Explanation of what this means mathematically.
-/
```

**Module docstring** with `# Module Name` header, followed by `## Main definitions`, `## Notation`, `## References`.

**Variable descriptions** in docstrings: `- \`x : α\` — description`.

**Long proofs (50+ lines)** need explanatory comments; break into steps.

**Reference named theorems in bold**: ``Use `@[mul_left_neg]`.``

**Link to famous theorems**: `See also Nat.prime_iff_fac_equiv_neg_one (Wilson's theorem).`

**Docstring spelling must match** the Lean identifier it documents.

**Use backticks** for Lean identifiers in docstrings.

**TODO comments** should record the full desired statement, not vague notes.

**Unicode/LaTeX consistency** — prefer established conventions.

**LaTeX in doc strings**: `$...$` or `\(...\)` for math.

**`#lint docBlame`** — run to check for missing doc strings.

---

## 6. Deprecation, Porting Notes, and Meta

### Official Lean Convention

**Deprecation format**:
```lean
@[deprecated "use Y instead" (since := "YYYY-MM-DD")]
alias X := Y
```
Use ISO date format `YYYY-MM-DD`.

**6-month deprecation window** — deprecated declarations can be deleted 6 months after deprecation date.

**Alias pairs** — create aliases in both directions when symmetric.

**Deprecated aliases belong at destination** (new name), not source.

**Porting note format**:
```lean
/- Porting note: explanation of what changed.
After the port this can be removed. -/
```

**`#align` is obsolete** — only for Lean 3 porting; do not use in new code.

**`lake exe lint-style`** preferred over `scripts/lint-style.sh`.

### Meta Code Conventions

**`unsafe` functions** need docstrings explaining the precondition the caller must guarantee.

**`to_additive existing`** when the additive counterpart already exists — avoids duplicate-name errors.

**`let goal ← getMainGoal`** (with `←`) not `let goal := ← getMainGoal` — the `:=` form can bind incorrectly.

**`Id.run do`** for early returns in multi-case tactic functions — ensures `return` exits the function, not the monad.

**`noncomputable`** with a comment linking to the upstream tracking issue when used for compilation performance reasons.

**Meta-level changes** must include test cases (`example` declarations or `#guard_msgs`).

**Use Lean linters over Python scripts** — Python can't see Lean's elaboration state.

**Performance changes require benchmarking** before merge — a speedup in one place may cause regression elsewhere.

**`termination_by x => x`** over `termination_by _ => x` — explicit naming expected.

**`space` after `←`** in do-blocks: `x ← expr` not `x←expr`.

**Use interpolated strings** (`s!"..."`) in `throwError` messages.

---

## 7. Common Patterns

**Dual/involutive patterns** — use `@[simps]` on `Dual` definitions.

**Instance composition**:
```lean
instance [Mono f] [Mono g] : Mono (g ∘ f) := ...
```

**`OfNat` lemmas**:
```lean
@[simp] lemma ofNat_eq_coe {n} : OfNat.ofNat n = (n : α) := rfl
```

**Use existing APIs** rather than rebuilding proofs.

**`psum`** (power sum) notation for `∑ i, X_i^n`.

**`bif`** for Bool-result conditionals; `if` for propositions.

**`nonZeroSMulDivisors`** extends `nonZeroDivisors` pattern for monoid action contexts.

---

## 8. PR and Review Process

**Atomic PRs** — split unrelated changes; 50+ file changes need splitting.

**File moves** need import delta reporting.

**`maintainer merge`** as final-review signal. 🔶 Only for specific maintainer conventions.

**Coordinate before duplicating** large refactors.

**Commit types**: `feat:`, `fix:`, `docs:`, `style:`, `refactor:`, `test:`, `chore:`

**Commit format**:
```
area: Short description

Detailed description (optional)

Co-authored-by: ...
```

**PR title format**: `[area] Title description`, `[compat] Title`, `[no-ci] Title`.

**Merge criteria**: CI passes + at least one maintainer approve + no unresolved comments.

**Review hygiene**: be specific about location; explain why; suggest solution or direction.

**Shell script**: `bash -o pipefail`; separate lines not semicolons; exit codes ≤125.

---

## Appendix A: Systematic Bias Warning

**Reviewers are experienced formalizers** — foundational taste issues (e.g., simple `have` usage) are not captured.

Rules skew toward advanced/specialized contexts. Low-activity PRs (bots, trivial changes) are underrepresented.

Treat 🔶 experience rules as working hypotheses, not absolute standards.

---

## Appendix B: Rule Quality Guide

| Status | Meaning |
|--------|---------|
| *(no marker)* | Official Lean Community rule, verified against source |
| ⚠️ | Experience rule with known nuance — verify before applying |
| 🔶 | Experience rule with limited scope — applies only in the indicated domain |

**Before applying any rule**, ask: is this an official rule or an experience rule? Is my PR in the right scope for this rule?
