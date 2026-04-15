# Class Style vs Explicit Style

## Current Standard: Class Style

Class style (`MonoidHomClass`) is the current default. Reviewers will not ask you to change from class style to explicit style in an existing PR without formal adoption of a change.

## Keep Long Instance Names Aligned with Assumption Wording

For generated long names, reviewers expect assumption tokens to match binder wording exactly.

**Do:** keep names like `...ofPseudoMetrizableSpaceLindelofSpace` when assumptions are `[PseudoMetrizableSpace X] [LindelofSpace X]`.
**Don't:** approximate assumptions in names with near-synonyms that reduce search predictability.

## Tradeoffs

| Class Style | Explicit Style |
|-------------|----------------|
| Less verbose | More transparent |
| Harder error messages | Easier error messages |
| Type class inference | Explicit type annotations |

## When Explicit Style Is Acceptable

Explicit style can be proposed when it significantly improves readability or error message clarity for a specific case — but requires justification.

## When to Change Style

A style change requires formal adoption, not just a reviewer's preference. Do not introduce style changes in non-design PRs.

## Leave Instances Unnamed Unless Name Lookup Requires It

Unnamed instances are the default style.

**Do:** Keep instances anonymous unless another declaration must reference the instance by name.
**Don't:** Introduce custom instance names without a concrete downstream name-lookup need.

## Avoid Ad Hoc Instance Priority Tweaks

Instance priorities must be justified by reproducible resolution behavior.

**Do:** Remove temporary priority overrides once the resolution issue is fixed.
**Don't:** Keep unexplained priority numbers in merged code.

## Explicit Instance Construction with `by infer_instance`

When constructing an instance that follows from other instances, prefer the explicit `by infer_instance` form rather than relying on instance priority chains.

**Do:** `⟨μ.toMeasure.prod ν.toMeasure, by infer_instance⟩` — makes the instance synthesis explicit
**Don't:** Leaving the instance implicit and relying on priority to resolve correctly

**Why:** Explicit `by infer_instance` makes the dependency clear and avoids subtle priority interactions.

**Reference (PR 8721, sgouezel):**
> "```suggestion
  ⟨μ.toMeasure.prod ν.toMeasure, by infer_instance⟩
```

## Tune Priority at the Owning Instance Site

When priority changes are required, make them where the canonical instance is declared.

**Do:** Adjust priority in the owning base file and add a nearby `Porting note:` describing the timeout or search issue.
**Don't:** Scatter local priority overrides across downstream files to mask one shared inference bottleneck.

## Use Scoped Instances for Optional Algebraic Interfaces

Optional algebraic structures should be opt-in.

**Do:** Register pointwise or feature-specific instances in a dedicated scope and activate them with scoped instance attributes.
**Don't:** Expose optional algebraic instances globally by default.

## Propagate Default-Instance Attributes Through `to_additive`

When multiplicative and additive defaults must stay aligned, forward attributes explicitly.

**Do:** Use `@[to_additive (attr := default_instance)]` when default-instance behavior must transfer.
**Don't:** Assume default-instance attributes always transfer automatically.

## `abbrev` vs `def`: Use Case Guide

The choice between `abbrev` and `def` affects elaboration, typeclass inference, and API discoverability.

**Use `abbrev`** when:
- The definition is thin and should reduce definitionally (e.g., type aliases)
- It may be used to construct instances (typeclass inference needs unfolding)
- The definition should be transparent to the elaborator

**Use `def`** when:
- The definition is non-trivial and should NOT reduce definitionally
- It is more convenient than an `Equiv` version for downstream use
- You want to prevent accidentalTC inference through it

**Example (PR 8634, alreadydone):**
> "I used `abbrev` because it may be used to construct instances."

**Counter-example (PR 8634, urkud):**
> "IMHO, this should be a `def`: it's more convenient than the `Equiv` version below."

**Rule:** Prefer `def` over `Equiv`-wrapped forms when the `def` is simpler and more convenient for callers. Use `abbrev` only whenTC inference genuinely needs the definitional reduction.

## `private` Can Suppress Doc Requirement

When an internal helper definition does not need documentation, `private` is acceptable to avoid adding docstrings.

**Do:** `private abbrev myHelper ...` — for internal helpers that are never looked up
**Don't:** Add a docstring to a private helper that is only used locally

**Rationale:** `private` declarations are internal implementation details. The docBlame linter does not require docstrings on `private` declarations.

**Reference (PR 8634, alreadydone):**
> "I used `private` partly to avoid adding docstrings."

## `abbrev` over `def` for Thin Type Aliases

When a type is a simple renaming/abbreviation of another type (especially for naming clarity), use `abbrev` rather than `def`. This makes the type definitionally transparent to the elaborator and helps typeclass search.

**Do:** `abbrev Dual := E →L[𝕜] 𝕜`
**Don't:** `def Dual := E →L[𝕜] 𝕜`

The `abbrev` form is preferred for thin wrappers that should reduce definitionally. This aids typeclass search when the wrapper is in a TC search path (e.g., `Dual 𝕜 E` needing `NormedSpace 𝕜 (Dual 𝕜 E)` instance).

(PR 6998, eric-wieser on `NormedSpace.Dual`)

## Prefer `FunLike` and `EquivLike` for Morphism Coercions

For morphism-like structures, use the standard typeclass coercion stack.

**Do:** Provide `FunLike` or `EquivLike` instances and let coercions flow through those instances.
**Don't:** Build new APIs around direct `CoeFun` usage when `FunLike` or `EquivLike` is the intended abstraction.

## Prefix Required Named Instances with `inst`

**Do:** Use an `inst` prefix for manually named instances when a stable name is required.
**Don't:** Introduce manually named instances with non-`inst` prefixes.

## Comment Auto-Found Instances with PR Numbers

When an instance was found automatically before a refactor but now requires explicit declaration, add a comment with the PR number.

**Do:** `-- TODO: this instance was found automatically before #6045`
**Don't:** Add instances without explanation of why they are needed when typeclass search used to find them

