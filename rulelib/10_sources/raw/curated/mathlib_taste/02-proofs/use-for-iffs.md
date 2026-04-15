# `use` and `exists` Tactics

## Keep `use` and `exists` for Existential Goals

**Do:** Use `use` and `exists` only when the goal shape is existential.
**Don't:** Use `use` or `exists` to prove iff goals.

## Prefer Lean 4 Existential Binder Shape

**Do:** Write existential goals and lemmas as `∃ x, p x ∧ q x`.
**Don't:** Keep binder-head forms such as `∃ x (hx : p x), q x` in new Lean 4 statement surfaces.

## Prefer `refine` for Multi-Witness Existentials

**Do:** Use `refine ⟨w₁, w₂, w₃, ...⟩` when one existential proof introduces multiple witnesses.
**Don't:** Stack many separate `use` commands when one `refine` constructor keeps the witness shape explicit.

## Choose `use` or `use!` by Goal Complexity

**Do:** Use `use` for direct one-step witness introduction and use `use!` when nested one-constructor goals or subtype wrappers need automatic flattening.
**Don't:** Expand nested witness construction into brittle manual constructor chains when `use!` can express the same proof shape directly.

## `@[mkiff]` Generates `iff` Variants for Inductive Predicates Automatically

When an inductive predicate needs `iff`-form lemmas (forward and backward directions), `@[mkiff]` can generate them automatically rather than writing them manually.

**Do:** Use `@[mkiff]` on inductive predicates where both directions are needed
**Don't:** Manually write separate directional lemmas and `iff` lemmas for inductive predicates

**Rationale:** `@[mkiff]` generates the iff lemma from the inductive structure. If an existing iff lemma can be proved by simply rewriting with the inductive predicate name, remove the redundant lemma.

**Reference (PR 8785, alreadydone):**
> "`@[mkiff]` is useful for inductive predicates where both directions are needed."

## Use `@[mkiff]` for Inductive Predicate Lemma Generation

When an inductive predicate has associated lemmas needed in `iff` form, the `@[mkiff]` attribute can generate them automatically.

**Do:** Consider `@[mkiff]` for inductive predicates where both forward and backward directions are needed as separate lemmas
**Don't:** Manually write `iff` lemmas for inductive predicates when `@[mkiff]` can generate them

**Reference (PR 6723, kkytola):**
> "`@[mkiff]` is useful for inductive predicates where both directions are needed."

## Provide `Iff` Variants for Key Lemmas Upfront

When a key lemma exists in directional form (`a → b`), consider also proving and naming the `iff` form when the converse is also true and useful.

**Do:** State `key_lemma : A ↔ B` as the primary lemma when both directions hold
**Don't:** Only prove one direction and make users derive the other

**Reference (PR 6728, eric-wieser):**
> "I think the suggestion was to prove the `iff` version directly first, rather than building up separate directional lemmas."

## Provide the General `_iff` Lemma; Callers Use `linarith` for Specific Cases

When an `_iff` lemma has a natural general form with combined inequality hypotheses, provide the general version as the canonical `_iff` lemma. Callers with specific inequality hypotheses can use `linarith` to close the goal after applying the iff.

**Use:** `arg_mul_eq_add_arg : (x * y).arg = x.arg + y.arg ↔ arg x + arg y ∈ Set.Ioc (-π) π` — general combined form
Then callers write: `(arg_mul_eq_add_arg hx₀ hy₀).mpr (by rw [Set.mem_Ioc]; constructor <;> linarith)`
**Avoid:** Creating many specialized `_iff` lemmas with different inequality splits when one general lemma suffices

**Why:** The more general `_iff` lemma is reusable across many callers. The specific inequality handling is delegated to `linarith`, which is already a standard proof step.

**Reference (PR 8346, jsm28):**
> "My inclination is that the main version of this lemma should actually have the inequality hypotheses in terms of `arg x + arg y`... then callers with separate inequalities on each argument can use `⟨by linarith, by linarith⟩` themselves as needed. In fact that more general version is true as an `iff`, though the other direction of the `iff` is probably rather less often useful."
