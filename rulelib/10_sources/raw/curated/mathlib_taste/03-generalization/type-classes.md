# Type Class Generalization

## Prefer Type Classes Over Concrete Types

When a lemma about group/ring/monoid homomorphisms can be stated with a type class, generalize to the type class before merging.

**Do:** Generalize `TopologicalGroup.isInducing_if_nhds_one` to `MonoidHomClass`
**Don't:** Keep it at `TopologicalGroup` when `MonoidHomClass` covers the same ground

Generalizing reduces API duplication and widens applicability.

## Class-Based Entry Points over Explicit Comparator Arguments

When both an explicit comparator-argument API and a `[Ord α]` class-based API are possible, prefer the class-based entry point.

**Do:** `[Ord α] : List α → List α → Ordering`
**Don't:** `(comparer : α → α → Ordering) : List α → List α → Ordering`

Users who need explicit behavior can still pass a custom comparator instance.

## Parent `outParam` Already Fixes the Type

When a parent class already determines a parameter through `outParam`, do not repeat that `outParam` in child classes.

**Do:** Let child classes inherit type determination from the parent class and keep child parameters ordinary.
**Don't:** Add duplicate `outParam` markers in subclasses such as `SetLike` descendants.

## Prefer Concrete Subclasses Over Membership-Class Hypotheses

When a theorem can assume a concrete subclass of the ambient structure, prefer that over a weak membership class hypothesis.

**Do:** State subgroup-style structural theorems on subclasses of `Group` or `CommGroup` when that is the actual requirement.
**Don't:** Keep statements on broad `SubgroupClass`-style hypotheses when stronger concrete subclasses are intended.

## `LinearOrderedSemiring` Over Weaker Assumptions When Generalizing

When generalizing a lemma about `ENNReal` or non-negative reals, `LinearOrderedSemiring` may be more general than `LinearOrderedField` or other assumptions — use the weakest sufficient typeclass.

**Do:** Check whether `LinearOrderedSemiring` suffices before assuming stronger structures
**Avoid:** Assuming `LinearOrderedField` when only semiring properties are needed

**Rationale:** The weakest sufficient typeclass maximizes API reuse and reduces unnecessary assumptions.

**Reference (PR 8449, jcommelin):**
> "It looks like `LinearOrderedSemiring` is enough here."

## Add Both `On` and Non-`On` Variants Upfront

When adding a definition or lemma about a property on a set (e.g., `IsLocalDiffeomorph`), add both the plain and `On` variants at the same time. Retrofitting the `On` variant later is painful.

**Do:** Add `IsLocalDiffeomorph` and `IsLocalDiffeomorphOn` together from the start
**Don't:** Add only the non-`On` variant and plan to add the `On` variant later

**Rationale:** When we haven't defined the `On` variant from the start, we've always regretted it later and had to refactor. Adding both upfront avoids this.

**Reference (PR 8736, sgouezel):**
> "In all the examples I can think of, when we didn't define the `On` version to start with, we have regretted it later on and we had to refactor things. So, would you agree to add it from the start?"

## Make Parameters Explicit When Needed for Type Class Resolution

In statements involving typeclass-dependent parameters (especially `n : ℕ` used in Dirichlet character contexts), make those parameters explicit in the theorem statement when they are needed for TC resolution.

**Do:** State `∀ (n : ℕ) (χ : DirichletCharacter R n)` with `n` explicit
**Don't:** Leave `n` implicit when the TC resolution depends on its value

**Rationale:** Typeclass inference for parameterized structures like `DirichletCharacter R n` depends on `n`. Keeping it explicit ensures TC resolution works reliably and makes the statement clearer.

**Reference (PR 8440, jcommelin):**
> "It's a bit annoying to have `(n)` as an implicit argument... since we need it for TC resolution."

## Use `IsLeftCancelMul` Structure + `[Mul]` Over `LeftCancelSemigroup` in Lean 4

When writing Lean 4 instances involving left-cancellative multiplication, prefer the `IsLeftCancelMul` structure with a `[Mul G]` hypothesis over the older `LeftCancelSemigroup` typeclass.

**Do:** `instance [Mul G] [IsLeftCancelMul G] ...`
**Don't:** `instance [LeftCancelSemigroup G] ...`

**Rationale:** `IsLeftCancelMul` is the Lean 4 structure-based way to express left cancellativity, paired with `[Mul G]`. This is preferred over the older `LeftCancelSemigroup` class in new Lean 4 code.

