# Struct Transition

## Prefer `..` Structure Update Notation When Possible

When constructing or updating structures, use `..` to fill remaining fields from an existing structure.

**Do:** `{ toFun := f, .. toLinearMap g }` or `TensorProduct.ext <| ext <| fun m n => ...`
**Don't:** Spell out every field explicitly when `..` can fill from a matching parent structure

**Exception:** Only spell out fields when `..` is insufficient or unclear. PR 6035, PR 6057.

**Rationale:** `..` reduces verbosity and makes structure updates more maintainable.

## Check Composite Morphism Extensibility Proofs for Simplification

When writing composite morphism extensibility proofs (e.g., `TensorProduct.ext <| ext <| fun m n => LinearMap.ext <| fun p => rfl`), check whether the full form is necessary.

**Do:** Check if the composite can be simplified — sometimes `rfl` alone suffices after proper structure arrangement
**Don't:** Keep over-elaborate composite extensibility proofs when a simpler form exists

**Example (PR 6035):** A `TensorProduct.ext <| ext <| fun m n => LinearMap.ext <| fun p => rfl` was reviewed for simplification.

## Use Named Field Projections After Structure Refactors

**Do:** Replace legacy anonymous projections such as `.1.field` with named field accessors such as `.field` when a type is promoted to a structure.
**Don't:** Keep `.1.field` access in refactored structure APIs.

## Prefer `protected` Fields over Restoring `@[protect_proj]`

**Do:** Mark structure fields `protected` when namespace-qualified access is required.
**Don't:** Restore deprecated or commented `@[protect_proj]` attribute usage in new or ported structure code.

## Structure Field Docstrings: Reference the Structure, Not Individual Fields

When documenting structure fields, avoid referencing specific field names (like `.1`, `.2`) since subtypes may extend the parent structure and change field indices.

**Do:** "The carrier of the submodule" — describes the field's role in the structure
**Don't:** "Field `.1` contains the carrier" — field index is fragile under structure extension

**Reference (PR 6310, YaelDillies):**
> "Docstrings should not reference structure fields directly since extending structures changes field indices."

## Use `CanLift` Instance for Clean Bundled-from-Unbundled Construction

When defining a coercion or lifting from an unbundled predicate (e.g., `Summable` from a countably-supported function) to a bundled structure, prefer a `CanLift` instance over manual structure construction.

**Do:**
```lean
instance canLift : CanLift (ConvexCone 𝕜 E) (PointedCone 𝕜 E) (↑) ConvexCone.Pointed where
  coe = ...
  cond := ...
```
**Don't:** Provide only a bare coercion without a `CanLift` instance, forcing users to construct the bundled object manually

**Reference (PR 6437, eric-wieser):**
> "It would be nice to have a `CanLift` instance in terms of this definition."

## Minimal Structure Extension: Add Only What You Need

When extending an existing structure, prefer extending the minimal structure that provides the needed fields rather than a larger structure.

**Do:** Extend `LocalEquiv` to add `open_source` and `open_target` fields for local diffeomorphisms
**Don't:** Extend `LocalHomeomorph` when the continuity fields follow from the new fields anyway

**Why:** Extending a larger structure than necessary adds fields that must be filled correctly, increasing boilerplate and coupling. Starting from the minimal structure keeps the extension clean.

**Reference (PR 8736, fpvandoorn):**
> "If you extend `LocalHomeomorph`, you get the fields `continuousOn_toFun` and `continuousOn_invFun`, which follow from the new fields. Maybe only extend `LocalEquiv`?"

## Remove Redundant Structure Fields in Instances

When a structure instance inherits fields from parent structures, do not repeat fields that are already determined by the parent instances.

**Do:**
```lean
instance DirectSum.commRing : CommRing (⨁ i, A i) :=
  { DirectSum.ring A, DirectSum.commSemiring A with }
```
**Don't:** Repeat `one := 1`, `mul := (· * ·)`, `zero := 0`, `add := (· + ·)`, `neg := Neg.neg` when the parent instances already supply these.

The `with {}` syntax fills no new fields and makes the instance definition self-documenting as "just combine these parent structures." This also removes overspecified fields that can hurt performance (fewer definitional equalities to check).