**Reason:** This documents the change for future readers and reviewers. PR 6045.

## Add Elementwise `Prod.Z` and `Pi.Z` Instances for New Typeclasses

When adding a new typeclass `Z` to the algebraic hierarchy, add elementwise transfer instances to `Prod` and `Pi` types alongside the main definition.

**Pattern:**
```lean
instance Prod.Z [Z M] [Z N] : Z (M × N) := ...
instance Pi.z [∀ i, Z (f i)] : Z (Π i, f i) := ...
```

**Do:** Follow the pattern of existing `Prod.Monoid`, `Pi.Monoid` when adding new typeclass `Z`.
**Don't:** Add only the base instance without elementwise transfers.

**Rationale:** This allows typeclass inference to propagate `Z` through product and pi types automatically, matching the expected mathematical behavior.

**Reference (PR 8201, eric-wieser):**
> "When adding a new typeclass `Z` to the algebraic hierarchy one should attempt to add: Instances transferred elementwise to products, like `Prod.Monoid`. Instances transferred elementwise to pi types, like `Pi.Monoid`."

## Lower Cancel-Instance Priority to 75 (Not 100)

When lowering instance priority for cancel monoid → semigroup inheritance to avoid expensive `IsDomain` checks, use priority **75** (not 100). Priority 75 is already used for `SetLike`'s hierarchy.

**Do:**
```lean
-- See note [lower cancel priority]
attribute [instance 75] LeftCancelSemigroup.toSemigroup
attribute [instance 75] AddLeftCancelSemigroup.toAddSemigroup
attribute [instance 75] RightCancelSemigroup.toSemigroup
attribute [instance 75] AddRightCancelSemigroup.toAddSemigroup
-- ... similar for cancel monoids
```

**Rationale:** The lower priority avoids expensive checks involving bundling and unbundling with the `IsDomain` class, which already depends on `Semiring`. Priority 75 is consistent with `SetLike` hierarchy and leaves room at 100 for canonical instances.

**Reference (PR 6145):**
> "I chose 75 because that is also used in `SetLike`'s hierarchy."

## Document Instance Priority Changes with `library_note`

When adding or changing instance priorities, include a `library_note` comment explaining the reason for the priority level.

**Do:**
```lean
library_note "lower cancel priority" /--
We lower the priority of inheriting from cancellative structures.
This attempts to avoid expensive checks involving bundling and unbundling with the `IsDomain` class.
...
-/
attribute [instance 75] LeftCancelSemigroup.toSemigroup
```

**Don't:** Change instance priorities without a comment explaining why.

## `extends`-Generated Instances Default to Priority 1000

Instances generated by `extends` in structure definitions receive priority 1000 by default, not 100. Inheritance instances that should be lower-priority must be explicitly assigned.

**Do:** When using `extends` and wanting a lower priority than 1000, add explicit `attribute [instance 75]` after the `extends` clause.

**Reference (PR 6145):**
> "All instances, also the 'inheritance' ones generated by `extends`, by default get a priority of 1000."

## Use `example` Declarations to Verify No Diamonds in Structure Instances

When refactoring structure instances, add an `example` checking that no diamond is formed between two instances that should be definitionally equal.