**Reference (PR 8428, jcommelin):**
> "I prefer the `IsLeftCancelMul` formulation."
> "Changed `[LeftCancelSemigroup N]` to `[Mul N] [IsLeftCancelMul N]`."

## Generalize Early When Late Refactors Are Non-Drop-In

If a new API family will need typeclass-backed and wrapper-type-backed variants, do the generalization before downstream files depend on the narrower shape.

**Do:** Introduce the needed typeclass and wrapper type early when the migration is known to be non-drop-in.
**Don't:** Delay structural generalization until after many declarations depend on ad hoc concrete forms.

## Ensure Class Parameters Are Recoverable from the Carrier Type

Hom-class style APIs should let inference recover domain and codomain from the carrier parameter.

**Do:** Design classes so the carrier parameter determines related domain and codomain parameters.
**Don't:** Introduce parameter layouts that force unresolved metavariables for domain and codomain inference.

## TC Search Can Timeout Even When Instances Are Findable

Typeclass search can heartbeat-timeout on instances that "should" be findable. This is a real Lean 4 issue, not a proof bug.

**Do:** Add `letI` short-cut declarations or use explicit `haveI` when TC search times out on findable instances.
**Don't:** Assume a TC timeout means the instance doesn't exist — it may mean TC search took too long.

(PR 3567: TC timeout on `has_one.nonempty` for submonoids)

## `haveI` vs `letI` for Typeclass Injection

`haveI` makes typeclass search immediately use the instance in the current scope. `letI` is a runtime value assignment.

**Do:** Use `haveI` when you want TC search to find the instance immediately.
**Do:** Use `letI` for runtime value assignment.
**Don't:** Use `letI` when the intent is to make a TC instance available to downstream inference.

(PR 3806)

## Add `letI` Short-Cut Instances to Speed Up Instance Synthesis

Adding `letI : SMulCommClass ...` declarations before instance declarations makes TC search nearly instantaneous instead of timing out.

**Do:** Add `letI` short-cut prop instances as local declarations before the instance that needs them.
**Don't:** Use `set_option maxHeartbeats` workarounds when short-cut declarations solve the timeout.

**Also:** Adding `letI` declarations for known structural instances can make new instance compilation instantaneous.

(PR 3806, PR 3737)

## Use Infimum to Reduce Unnecessary Measurability Hypotheses

When a definition requires `m ≤ mΩ` to hold, consider redefining the definition to use `m ⊓ mΩ` instead, eliminating the need for the user to establish `m ≤ mΩ`.

**Do:** Redefine `condexpKernel` to use `m ⊓ mΩ` (infimum of measurability spaces) rather than taking `m ≤ mΩ` as an explicit hypothesis.

**Rationale:** `m ⊓ mΩ` is always ≤ `mΩ` by definition, so the hypothesis becomes unnecessary for the caller.

**Reference (PR 6109):**
> "I changed `condexpKernel` so that it uses `kernel.comap` with `m ⊓ mΩ` instead of adding `m ≤ mΩ` as an hypothesis."

## Generalize Type Class Assumptions When No Counterexample Exists

When a hypothesis is not actually needed for the result, remove it. If you're unsure whether it's truly unused, try generalizing and see if the proof still works.

**Do:** Remove `IsDomain` from `IsIntegrallyClosed` class assumption if the proof doesn't depend on it.
**Don't:** Keep unnecessary hypotheses just because "it's standard to assume."

**Reference (PR 6126):**
> "IsDomain hypothesis removed, as suggested by @eric-wieser — the proof doesn't actually need it."

## Class Assumptions Should Be Minimal

When the same class is used in multiple places with different hypotheses, prefer the minimal version and add stronger hypotheses only where needed.

**Do:** `IsIntegrallyClosed (R : Type*) [CommRing R]` without `IsDomain`
**Don't:** Require `IsDomain R` when the result only needs `CommRing R`

## Instance Generalizations: Use `∀ i, HasProduct (g i)` Over `(Π i, g i)` Form

When adding an instance for iterated products, use the `∀ i, ...` form rather than a bundled `Π` type for the instance head.

**Do:** `instance (f : ι → Type _) (g : (i : ι) → (f i) → C) [∀ i, HasProduct (g i)] [HasProduct fun i => ∏ g i] : HasProduct fun p : Σ i, f i => g p.1 p.2`
**Don't:** Using a bundled `Π`-type form for the instance's `∀ i` condition

