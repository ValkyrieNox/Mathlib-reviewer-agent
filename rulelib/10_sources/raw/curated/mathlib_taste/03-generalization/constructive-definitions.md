# Constructive Definitions

## Use Canonical Elements Instead of `Classical.arbitrary`

When a type has a canonical element (e.g., `0` for `LinearOrderedAddCommGroup`), use it directly.

**Do:** Use `0` as a canonical element
**Don't:** Reach for `Classical.arbitrary` to construct an element

## Bake Explicit Parameters Instead of Using `Classical.arbitrary`

Define functions with explicit parameters so clients can pass `Classical.arbitrary` as a fallback if needed, rather than baking it into the definition.

**Do:** `def make (f : ∀ (i : ι), V i) := ...` — client passes `Classical.arbitrary` if desired
**Don't:** `def make := Classical.arbitrary ...` — bakes in non-constructivity

## When `Classical.arbitrary` Is Acceptable

- As a **client-side** fallback passed to a definition with an explicit function parameter
- When the definition genuinely requires a choice and no canonical element exists

**Not acceptable:** Baked-in as an implementation detail that prevents computational use.

## Prefer Local Classical Scope

Classical reasoning should be scoped as tightly as possible.

**Do:** Use local `classical` blocks or local instance declarations around the proofs that need them.
**Don't:** Add file-wide `open Classical` for isolated proof obligations.

## `FunLike` Over `CoeFun` for New Typeclass Design

When designing a function-like class for a new type (especially morphisms), prefer inheriting from `FunLike` over `CoeFun`.

**Do:** Use `FunLike` with explicit `F α (fun _ => _)` structure; use `FunLike.ext` for extensionality reasoning
**Don't:** Use `CoeFun (F) (fun _ => α)` for new morphism typeclasses

**Why:** `FunLike` provides better typeclass inference hooks, a more extensible API, and `FunLike.ext` is cleaner than `Subtype.eq funext`.

**Reference (PR 7128, eric-wieser):**
> "FunLike is preferred in newer parts of the library."

## Incremental Algebra Structure Instances Over Monolithic Ones

When adding multiple algebra structure instances to a new type, prefer registering intermediate structures like `NonUnitalNonAssocSemiring`, `NonUnitalSemiring`, etc. rather than only the monolithic `Semiring`.

**Do:** Register `NonUnitalNonAssocSemiring`, `NonUnitalSemiring`, `Semiring` incrementally
**Don't:** Only register `Semiring` — forces TC to solve all inherited fields at once

**Why:** Intermediate structures reduce typeclass inference load and speed up compilation. Monolithic structures have many inherited fields that TC must solve; incremental structures break the search space.

**Reference (PR 7106, j-loreaux):**
> "Having `NonUnitalNonAssocSemiring` makes things faster since it is not trying to fill in all the big structures at once."

## `nonZeroSMulDivisors` Extends `nonZeroDivisors` Pattern

When defining a "non-zero divisors" concept for a monoid action `M × α → α`, name it `nonZeroSMulDivisors` and structure the API as an extension of `nonZeroDivisors`.

**Do:** `nonZeroSMulDivisors` with `ZeroMemClass` for the element class
**Naming rationale:** Mirrors how `nonZeroDivisors` is structured, extended to monoid action context

**Reference (PR 7138, eric-wieser):**
> "A `nonZeroSMulDivisors` is the monoid action version of a `nonZeroDivisors`."

## `borelize E` to Avoid Explicit `[MeasurableSpace E]` in Statement

When a measure theory lemma's proof needs `[MeasurableSpace E]` but the statement does not logically require it, use `borelize E` inside the proof body.

**Do:** State the lemma without `[MeasurableSpace E]`; use `borelize E` in the proof when needed
**Don't:** Add `[MeasurableSpace E]` as a lemma hypothesis when it only appears in the proof body

**Reference (PR 7167, sgouezel):**
> "You shouldn't need to have a measurable space structure on `E` in the statement. If you need it in the proof, you can use `borelize E`."

## Drop Unnecessary Hypotheses That Follow from Other Premises

When a hypothesis is logically redundant (it follows from other premises), remove it from the statement and strengthen the result.

**Do:** If `IsEmpty s` is not needed because `interior (closure s) = ∅` already characterizes the property, remove `IsEmpty s`
**Don't:** Add extra structural conditions to a definition when an equivalent formulation exists without them

**Reference (PR 7180, alreadydone):**
> "I don't think the `IsEmpty` hypothesis is necessary for this definition. `interior (closure s) = ∅` already characterises nowhere dense sets."

## Do Not Define Non-Canonical Structure Embeddings with `Classical.choose`

When a structure (e.g., a quotient type like `PSL`) lacks a canonical embedding into another structure (like `SL`), do not define one using `Classical.choose`. This creates a misleading API that suggests a canonical choice when none exists.

**Do:** Define explicit lift functions or bundled morphisms rather than a standalone `Classical.choose`-based map
**Don't:**
```lean
noncomputable def sl : PSL → SL := Classical.choose a.exists_rep
```
**Why:** Users may unknowingly rely on the choice being deterministic, leading to subtle bugs. `Classical.choose` makes an arbitrary choice explicit in a way that can silently break properties that depend on canonicity.

**Reference (PR 7791, eric-wieser):**
> "That `sl` looks like a bad idea to me."