**Do:**
```lean
example : (algebraNat : Algebra ℕ (ℕ ⊗[ℕ] ℕ)) = leftAlgebra := rfl -- fails if diamond exists
```

**Don't:** Assume no diamond exists without a compile-time check.

**Rationale:** Diamond problems in structure inheritance can cause subtle elaboration failures. An `example` with `rfl` that fails signals a diamond before it causes downstream timeouts. PR 6134.

## Tune Instance Priority at the Owning Base Site

When instance resolution needs priority adjustment, apply it at the canonical declaration site rather than in downstream files.

**Do:** Add `attribute [instance 75]` next to the structure definition that generates the instance.
**Don't:** Add local priority overrides scattered across many downstream files.

## Base-Class Instances Use `to*` Naming, Not `inst*` Prefix

For typeclass instances that are part of a base-class hierarchy of a bundled type, prefer `to*` naming (which is the Lean 4 auto-generated style) over `inst*` prefix.

**Do:** `instance IsROrC.toStarOrderedRing : StarOrderedRing K`
**Don't:** `instance IsROrC.instStarOrderedRing : StarOrderedRing K` — the `inst` prefix conflicts with auto-generated convention for base-class instances

**Reference (PR 6210, eric-wieser):**
> "`instance IsROrC.toStarOrderedRing : StarOrderedRing K` would be better I think; the `inst` naming convention doesn't apply for base-class instances (as those are usually auto-generated to start with `to`)."

## Verify New Instance Does Not Create Diamonds with `example`

When adding a structure instance (especially algebra instances), add a local `example` that tests whether the instance creates a diamond with existing instances.

**Do:**
```lean
example : (algebraNat : Algebra ℕ (𝓞 (𝓞 K))) = algebraNorm := rfl
```

**Don't:** Add algebra instances without verifying they don't create diamonds for `𝓞 (𝓞 K)` or similar nested constructions.

**Reference (PR 6244, eric-wieser):**
> "I think this instance is still bad because it creates a diamond for `𝓞 (𝓞 K)`, assuming that's legal... Please add an `example` that tests this is fixed."

## Before Making a Structure a Class, Verify Lean Can Actually Synthesize It

The class mechanism in Lean is only appropriate when typeclass inference can plausibly find instances in practice. A useful structure that cannot be inferred is still a structure, not a class.

**Do:** Ask "Can `infer_instance` find this in concrete use cases?" before adding `@[class]`. Check with a test.
**Don't:** Mark every mathematically-motivated structure `@[class]` "in principle" when no inference path exists.

**Reference (PR 6449, ADedecker + kkytola):**
> "Regarding making it a class, my question is more 'are there any cases where the typeclass system would actually have enough information to infer `HasFiniteFibersOn`?'"

## Justify `Type`-to-`Sort` Class Shifts in Writing

Universe-surface changes in foundational classes need explicit motivation for maintainability.

**Do:** record a short rationale (preferably a `library_note` or PR summary) describing why a `Type`→`Sort` change is needed and what priority/unification issue it fixes.
**Don't:** merge foundational class-universe changes without written justification of Prop-level use cases and instance-search impact.

## Use `open scoped` for Opening Existing Scoped Notation

When using an existing scoped notation (from `Std` or another module) in a file, use `open scoped` rather than wrapping code in a `namespace ... end` block.

**Do:** `open scoped Nonneg` — opens the notation without creating a new namespace
**Don't:** `namespace Nonneg ... end Nonneg` — creates namespace pollution when you only need the notation

**Reference (PR 6437, YaelDillies):**
> "Why not just `open scoped Nonneg`?"

## Use `CanLift` for Structured Bundled-from-Unbundled Lifting

When providing a path from an unbundled predicate to a bundled structure, prefer a `CanLift` instance with explicit `coe` and `cond` fields over a bare coercion.

**Do:**
```lean
instance canLift : CanLift (ConvexCone 𝕜 E) (PointedCone 𝕜 E) (↑) ConvexCone.Pointed where
  coe := toPointedCone
  cond _ := trivial
```
**Don't:** Only provide a bare `Coe` instance without the `CanLift` interface

**Reference (PR 6437, eric-wieser):**
> "It would be nice to have a `CanLift` instance in terms of this definition."

## `HSMul` Is Prone to Diamond Issues; Design Carefully

When introducing a new graded heterogeneous multiplication (`HSMul`) structure, be aware that `HSMul` can create diamond issues with typeclass resolution. Consider the design carefully before introducing new `HSMul` instances.

**Do:** Consider whether `HSMul` instances will create diamonds before adding them
**Don't:** Add `HSMul` instances blindly when the same effect can be achieved through simpler mechanisms