**Reference (PR 6255, TwoFX):**
> "I think it makes sense to also provide the instance `[∀ i, HasProduct (g i)] [HasProduct fun i => ∏ g i]` -> `HasProduct fun p : Σ i, f i => g p.1 p.2`"

## Put Related Instances Near Each Other in the Library

When adding a new instance, place it near the most closely related existing instance, not in a random location.

**Do:** Put `Infinite Primes` and `Countable Primes` instances near each other in `Data/Nat/Prime.lean`
**Don't:** Scatter related instances across distant files just to satisfy import ordering

**Reference (PR 6238, ocfnash):**
> "I think it would be better for this instance to be beside the `Infinite Primes` instance."

## Use Explicit `[DecidableEq]` Arguments Rather Than `Classical.decidableEq` Fields

When a definition or theorem needs decidable equality, add explicit `[DecidableEq α]` arguments rather than relying on `Classical.decidableEq` as a field or implicit parameter.

**Do:** `theorem charP_zero_iff_charZero (R : Type*) [AddGroupWithOne R] : CharP R 0 ↔ CharZero R`
**Don't:** `Classical.decidableEq` as a field or implicit that requires `open Classical in` at the statement level

**Reference (PR 6136, PR 6572):**
> "`open Classical in` shouldn't be used for lemmas: ... `[DecidableEq α] [DecidableEq β]` ... the statement doesn't need the `Classical`."

## `attribute [instance]` for Explicit Instance Declarations

When declaring instances, use the explicit `attribute [instance]` annotation rather than relying on implicit inference.

**Do:** `attribute [instance] AB4.preservesFiniteLimits` — immediately after the instance declaration
**Don't:** Declare instances without explicit `attribute [instance]` annotation when the instance should be prominent

**Reference (PR 6504, dagurtomas):**
> "`attribute [instance] AB4.preservesFiniteLimits` similarly for all the instances below."

## Universe Polymorphism: Make Universe Parameters Explicit When Possible

When a theorem or definition can be made universe-polymorphic, do so explicitly rather than leaving universes implicit or using `Type*`.

**Do:** `variable {n : ℕ} [NeZero n] [Fintype (Fin n)]` — explicit universe
**Don't:** Leave universe polymorphism implicit when it can be made explicit without extra work

**Reference (PR 6500, tb65536):**
> "I think you should try to make everything universe polymorphic, if possible."

## Instance Performance: Bench Before Merging New Typeclass Rules

New typeclass instance rules or global `aesop` case rules can affect proof-search performance across unrelated files.

**Do:** Run cross-file benchmarks before merging new global typeclass rules or `aesop` case rules
**Don't:** Merge global instance rules without checking performance impact on existing proofs

**Reference (PR 6500, ericrbg):**
> "I remember these sort of simp lemmas being slow in Lean3 - it may be worth making a note here to make sure that there's no performance drop here."

## `letI` vs `haveI` for Instance Declarations

Use `letI` for short-cut prop instances in instance declarations to avoid heartbeat timeouts. Use `haveI` when the instance is needed as a local hypothesis/proposition. Use `let` for data values.

**Do:**
```lean
letI : SMul (R ⧸ I) (R ⧸ I) := Mul.toSMul _  -- prop instance shortcut before instance declaration
```
**Don't:** Use `haveI` when no typeclass search is needed — `let` is fine for data values

**Exception:** When `haveI` was already in the original code, preserve it rather than changing.

**Reference (PR 6677, adomani):**
> "`haveI` was already there in the original — the pattern `letI` vs `haveI` is for typeclass vs local instance contexts."

## Import DAG: Specialized Files Should Be Leaves

Specialized results should import from generic files, not the reverse. A specialized file (e.g., super factorials) should not import a generic file (e.g., polynomial-specific lemmas) — the import direction should flow from general to specialized.

**Do:** SuperFactorial imports `BigOperators.Intervals` and `Factorial.Basic`
**Don't:** A specialized file importing a more specific file in return

**Reference (PR 6806, jcommelin):**
> "I think the import should rather go the other direction. super factorials are pretty specialized, so they should import this generic file, and not the other way round."

## Remove Redundant TC Fields When Lean Can Infer

When a structure wraps another and exposes fields like `toInv`, `toMonoid` (or similar) solely for TC inference, consider removing them — Lean can synthesize the TC via `inferInstance` during structure construction.

**Do:** Delete `toInv` and `toMonoid` fields and let Lean infer them
**Don't:** Keep redundant TC projection fields when they add no new data