(PR 6965, mattrobball: performance improvement by removing overspecified fields)

**Also applicable to:**
- `Group αˣ` instances: remove `one := 1` when parent supplies it
- `AddMonoid (Additive α)` instances: remove `zero := 0`, `add := (· + ·)` when parent supplies them
- `Module.compHom`: remove `smul := SMul.comp.smul f` when `SMul` is inherited

## Add Return Type Annotation on `simps` Projections

When using `@[simps]`, add an explicit return type annotation on projections that would otherwise require `@` at call sites.

**Do:** `@[simps] def finEquiv : BitVec w ≃ Fin (2 ^ w) where ...` — explicit return type avoids needing `@` in uses
**Don't:** `@[simps] def finEquiv where ...` — forces `@ finEquiv_apply` at call sites

**Why:** Without an explicit return type, the projection's type may not be defeq to what callers expect, requiring `@` to force elaboration. The explicit annotation fixes this.

**Reference (PR 8711, eric-wieser):**
> "```suggestion
@[simps]
def finEquiv : BitVec w ≃ Fin (2 ^ w) where
```

To avoid needing the `@`."

## Provide `SMulCommClass` and `IsScalarTower` Instances for Scalar Interactions

When a structure has scalar multiplication interactions (especially with a nonnegative scalar type), provide the canonical `SMulCommClass` and `IsScalarTower` instances to maintain compatibility with the module hierarchy.

**Do:** Add `instance [IsScalarTower 𝕜 𝕜' E] : IsScalarTower 𝕜≥0 𝕜' E` for the nonnegative-scalar subspace
**Don't:** Leave scalar interaction structures implicit when the structure is a `Submodule`-like object

**Reference (PR 6437, eric-wieser):**
> "Can you add the `SMulCommClass` instances too? ... Can you also have the `OrderedSMul` instance?"

## Use `Function.RightInverse` as the Foundation, Derive `Surjective` as a Corollary

When a lemma needs both a right-inverse statement and a surjectivity statement, define the right-inverse version first and derive the surjective version from it.

**Do:** `def rTensor.inverse_ofRightInverse {h : P → N} (hgh : Function.RightInverse h g)` — define via right inverse
**Don't:** State the surjective version as the primary definition when the right-inverse form is more natural and general

**Reference (PR 6447, eric-wieser):**
> "Can you define this in terms of `RightInverse` instead of surjective, and then prove the surjective one in terms of this one?"

## Use `∀` as the Definition Level for Polymorphic Exactness Properties

When defining a generic property that should apply to multiple morphism types (e.g., `Exact` for `LinearMap`, `AddMonoidHom`), define it with a plain `∀` quantifier over functions rather than with type-specific `ker`/`range`.

**Do:**
```lean
def Exact {P M N} [Zero P] (f : M →ₗ[R] N) (g : N →ₗ[R] P) : Prop :=
  ∀ y, g y = 0 ↔ y ∈ Set.range f
```
**Don't:** Define separate `Exact` structures for each morphism type, causing API duplication

**Rationale:** A plain `∀`-level definition works uniformly across `LinearMap`, `AddMonoidHom`, and plain functions. Supporting lemmas (`Exact.linearMap_ker_eq`, `Exact.addMonoidHom_ker_eq`) convert to type-specific forms.

**Reference (PR 6447, eric-wieser):**
> "Can we define this as `∀x, g x = 0 ↔ x ∈ set.range f` so that we can have a single definition for all morphisms?"

## Avoid `with` in Structure Instances When It Causes Elaboration Slowdowns

When constructing a structure instance that inherits from a parent structure, avoid using `with` if it introduces slow `let src := ...` bindings in the compiled term. Inline fields directly instead.

**Do:** Inline structure fields rather than using `with` to refer to parent structure fields
**Don't:** Use `with` in structure instances that cause significant elaboration slowdown

**Rationale:** The `with` construct can introduce auxiliary `let` bindings that cause timeouts in instance synthesis. Inline the fields directly for better performance.

**Reference (PR 6447, mattrobball):**
> "I think the code reads better if, when using an instance of the/a parent structure, that you inline it instead of using `with`. `with` is better for when you break direct inheritance but still have all the fields."

## `toLinearMap` Is No Longer the Preferred Simp-Normal Form; Use Coercions

When stating lemmas about linear maps, `toLinearMap` may not be the simp-normal form in Lean 4. Prefer lemmas stated in terms of the coercion or the explicit application form.

**Do:** State lemmas in terms of the coercion `↑f : M →ₗ[R] N` or application `f x`
**Don't:** Assume `toLinearMap` will simplify in `simp` — it may not be the normal form anymore

**Reference (PR 6447, eric-wieser):**
> "I suspect `toLinearMap` is no longer the simp-normal form, and the preferred spelling uses a coercion instead."

## Derive `Coe` Instances via Structure Inheritance, Not Explicit `infer_instance`

When a structure `B` is defined as a refinement of structure `A`, derive the `Coe` instance through the structure inheritance mechanism rather than writing an explicit `Coe` with `infer_instance`.

**Do:** Let the `Coe` instance be synthesized through structure inheritance (`Submodule` of `Set`)
**Don't:** Write explicit `instance : Coe (PointedCone 𝕜 E) (ConvexCone 𝕜 E) := by infer_instance` when the coercion should follow from the structure definition

**Reference (PR 6437, YaelDillies):**
> "Isn't that already inferred? ... Wait sorry, of course it is not. I meant you should remove it."

## Protect `Function.Commute` to Prevent Namespace Clashes

When `Function.Commute` is opened alongside a local `Commute` class in a refactor that introduces many `_root_.Commute` references, consider protecting `Function.Commute`.

**Do:** If the diff becomes noisy with `_root_.Commute` references, use `open Function (Commute)` to disambiguate without protecting globally
**Don't:** Leave `Function.Commute` unprotected when many local `Commute` instances cause systematic name-lookup ambiguity

**Reference (PR 6456, eric-wieser):**
> "Would the diff be better if we used `open Function (Commute)` in the very function-y files?"
> "To justify this change, are there any existing `_root_.Commute`s that can now be simplified to `Commute`, and if so can you include them in the PR?"

## Use `nnnorm` Token for Non-Negative Norm Notation

When introducing notation for a norm that is always non-negative, prefer the `nnnorm` token over Unicode variants.

**Do:** Define notation using `nnnorm` (nonnegative norm) token
**Don't:** Use ad-hoc Unicode notation for non-negative norm when `nnnorm` is the mathlib standard

**Reference (PR 6487, joneugster):**
> "The *spectral radius* is the supremum of the `nnnorm` (`‖·‖ₙ`) of elements in the spectrum."

## Use `open scoped` Rather Than `namespace` for Opening Existing Notation

When opening an existing scoped notation (e.g., `Nonneg`) for use in a file, prefer `open scoped Nonneg` over `namespace Nonneg ... end Nonneg`.

**Do:** `open scoped Nonneg` — opens notation without creating a new namespace
**Don't:** Wrap code in `namespace Nonneg ... end Nonneg` when only using existing notation from that scope

**Reference (PR 6437, YaelDillies):**
> "Why not just `open scoped Nonneg`?"

## Use `:=` Over `where` in Structure Instances to Avoid Repetition

When a structure instance defines multiple fields using the same variable, prefer `:=` syntax over `where` to avoid repeating the variable name.

**Do:**
```lean
instance : SomeClass M :=
  { field1 := h1
    field2 := h2 }
```
**Don't:** `where` syntax that repeats `M` for each field when `M` is the only variable

**Rationale:** `:=` lets you state the type once at the top, avoiding the repetition of binder names. PR 6752, PR 6779.

**Reference (PR 6752, eric-wieser):**
> "Using `:=` instead of `where` ... is nicer since you don't repeat `M`."

## Dot Placeholder `.` in Instance Proofs

When a structure instance field's proof is inferable or trivial, use the `.` placeholder syntax instead of naming the variable explicitly.

**Do:** `field := .` when the expected proof is structurally inferable
**Don't:** Write `field := by trivial` or name a variable when `.` suffices

**Reference (PR 6752, eric-wieser):**
> "The `.` is a useful trick to know for instance proofs."

## Use `aesop catamorphism` for Structure Instance Proofs

When a structure instance proof follows a predictable catamorphism pattern (folding through structure fields), `aesop catamorphism` can simplify the proof.

**Do:** Consider `aesop catamorphism` for structure instance proofs with repeated field-handling patterns
**Don't:** Overuse `aesop` in simple straightforward instance proofs where the proof is already clear

**Reference (PR 6723, eric-wieser):**
> "`aesop catamorphism` is a useful tool for structure instances."

## Use `have` to Establish Intermediate Results in Instance Proofs

When an instance proof needs an intermediate lemma established before continuing, use `have` to structure the proof cleanly.

**Do:** Use `have` to name intermediate results before the main conclusion in instance proofs
**Don't:** Inline all intermediate reasoning without naming it when naming helps readability or reuse

**Reference (PR 6752, eric-wieser):**
> "Using `have` to set up intermediate results in instance proofs is a clean pattern."

## Upgrading to `Equiv`? Use `*Equiv` Naming Pattern

When upgrading a function declaration to an equivalence (`Equiv`), name it following the established `*Equiv` pattern for consistency with `MulOpposite`, `AddOpposite`, etc.

**Do:** `reverseOpEquiv` following `reverseEquiv` pattern
**Don't:** Introduce inconsistent naming when upgrading to equiv

**Reference (PR 6783, eric-wieser):**
> "`reverseOpEquiv` is the right naming pattern."

## Handle Universe Level Differences Between `Prod` and `Pi` Types

When a definition involves both `Prod` and `Pi` types, universe level differences can cause elaboration issues. Use explicit universe annotations when `to_additive` or similar attributes don't infer levels correctly.

**Do:** Add explicit `[Univ G]` annotations when universe levels differ between `Prod` and `Pi` components
**Don't:** Assume `to_additive` or structure inference handles universe level differences automatically

**Reference (PR 6723, eric-wieser):**
> "When universes go wrong with Prod and Pi types, explicit annotations help."


## Separate Definitions to Avoid Dot Notation Breakage

When a single formal definition serves multiple purposes (e.g., bilinear and sesquilinear forms), consider splitting into separate definitions to avoid dot notation conflicts and structure complexity.

**Do:** Separate `polarBilin` (plain bilinear) from `polarBilinForm` (form) to avoid structure conflicts and dot notation breakage
**Don't:** Overload one definition to handle multiple purposes, causing dot notation to select the wrong structure

**Rationale:** Dot notation can break when structures are nested or when one definition is used in multiple typeclass contexts. Separate definitions are cleaner and avoid subtle elaboration failures.

**Reference (PR 7569, eric-wieser):**
> "Dot notation breaks if you use the same structure for both."

## Move Lemmas to Their Natural File Home

When a lemma belongs more naturally in another file, move it there rather than keeping it in a file where it's conceptually out of place.

**Do:** Move a lemma about linear algebra to the linear algebra file, or a lemma about algebra to the algebra file
**Don't:** Keep lemmas in an unnatural location just because the PR already touched another file

**Rationale:** Keeping lemmas in their natural home makes them discoverable and maintains coherent file organization.

**Reference (PR 7533, sgouezel):**
> "This lemma would be better placed in `RingTheory/Polynomial/` (it's about polynomials)."

## Keep Related Algebraic Material in One File

When algebraic content is tightly related (e.g., a polynomial identity that belongs with the algebraic structure it describes), keep them in the same file rather than splitting across unrelated files.

**Do:** Keep algebraic material about `FormalMultilinearSeries` in `FormalMultilinearSeries.lean`
**Don't:** Move algebraic material to an unrelated file just to reduce file size

**Rationale:** Related algebraic material is easier to find and maintain when kept together. Moving it to an unrelated file reduces discoverability.

**Reference (PR 7552, eric-wieser):**
> "I think it would be cleaner to keep this algebraic material in the same file."

## Make Instance Arguments Explicit Unless Typeclass Inference Is Specifically Needed

Instance arguments should be explicit by default unless there is a specific reason for implicit inference. This improves error messages and makes the API easier to understand.

**Do:** Make instance arguments explicit when the instance is not needed for typeclass resolution on the main goal
**Don't:** Mark instance arguments implicit when that causes confusing elaboration failures

**Rationale:** Implicit instance arguments can cause surprising elaboration failures when the instance is actually needed but not found. Making them explicit avoids this.

**Reference (PR 7567, eric-wieser):**
> "These arguments should be explicit, not implicit instance arguments."

## Type Synonyms Need Constructor/Projection Commitments

Introducing a type synonym is an API commitment, not just a notation change.

**Do:** Add constructor/projection functions and simp lemmas, and use them consistently across the synonym API.
**Do:** Prefer a one-field `structure` when that gives clearer ownership and easier instance handling.
**Don't:** Add a bare synonym without the surrounding API surface.

**Rationale:** Without constructor/projection support, synonym APIs become awkward and poorly typed in downstream lemmas.

**Reference (PR 9023, eric-wieser):**
> "When you introduce a type synonym, you're also responsible for introducing a constructor and projection function..."

## Avoid Bridge Definitions with No Independent API

Do not introduce a named intermediate notion if it is only used once to restate an equivalence theorem.

**Do:** State the equivalence theorem directly unless the intermediate notion will carry its own downstream API.
**Don't:** Add extra definitional layers that are immediately eliminated and never reused.

**Rationale:** No-API bridge definitions add abstraction cost without user benefit.

**Reference (PR 9120, riccardobrasca):**
> "Maybe you can show that `Flat` iff ... without giving a name to this notion."

## Stage Long Bundled Definitions via Helper Lemmas

For large constructions, define the core map first, prove properties separately, and package at the end.

**Do:** Keep helper lemmas (`private` if appropriate) and finish with a compact term-mode bundling definition.
**Don't:** Put all construction details and proofs inside one long bundled definition block.

**Rationale:** Staging improves readability, reviewability, and reuse of intermediate facts.

**Reference (PR 9113, riccardobrasca):**
> "Split it, defining the function and proving the various properties, and then packaging everything here."

## Audit Broad Instance Additions for Non-Defeq Diamonds

When adding canonical-looking instances to broad families, verify they do not introduce non-definitional diamonds.

**Do:** Check defeq behavior explicitly and adjust the defining equation or placement if needed.
**Don't:** Assume global instances are harmless when equivalent constructions already exist.

**Rationale:** Instance diamonds can break simplification and typeclass inference in subtle ways.

**Reference (PR 9146, eric-wieser):**
> "It's worth checking that no non-defeq diamonds are created here."

## Batch 92 Signals: Constructor Minimality

New constructors should add real API power, not duplicate existing structure fields up to definitional equality.

**Do:** Remove candidate constructors that are defeq-equivalent to existing structure data.
**Don't:** Keep redundant constructors merely for local convenience.

**Reference (PR 9200):** review requested dropping a constructor whose assumptions matched `Filter` fields up to ordering.

## Batch 92 Signals: Rebuild Existing Definitions on Canonical Constructors

When introducing a better constructor, migrate nearby existing definitions to use it.

**Do:** Refactor established defs (for example `cofinite`, `ae`) onto the new canonical constructor where appropriate.
**Don't:** Introduce the constructor without integrating it into adjacent API surfaces.

**Reference (PR 9200):** `Filter.comk` and `Filter.ofCountableUnion` integration into existing filter definitions.

## Batch 92 Signals: `copy` for Defeq-Preserving Refactors

For definition refactors where theorem surface should stay unchanged, `copy` is an accepted pattern.

**Do:** Use `Filter.copy`-style refactors to preserve definitional behavior while cleaning implementation.
**Don't:** Rewrite core defs in ways that perturb definitional equalities without need.

**Reference (PR 9217):** `map₂` redefined via `Filter.copy`.

## Batch 92 Signals: Keep Practical and Conceptual Statement Variants When Both Are Useful

When reviewers surface two mathematically valid theorem shapes with different ergonomics, keep the practically reusable statement and add the conceptual variant as a companion lemma.

**Do:** Provide paired statements with a short note about when each form is easier to use.
**Don't:** Force a single statement form when one is cleaner conceptually but significantly harder for downstream rewriting.

**Reference (PR 9203):** discussion around `AffineIndependent.convexHull_inter` versus alternative formulations and downstream usability.