**Reference (PR 6678, eric-wieser):**
> "I have some concerns about the `HSMul` design."

## `IsProperMap` Is the Correct Mathematical Notion for Properness

When introducing a notion of "proper" map in topology, use `IsProperMap` as the canonical name — not `CocompactSMul` (which conflicts with a Wikipedia concept of "proper action").

**Do:** `IsProperMap` for the map property `(c • ·)` being proper
**Don't:** `CocompactSMul` — that name is ambiguous with the Wikipedia concept of proper group actions

**Reference (PR 6675, ADedecker):**
> "`CocompactSMul` is not the right name — this is `IsProperMap`."

## `@[simp]` on `zeroLocus_bot` / `zeroLocus_top`

For canonical lattice-theoretic lemmas about `zeroLocus` (top/bottom), add `@[simp]` directly on the lemma rather than relying on derived attributes.

**Do:** `@[simp] theorem zeroLocus_bot : zeroLocus (⊥ : Ideal (MvPolynomial σ k)) = ⊤ := ...`
**Don't:** Omit `@[simp]` on canonical `⊥`/`⊤` lemmas when they should participate in simplification

**Reference (PR 6650, eric-wieser):**
> "These should both be `@[simp]`."

## Remove Redundant `inferInstance` Calls After Refactoring

When stronger or more specific instances are added, existing `inferInstance` calls may become redundant and should be removed.

**Do:** After adding stronger instances, search for and remove `inferInstance` calls that are now unnecessary
**Don't:** Keep `inferInstance` calls that are no longer needed just because they were there before

**Reference (PR 6723, eric-wieser):**
> "This `inferInstance` can be removed now."

## Don't Force `B` and `W` into Same Universe; Follow `IsFreeGroup` Pattern

When a structure relates a basis/index type `B` to a group type `W`, don't force them to live in the same universe. Follow the `IsFreeGroup` pattern:

**Do:**
```lean
-- Definition requires B : Type u
class IsCoxeterGroup (W : Type v) (B : Type u) (M : Matrix B B ℕ) where
  IsCoxeter M
  Nonempty (CoxeterSystem M W)
-- Separate lemma shows W satisfies IsCoxeterGroup regardless of universe relationship
```

**Don't:** Require `B` and `W` in same universe `Type u` when defining the class.

**Rationale:** Universe level constraints can make the structure unusable when the basis is in a higher universe than the group. The `IsFreeGroup` pattern separates the definition (requiring matching universes) from the lemma (showing the group satisfies the property even across universes).

**Reference (PR 8223, sgouezel):**
> "There is just something fishy with universes — there is no reason why `B` and `W` should be in the same universe. In the definition of `IsCoxeterGroup`, I would require `B` to be in `Type u`, as you do, but then I would prove a lemma saying that if you have a Coxeter system in `Type v`, then you can also build one in `Type u`, so that your group indeed satisfies `IsCoxeterGroup`."

## Use `@` Explicitly When `to_additive` Fails to Infer Universe Levels

When `to_additive` doesn't correctly infer universe levels for a declaration, use explicit `@` annotations on the source declaration before applying `to_additive`.

**Do:** Add explicit `@` on function arguments or universe level annotations when `to_additive` produces wrong universe levels
**Don't:** Assume `to_additive` will always infer universe levels correctly for all polymorphic declarations

**Reference (PR 6755, eric-wieser):**
> "Sometimes `@` on the argument is needed for `to_additive` to work correctly."

## `{ Structure _ with }` Does Not Preserve Existing Instance Fields to Fill New Structure Fields

When using `{ ParentStructure _ with field1 := ..., field2 := ... }` syntax, the existing instance's fields are NOT automatically reused to fill the new structure's fields. The `with` syntax only fills explicitly named fields.

**Do:** When the `extends` approach doesn't work and explicit field-filling is needed, write out the fields explicitly rather than relying on `{ ... with }` to propagate existing instances:
```lean
instance : Monoid (M ∗ N) :=
  { mul_assoc := (Con.monoid _).mul_assoc
    one_mul := (Con.monoid _).one_mul
    mul_one := (Con.monoid _).mul_one }
```
**Don't:** Rely on `{ Con.monoid _ with }` to fill `MulOneClass` fields from the parent instance — it won't, and `simp` will still need to unfold

**Why:** `{ Con.monoid _ with }` only fills fields named after the `with` clause. Fields not explicitly named (like the inherited `MulOneClass` fields) are re-derived from the existing `Monoid (M ∗ N)` instance, not from `Con.monoid _`. This means `simp` still needs to unfold, making the `reducible` instance approach (which allows direct field reuse) preferable in some cases.