**Note:** Benchmark first. Removing fields can speed up instance synthesis but the impact should be verified.

**Reference (PR 6830, mattrobball):**
> "Why not delete the `toInv` and `toMonoid` fields? Lean will do the `inferInstance` as part of its passes in building the structure instance."

## Use `(i : ...)` Over `∀ i` for Hypotheses

When stating a hypothesis that quantifies over an index, use `(i : ...)` binder syntax rather than `∀ i, ...`.

**Do:** `(i : n)` in theorem statements
**Don't:** `∀ i, ...` when the binder can use the `(i : ...)` form

**Rationale:** The `(i : ...)` form is the mathlib convention — to Lean both produce the same result, but the convention prefers the binder form.

**Reference (PR 7312, riccardobrasca):**
> "It's just the usual convention in mathlib, to Lean the two results are absolutely the same, see [the style guide](https://leanprover-community.github.io/contribute/style.html#hypotheses-left-of-colon)."

## Explicit Instance Names for Key Typeclass Instances

When an instance is structurally important (e.g., a `CoeSort` instance for a canonical type), give it an explicit name like `instCoeSortTopCatType` rather than leaving it anonymous.

**Do:** `instance instCoeSortTopCatType : CoeSort TopCat (Type*) := ...`
**Don't:** Anonymous `instance : CoeSort TopCat (Type*) := ...` for key instances

**Rationale:** Explicit instance names enable downstream code to reference the instance and improve grep-ability. This is especially important for canonical instances used throughout a module.

**Reference (PR 7332, ocfnash):**
> "Given that the name is used explicitly in `to_additive` I think it's worth naming this: `instance instCoeSortTopCatType : CoeSort TopCat (Type*) :=` (and anyway, instance naming is a Good Thing, especially in Lean 4)."

## Named Accessors Over Numeric Projections

When a structure has a field with a meaningful name, use the named accessor (`.field`) in lemma statements and projections rather than numeric projections (`.1`, `.2`).

**Do:** `.dvd` for divisibility, `.1` only when no named accessor exists
**Don't:** `.1` when a named accessor like `.dvd` is available

**Reference (PR 7352, MichaelStollBayreuth):**
> "maybe use `.dvd` in place of `.1` to improve readability."


## `let` vs `letI` When the Type Is Already Determined

When a type is already determined by existing information (not needed for typeclass search), both `let` and `letI` work. Prefer `let` for clarity.

**Do:** Use `let` when the type is already known and no typeclass inference is needed
**Don't:** Force `letI` when the type is already determined and no TC search will use the binding

**Rationale:** `let` is clearer and more direct when the type is already determined and no typeclass search is involved. Both `let` and `letI` work syntactically, but `let` signals intent more precisely.

**Reference (PR 7539, eric-wieser):**
> "I think it's fine to use `let` here."

## TC Loops from `@[instance]`: Use `letI` When Needed

When adding `@[instance]` creates a typeclass resolution loop, it may still be necessary to add the instance explicitly — test whether the loop is actually harmful or resolves correctly.

**Do:** Test whether TC resolution handles the loop correctly; if not, try `letI` or explicit instance annotation instead
**Avoid:** Adding `@[instance]` that creates a loop without checking whether it actually breaks anything

**Reference (PR 7873, mattrobball):** TC loop from `@[instance]` needed careful handling — test before assuming it breaks.

## Generalize Definitions: Push Complexity into Helper Definitions

When a lemma requires complex intermediate constructions (e.g., `piComparison`), generalize the statement by taking auxiliary structures as explicit parameters. Move the complexity into helper definitions.

**Do:** `theorem foo {X : Type*} (c : Cofan X) (hc : IsColimit c) ...` — take `Cofan` as parameter
**Avoid:** Hardcoding intermediate constructions in main theorem statements

**Rationale:** General theorem statements are more reusable. The helper definition encapsulates complexity while the theorem is stated at the right level of abstraction.

**Reference (PR 7804, joelriou):** "Take `piComparison` out of the statement, perhaps by building a helper definition"
**Reference (PR 7822, sgouezel):** "Generalize the statement of the lemma on `g ∘ f` rather than having a separate type"

## Prefer `Small` Constraints over `UnivLE` When Shrinking Types

For "shrink this type and transfer structure" APIs, prefer `Small.{v} α` assumptions when they are sufficient.

**Do:** Use `Small`-based assumptions for shrink-based transfer lemmas and import the light `Logic.Small.Defs` layer when possible.
**Don't:** Add broader `UnivLE` assumptions by default when no cross-universe coercion machinery beyond shrinking is needed.