**Reference (PR 7292, ChrisHughes24):**
> "`{ Con.monoid _ with }` doesn't fill in the `MulOneClass` structure fields, since `Con.monoid` doesn't have those fields... You'd need `reducible` to make that work."

## Name Structurally Important Instances Explicitly

When an instance is used by `to_additive`, `coe`, or other typeclass-driven translations, give it an explicit name.

**Do:** `instance instCoeSortTopCatType : CoeSort TopCat (Type*) := ...`
**Don't:** Anonymous `instance : CoeSort TopCat (Type*) := ...` when downstream code or `to_additive` references it

**Rationale:** Anonymous instances can't be referenced by name. When `to_additive` generates a corresponding additive instance, it needs a name to reference.

**Reference (PR 7332, ocfnash):**
> "Given that the name is used explicitly in `to_additive` I think it's worth naming this: `instance instCoeSortTopCatType : CoeSort TopCat (Type*) :=` (and anyway, instance naming is a Good Thing, especially in Lean 4)."

## Build the Full Intermediate Instance Hierarchy for Performance

When adding a typeclass instance that sits in a hierarchy, explicitly constructing all intermediate instances (not just the target one) can be faster than relying on Lean's instance synthesis to chain through the hierarchy.

**Do:** Explicitly declare all intermediate instances in a hierarchy so the TC solver doesn't have to traverse multiple inheritance levels
**Don't:** Only declare the top-level instance and rely on TC search to find intermediate paths (can cause timeouts)

**Rationale:** Explicit intermediate instances reduce the search space for TC synthesis, which can be significantly faster especially in nested algebraic hierarchies.

**Reference (PR 7436, mattrobball):**
> "Is there no `Ring` instance? This seems problematic to unify... The right thing is to explicitly construct all the intermediate instances:"

## Verify No Diamonds Are Created When Adding New Structure Instances

When adding a structure instance (especially one that could overlap with existing instances), verify with an `example` that no diamond is formed.

**Do:**
```lean
example : (algebraNorm : Algebra ℝ (𝓞 K)) = toNormedAlgebra := rfl -- fails if diamond exists
```
**Don't:** Assume no diamond exists without a compile-time check

**Reference (PR 7464, Eric Wieser):**
> "You should check for diamond issues... an `example` that would fail if there were a diamond."

## `haveI` vs `letI` in Instance Declarations: Use `letI` for Short-Cut Prop Instances

When a prop instance is needed as a short-cut inside an instance declaration (to avoid TC timeout), `letI` is preferred over `haveI`.

**Do:** `letI : FiniteDimensional K V := inferInstance` — short-cut prop instance at declaration level
**Don't:** `haveI : FiniteDimensional K V := inferInstance` — `haveI` is for proof bodies, not instance declarations

**Reference (PR 7436, Eric Wieser):**
> "Use `letI` not `haveI` for these prop instances."

When a definition inside a namespace coincides with or could shadow a standard projection name, mark it `protected` to prevent it from being found in dot-notation lookups.

**Do:** `protected def LipschitzWith.locally` when adding dot-notation-enabled helper lemmas
**Don't:** Plain `def` when the name risks shadowing important projection names

**Reference (PR 7314, eric-wieser):**
> "perhaps `protected lemma _root_.LipschitzWith.locally` to enable dot notation as `LipschitzWith.id.locally` below."


## Prefer `IsUnit` Over `Invertible` When Only Invertibility Matters