**Rationale:** `Small` is often enough, keeps statements simpler, and avoids unnecessary universe-class plumbing.

**Reference (PR 8998, alreadydone):**
> "`Small.{v} α` should work ... maybe you only need `Mathlib.Logic.Small.Defs`."

## For Modules over Rings, Default to `AddCommGroup`

When scalar assumptions already include a ring (for example `ZMod n`-modules), theorem surfaces should normally use additive-group assumptions.

**Do:** Use `[AddCommGroup M]` for module statements over ring scalars.
**Don't:** Keep `[AddCommMonoid M]` in ring-module statements unless you are intentionally proving the stronger monoid-generalized result.

**Rationale:** Over a ring, additive inverses are derivable, and the `AddCommGroup` surface matches common mathlib expectations.

**Reference (PR 8965, alreadydone):**
> "In mathlib we almost always write AddCommGroup when it's a module over a Ring."

## New Typeclass Proposals Need Concrete Downstream Payoff

When proposing a new hierarchy node or class, include at least one concrete theorem or API simplification that is blocked without it.

**Do:** link the target downstream generalization and summarize what becomes possible immediately.
**Don't:** ask for a new class based only on abstract desirability with no concrete payoff.

**Reference (PR 9307, j-loreaux):** review requested an explicit mathematical/use-case motivation before further review.

## Generalize Whole Theorem Families to the Weakest Working Assumptions

When reviewers point out weaker assumptions (`CommSemiring`, `IsDomain`, `IsReduced`, etc.), apply that generalization coherently across the family instead of keeping mixed-strength neighboring statements.

**Do:** lift section binders and sibling lemmas together when the same weaker assumptions suffice.
**Don't:** keep nearby lemmas split across stronger/weaker assumptions without a clear technical reason.

**Reference (PR 9697):** review repeatedly pushed polynomial irreducibility lemmas from field/CommRing assumptions toward broader reusable assumptions.

## Model Combinatorial Families as Predicates Before Enumerations

When formalizing a new combinatorial notion, default to a predicate carrier (`Finset α → Prop` or `Set α → Prop`) unless explicit finite enumeration is a core computational requirement.

**Do:** start with predicate-valued family fields and add finite-enumeration wrappers only when computation is an explicit design goal.
**Don't:** default to `Finset (Finset α)` carriers when that bakes in finite enumeration and heavier memory behavior without clear payoff.

**Rationale:** predicate carriers generalize better, align with existing matroid-style APIs, and avoid committing too early to expensive finite-family representations.

**Reference (PR 10186, apnelson1/kim-em discussion):**
> "`feasible : Finset α → Prop` might be a better type for describing a greedoid."

## Generalize Iteration Patterns Before Adding Specialized Variants

When adding a new specialized iteration/chain-step definition, consider whether a general abstraction already exists or should be created first.

**Do:** Consider `Nat.iterateM {m} [Monad m] (f : α → m α) : m α` before TM-specific `step_chain`
**Don't:** Add specialized iteration without exploring whether a general monadic version exists

**Reference (PR 9449, eric-wieser):**
> "they should be defined far more generally elsewhere as mechanisms to iterate a monadic function."

## Use `variable` Scope to Eliminate Redundant Type Variables

When `f` and `g` are already defined on different types via a `variable` line, no need to reintroduce a new type variable.

**Do:** Use existing `variable` scope instead of adding explicit `γ`
**Don't:** Add redundant type variables already bound in scope

**Reference (PR 9425, RemyDegenne):**
> "`f` and `g` are already defined on different types in a `variable` line somewhere, so no need for `γ`."

## Private Instances Can Block External Use

Private instances in theorem type signatures prevent downstream files from using those theorems.

**Do:** Make instances non-private or document the limitation clearly
**Don't:** Make instances private when theorems using them should be externally accessible

**Reference (PR 9480, acmepjz):**
> "Does this private local instance used in the *declarations* of the public theorems in this file? If yes, then these results can't be used by other files due to missing instance."

## Mixed Type Parameters Can Break Universe Polymorphism

When universe parameters are applied to mixed type parameters, polymorphism can break unexpectedly.

**Reference (PR 9474, eric-wieser):**
> "universe polymorphism breakage with mixed type parameters"

## Factor Instance Fields into Standalone Definitions

When a definition in an instance has non-trivial definitional equalities, extract it as a standalone named definition and reference it from the instance field.