When a result only depends on invertibility (not on the specific invertible element's value), prefer `IsUnit` over `Invertible`. `Invertible` requires a witness; `IsUnit` only requires that a multiplicative inverse exists.

**Do:** `IsUnit c` — sufficient when only the existence of an inverse matters
**Don't:** `Invertible c` — stronger requirement when the specific inverse value is unused

**Rationale:** `IsUnit` is the minimal hypothesis when only invertibility is needed. Requiring `Invertible` when the inverse value is unused adds unnecessary proof burden.

**Reference (PR 7569, eric-wieser):**
> "Can we avoid requiring `Invertible`? It seems like `IsUnit` is enough."

## `export` Over `alias` When Extending Lemma Names

When creating aliases for lemma names, prefer `export` over `alias` unless the alias needs to be a directional rewrite rule.

**Do:** `export Foo.barr` to extend `Foo.barr` to additional names
**Avoid:** `alias Foo.barr ↔ bar_baz` when `export` suffices — `export` is more idiomatic in Lean 4

**Reference (PR 7850, eric-wieser):** "Consider whether `export` is more appropriate than `alias`"

## Prune `variable` Blocks: Keep Only Necessary Variables

When a `variable` block contains many variables, keep only those used across multiple declarations. Variables used in only one or two places should be declared inline.

**Do:** Keep `variable` blocks minimal — only declare variables used across several theorems
**Avoid:** Declaring many variables that are only needed for one theorem

**Reference (PR 7801, Vierkantor):** "We don't need all these variables, right, so could you only keep the necessary ones?"

## Instance Names: `<Type>.inst<InstanceType>` Convention

Instance names should follow the `<Type>.inst<InstanceType>` pattern for consistency and discoverability.

**Do:** `Sym2.instFintype [Fintype α] : Fintype (Sym2 α) where`, `Prod.instInhabited`
**Avoid:** `Sym2.fintypeInstance` or `inhabited_Sym2` — inconsistent with established convention

**Rationale:** The `inst<InstanceType>` suffix is the established mathlib convention for instances. The type itself is the namespace, so `Sym2.instFintype` reads as "the Fintype instance for Sym2".

**Reference (PR 8211, YaelDillies):** "`instance Sym2.instFintype [Fintype α] : Fintype (Sym2 α) where` is the convention as I've understood it."

## Use Minimal Instance Hypotheses

When a lemma needs algebraic structure, use the minimal sufficient typeclass hypothesis rather than adding unnecessary structure.

**Do:** `[Mul α] [Add α] [LeftDistribClass α]` — the minimal sufficient set
**Avoid:** `[AddZeroClass α] [MulZeroClass α]` when `[Mul α] [Add α]` suffices

**Why:** Using `[AddZeroClass α] [MulZeroClass α]` can inadvertently trigger `WithZero` wrapping and cause typeclass instance mismatches. The simpler `[Mul α] [Add α]` is more direct and predictable.

**Reference (PR 8108, BoltonBailey + eric-wieser):**
> "I got confused between the zero being added by `WithZero` and the potentially nonexistent zero of the underlying alpha structure."
> "I think I got confused between the zero being added by `WithZero` and the potentially nonexistent zero of the underlying alpha structure."

## Name Typeclass Instances for Named Argument Call Syntax

Name typeclass instances explicitly (`[CS : ChartedSpace H M]`) so callers can use named argument syntax `(CS := ...)` instead of positional underscores.

**Use:**
```lean
-- Declaration
lemma someLemma {M : Type*} [CS : ChartedSpace H M] (h : ...) : ...

-- Call site
someLemma (CS := myCS) h
```
**Avoid:** `[ChartedSpace H M]` without a name, then many positional `_` at call sites — hard to read and maintain

**Why:** Named typeclass arguments make call sites self-documenting and avoid the `_ _ _ _` anti-pattern. This is especially important in complex manifold and category theory code.

**Reference (PR 8397, winstonyin):**
> "I did some testing. Seems like the `_ _ _ _` can be avoided simply by naming the type class arguments `[CS : ChartedSpace H M]` and then doing `(CS := …)` when calling the theorems."

## `outParam` in Class Design: Keep for Unification Flexibility

Consider keeping `outParam` in class declarations even when it seems unnecessary, as it helps with unification and prevents category theory library timeouts.

**Use:** Keep `{_ : outParam <| ...}` in class parameters when the class participates in complex unification scenarios
**Avoid:** Removing `outParam` without benchmarking — it can cause elaboration timeouts in category theory code

**Reference (PR 8386, mattrobball + collares):**
> Testing the removal of `{_ : outParam <| ...}` caused benchmark failures and timeouts in category theory code.

## `Finite` → `Fintype`: Catch Regressions During Refactoring

When refactoring lemmas (e.g., removing a field argument), `Finite` may incorrectly appear instead of `Fintype`. Lean 3 used `Finite`; Lean 4 uses `Fintype`.

**Use:** `Fintype` for finite typeclass instances in Lean 4 code
**Avoid:** `Finite` in new Lean 4 code — it is a Lean 3 remnant that can cause universe issues

**Reference (PR 8370, j-loreaux):**
> "Here and above, I think there are a lot of `Finite` → `Fintype` regressions compared to master."

## `StrictOrderedCommMonoid` for Strict Ordering with Multiplication

When a lemma needs both `OrderedCommMonoid` and strict monotonicity of multiplication (`CovariantClass α α (· * ·) (· < ·)`), use the `StrictOrderedCommMonoid` typeclass (if it exists) rather than adding the `CovariantClass` hypothesis directly.

**Do:** Define `StrictOrderedCommMonoid` = `OrderedCommMonoid` + `CovariantClass α α (· * ·) (· < ·)`
**Avoid:** Scattering `[CovariantClass α α (· * ·) (· < ·)]` directly across many lemmas

**Note:** If `StrictOrderedCommMonoid` doesn't yet exist, propose it as a new typeclass. Use `OrderedCancelCommMonoid` as a fallback when linearity is not needed.

**Reference (PR 8127, YaelDillies, madvorak):**
> "Then probably we should define `StrictOrderedCommMonoid` to mean `OrderedCommMonoid` + `CovariantClass α α (· * ·) (· < ·)`."
> "Agreed. I think you should just use `OrderedCancelCommMonoid`."

## Do Not Name Typeclass Binders Solely to Pass Them Externally

Naming a typeclass binder only to reference that name at call sites is brittle and usually non-idiomatic.

**Do:** Keep instance binders anonymous unless the name is needed inside the declaration body.
**Do:** Use `letI` / `haveI` at call sites when you need to provide an instance explicitly.
**Do:** In rare conflicting-instance scenarios, use scoped instance disabling (`attribute [-instance] ... in`).
**Don't:** Name typeclass binders just to pass them back in later as named arguments.

**Rationale:** Reviewer consensus in PR 8702 was that external named passing of typeclass binders is harder to maintain than local instance setup.

## Priority Notes Must Match Actual Instance Attributes

When code references a priority note (for example `Note [lower instance priority]`), the corresponding instance should carry an explicit priority annotation.

**Do:** keep note/comment text and concrete `@[instance ...]` attributes synchronized.
**Don't:** leave priority-note comments without the matching priority setting on the instance.

**Rationale:** stale priority notes create false confidence and make typeclass-search debugging harder.

**Reference (PR 9746, RemyDegenne):**
> "There is `-- see Note [lower instance priority]` here, but no priority is set for the instance?"

## Keep Broad-Head Instances Lower Than Concrete Ones

Instances whose heads are highly generic (`IsROrC k`, product heads, function heads) should not outrank concrete-type instances.

**Do:** give broad-head fallback instances lower priority so concrete-type instances fire first.
**Don't:** let broad-head instances compete at the same priority as `Real`, `Complex`, or other concrete canonical instances.

**Reference (PR 9788, urkud):**
> "instances that don't have fixed head symbol ... should have low priority so that Lean apply type-specific instances first."

## Benchmark and Diagnose Instance-Priority Refactors Before Merge

Priority-only tweaks are not enough for complex inference slowdowns unless reviewers can see both timing data and why search still traverses expensive paths.

**Do:** run `!bench` (or equivalent) before and after each priority/instance change and include links in the PR discussion.
**Do:** add concrete diagnostics for why a generic instance is still explored (for example, search-path explanations or targeted test snippets).
**Don't:** merge priority changes that rely on guessed numbers without reproducible evidence.

**Reference (PR 9936, sgouezel/Vierkantor):**
> "How low is the priority `low`?"
> "In the example on Zulip ... the `Algebra E E` instance now takes 71 seconds ... instead of 43 before this change or 0.5 after."

## Weak Bench Wins Need Targeted Witness Tests

If global benchmark deltas are inconclusive, reviewers expect a committed local witness of the claimed improvement.

**Do:** add a focused `test/` case when claiming an instance refactor fixes a concrete slowdown.
**Don't:** rely only on noisy aggregate benchmark movement when reviewers ask for a specific reproducer.

**Reference (PR 9949, eric-wieser):**
> "The benchmark doesn't look particularly convincing ... can you add it to the `tests` directory?"

## Split Global Coercion-Head Migrations from Local Refactors

Local coercion refactors often expose wider `CoeTC`/`CoeHead` policy questions; reviewers prefer isolating the global migration.

**Do:** land immediate local fixes (for example explicit instance names) and schedule whole-mathlib coercion-head rewrites in a dedicated follow-up PR.
**Do:** preserve and cite prior rationale when existing coercion choices were introduced deliberately.
**Don't:** piggyback broad coercion-head rewrites onto an unrelated local refactor.

**Reference (PR 10758, Vierkantor + dupuisf):**
> "I think we should leave the `CoeHead` changes to another PR where we do this more systematically for the whole of mathlib."

## Prefer Explicit Hypothesis over `Fact` Instance

For proof-relevant conditions like `0 < r`, prefer explicit `{r : ℝ} (hr : 0 < r)` over `[Fact (0 < r)]`.

**Do:** `exponentialCdfReal_eq_integral {r : ℝ} (hr : 0 < r) (x : ℝ)`
**Don't:** `exponentialCdfReal_eq_integral {r : ℝ} [Fact (0 < r)] (x : ℝ)`

**Rationale:** Explicit hypotheses are more flexible and don't require importing `Fact`.

**Reference (PR 9462, RemyDegenne):**

## Prefer `iff` over `eq` for Lemmas About Equivalence of Conditions

When stating lemmas about equivalent conditions, use `iff` not `eq`.

**Do:** `ConditionA x ↔ ConditionB x`
**Don't:** `ConditionA x = ConditionB x` when the two are propositionally equivalent

**Reference (PR 9432, alreadydone):**
> "This should be iff rather than eq."

## `IsUnit u` vs `u ≠ 0` Convention for Field Contexts

In field contexts, `IsUnit u` is more conventional than `u ≠ 0`.

**Do:** `{u : F} (hu : IsUnit u)` or `{u : F} (hu : u ≠ 0)` consistently
**Don't:** Mix `IsUnit` and `≠ 0` conventions without reason

**Reference (PR 9436, alreadydone):**
> "Since `F` is a field, isn't it more conventional to assume `u ≠ 0`?"

## Def/Type Synonym over Non-DefEq Instances

When instances are not definitionally equal (or even propositionally equal) to existing instances, consider defs or type synonyms.

**Do:** `def MyType := ExistingType` with explicit `MulAction` instance
**Don't:** Non-defeq instances that create confusion

**Reference (PR 9432, alreadydone):**
> "We should consider either make them defs (and explicitly invoke the MulAction instance), or create a type synonym."

## `(priority := low)` on Conflicting Instances

When adding instances that may conflict with existing ones, use explicit `(priority := low)` to prevent priority-based resolution issues.

**Reference (PR 9655):**
> Added `(priority := low)` to avoid conflict with higher-priority instance

## Explicit Priority Number over Symbolic Name

Prefer explicit priority number (e.g., `priority := 300`) over symbolic name (`priority := low`) — easier to reason about ordering.

**Reference (PR 9920, sgouezel):**
> "I'd prefer an explicit number for the priority, because then it's easier to see if you're above or below"

## Remove Useless Instances

Don't keep instances around that serve no purpose.

**Reference (PR 9920, mattrobball):**
> "I don't like having instances laying around that serve no purpose"

## Slow-Failing Instances Need Docstring

When an instance is slow to fail, add a docstring explaining the reason.

**Reference (PR 9920, kbuzzard):**
> "One of the docstrings should be talking about `SMul R' R`"

## `[instance 500]` Standalone Attribute Pattern

Standalone `[instance 500]` attribute (outside the instance definition) is the idiomatic way to set explicit priority.

**Reference (PR 9961):**

## `assert_not_exists` to Prevent Unintended Imports

Use `assert_not_exists` to prevent unintended imports of a declaration.

**Reference (PR 9933):**

## `@[simp]` on Instance Can Be Dangerous

Adding `@[simp]` on instance definitions can cause unexpected simp behavior — reviewer explicitly warns against it.

**Reference (PR 10009):**
> Reviewer warning: `@[simp]` on instance is dangerous

## `MeasurableSet` over `nullMeasurableSet` Wrapper

Prefer `MeasurableSet` over `nullMeasurableSet` wrapper — the latter is measure-specific.

**Reference (PR 10074, urkud):**
> "`nullMeasurableSet` is a measure-specific wrapper around `MeasurableSet`"

## `extends` Syntax in Typeclass Definitions

When a class extends another class plus a Prop, prefer `extends ClassName X : Prop where` over explicit `where` blocks.

**Reference (PR 10215, joelriou):**

## Explicit Instance Fields over `have...with` Inheritance

Prefer explicit structure field declarations over `have...with` chaining in `AddMonoid` instances.

**Reference (PR 10225):**

## Linter-Found Generalizations Are PR-Author-Initiated

New linters are run by PR authors pre-review, not enabled globally in CI.

**Reference (PR 10235, urkud):**
> "The main use case is PR authors running the linter on their PRs before requesting review"

## Priority Adjustment in Init/ Files

Priority adjustments on `Trans`/`Decidable` in Init/ files prevent inappropriate firing in calc blocks.

**Reference (PR 10342, adomani):**
> `instance (priority := 900)` on `Trans`/`Decidable`

## `CoeHead` vs `CoeTC` for Free Vars in Coercion Chains

Use `CoeHead` when there are free variables in the coercion chain; `CoeTC` is wrong in those cases.

**Reference (PR 10365, Vierkantor):**

## `reassoc` Only for Lemmas with Composition on LHS

Lemmas whose LHS is a composition need `@[reassoc]`; other lemmas don't.

**Reference (PR 10421, TwoFX):**

## `@[reassoc, simp]` (Separate) vs `@[reassoc (attr := simp)]` (Combined)

When LHS isn't composition, separate attributes are appropriate.

**Reference (PR 10421, TwoFX):**