**Do:** Create standalone `Int.multichoose` definition, then reference it in the instance field
**Don't:** Inline complex definitions with non-trivial defeq in instance fields

**Reference (PR 9537, jcommelin):**
> "it is better to factor out such definitions-by-cases into standalone functions. They are complicated to work with, when defined as a field of an instance because of their non-trivial definitional equalities."

## Priority 100 for Perfect-Field Instance Cascades

Priority 100 on instances that add `IsAlgClosed`/`IsSepClosure` on top of existing `PerfectField` instances, ensuring the more specific instance wins.

**Reference (PRs 9522, 9524):**

## Same-Universe Primed Lemma Convenience

When generalizing to multiple universes, also provide a primed simpler version for the same-universe case.

**Reference (PR 9674, riccardobrasca):**
> "Can you add a primed simpler version without lift when things are in the same universe?"

## Implementation Note for Deferred Generalization

When generalizing a definition is deferred (e.g., for `MulDistribMulAction` version), add an explicit implementation note.

**Reference (PR 9671, sgouezel):**
> "implementation note: we will add `MulDistribMulAction` versions when someone needs them"

## `tsupport` Generalization Pattern

When a theorem requires behavior at a point, also provide the "obviously zero at this point" case explicitly.

**Reference (PR 9669):**

## General Theorem Before Special Case

When adding specialized lemmas, prove the general result first; specialization is then trivial.

**Reference (PR 9767, ADedecker):**
> "could you prove the general result instead, and then use `iteratedDeriv_eq_iterate`"

## Generalize `IsConstant` Beyond Germ (𝓝 x) to Arbitrary Filter

When a property like `IsConstant` makes sense more generally, generalize to arbitrary filter even if proof is slightly more complex.

**Reference (PR 9747, reviewer):**
> "This could be defined for any filter, right?...I think this is something that we want in general"

## `NormedDivisionRing` over `NormedField`

When generalizing asymptotic theorems, prefer `NormedDivisionRing` (non-commutative-safe) over `NormedField`.

**Reference (PRs 9808, 9814, YaelDillies):**
> "[NormedDivisionRing] rather than [NormedField]"

## Generalize `CommSemiring` → `Semiring` When Possible

Don't require commutativity unless the proof actually needs it.

**Reference (PR 9801, Eric Wieser):**
> "[CommSemiring R] can probably be weakened to [Semiring R]"

## Generalization Must Be Holistic

If generalizing a theorem, do it for ALL similar theorems/sections in the file, not just one.

**Reference (PRs 9808, 9814, YaelDillies):**
> "Could you also do this generalization in the `SMul` section?"

## `isMaxOn` Lemmas over Direct `IsMaxOn`/`IsMaxFilter`

Prefer `isMaxOn` lemmas (e.g., `isMaxOn_iff`) over directly using `IsMaxOn`/`IsMaxFilter`.

**Reference (PR 9933):**

## `R1Space` over `T2OrLocallyCompactRegularSpace`

Use `R1Space` (weaker but sufficient) over `T2OrLocallyCompactRegularSpace`.

**Reference (PR 10084):**

## Upgrade One-Way Theorems to `iff` When Naturally Bidirectional

Proactively convert directional theorems to iff form.

**Reference (PR 10119):**

## Class-vs-Structure Generalization Requires File-Level Restructuring

`LinearIsometryEquivClass` exists but is "basically useless" without parent file restructuring.

**Reference (PR 10105):**

## Universe Variable Alignment for Typeclass Parameters

When a class has parameterized structure, universe parameters should align with existing universe variables (`u₂` not arbitrary fresh `w`).

**Reference (PR 10215, joelriou):**

## `Is`-Prefix Convention for Predicate Classes

New predicate classes should use `Is`-prefix naming.

**Reference (PR 10215, jcommelin):**

## `Nonempty`-Wrapper Typeclass Pattern

`[Nonempty GCDMonoid α]` as explicit parameter is unusual but acceptable given MetrizableSpace precedent.

**Reference (PR 10327, ocfnash):**

## Generalize to Weakest Assumptions

Prefer the weakest sufficient assumptions (e.g., `ContinuousAt` over `ContinuousOn` when neighborhood suffices).

**Reference (PR 10303, sgouezel):**

## `PosMulMono` / `PosMulStrictMono` over `OrderedCommSemiring`

Prefer `PosMulMono` (weaker typeclass) over `OrderedCommSemiring` for positivity-based monotonicity.

**Reference (PR 10481):**
