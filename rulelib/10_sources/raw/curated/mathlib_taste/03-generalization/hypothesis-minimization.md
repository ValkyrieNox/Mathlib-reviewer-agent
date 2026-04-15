# Hypothesis Minimization

## Remove Unnecessary Hypotheses

If a theorem is provable without a hypothesis, prove it without that hypothesis.

**Do:** State the theorem with the minimal necessary hypotheses
**Don't:** Keep unnecessary assumptions as speculative safeguards or because a corner case looks interesting

The burden of proof is on adding a hypothesis. If it is true without the assumption, remove the assumption.

## Prefer Structures Over Classes When Class Status Adds No Convenience

Classes are useful when typeclass resolution provides automatic inference. When that convenience is not needed, a structure may be cleaner.

**Do:** Use `structure CatCommSq` (or a class if inference is genuinely helpful) based on actual utility, not inertia
**Don't:** Keep a class simply because the prior version was a class — `Exact` was demoted from class to structure as an improvement

**Reference (PR 6233, TwoFX):**
> "I'm not completely sold on the idea that `CatCommSq` is a class. We have many classes where it's only _sometimes_ convenient to have it as a class, and I think we're not really happy with most of them. In the case of `Exact`, we demoted it to a structure, which was an improvement."

## Clear Irrelevant Variables Before Statement-Shaping Steps

**Do:** Clear section variables that are not semantically part of the target theorem before `rintro`, `cases`, or `rfl`-driven steps that can pull them into generated statement terms.
**Don't:** Leave unrelated variables in context and let tactic elaboration retain them in theorem statements.

## Prefer Simpler Hypotheses Over More Specific Ones

When a choice must be made between `[DecidablePred ...]` and simpler `[DecidableEq M] [Nontrivial M] [NoZeroDivisors M]`, prefer the simpler set unless precision is genuinely required.
**Do:** Use the minimal hypothesis set that makes the theorem provable
**Don't:** Overfit hypotheses to a specific corner case

## Use `classical` Locally Instead of Adding Proof-Only Decidability Hypotheses

If decidability is only needed for proof search and not part of the theorem statement, use local `classical` in the proof.

**Do:** `import Mathlib.Tactic.Classical` and start the proof with `classical`
**Don't:** Add `[Decidable ...]` hypotheses unless they are genuinely part of the statement

## Use `classical!` When Local Decidable Inference Is Still Missing

**Do:** Upgrade a proof-local `classical` block to `classical!` when Lean 4 still needs local decidable instances to close goals.
**Don't:** Add permanent decidability hypotheses or ad hoc instance plumbing before trying `classical!` in the local proof.

## Add `choose_spec` Theorems Alongside `choose` Definitions

When adding a definition that uses `choose`, add the corresponding `choose_spec` theorem documenting the choice property.

**Do:** Add `choose_spec` theorems for all `choose`-based definitions — at minimum document what property the chosen element satisfies
**Don't:** Add `choose`-based definitions without documenting the choice property

**Why:** `choose` makes a non-deterministic choice; `choose_spec` is the contract that documents what was chosen. Without it, callers cannot rely on the choice property.

**Reference (PR 8735, YaelDillies):**
> "If you're adding this definition, you should likely add the choose_spec theorems about it, at the least."

## Add Generalized Version to File Before Specialized Variants

When generalizing results from a specialized to a broader context, add the generalized theorem to the file first, then derive the specialized version.

**Do:** Add the general `Ring` theorem, then derive the `CommRing` version below it
**Don't:** Add specialized versions scattered throughout, forcing later generalization work

**Rationale:** Placing the general result first sets the canonical location and makes the API discoverable. Specialized results that follow are naturally placed nearby.

## Separate Data Requirements from Order Requirements

Keep base definitions on minimal typeclass requirements and strengthen only in lemmas that need stronger order laws.

**Do:** Define folds and constructors with minimal assumptions such as `Bot` or `Top`, then add `OrderBot` or `OrderTop` only in order-sensitive lemmas.
**Don't:** Require stronger order classes in base definitions when weaker data classes are sufficient.

## Strengthen Assumptions When Counterexamples Exist

If review finds a statement false under current assumptions, fix the statement by adding the required assumptions.

**Do:** Add missing assumptions such as invertibility or nonzero constraints when logically necessary.
**Don't:** Keep overgeneral statements and patch proofs with fragile ad hoc rewrites.

## Remove Assumptions Implied by Stronger Typeclasses

**Do:** Keep `[Field K]` without extra implied assumptions such as `[CommRing K]` and `[IsDomain K]`.
**Don't:** Keep redundant implied assumptions that increase elaboration noise and proof fragility.

## Remove Redundant `haveI` Scaffolding

Local instance scaffolding should disappear once inference works directly.

**Do:** Delete temporary local `haveI` declarations after typeclass inference succeeds without them.
**Don't:** Keep obsolete `haveI` scaffolding from earlier proof attempts.

## Derive Class Assumptions from Structural Witnesses

**Do:** Recover class instances from existing structural hypotheses when possible, for example deriving `TopologicalAddGroup` from a `WithSeminorms` witness inside the proof.
**Don't:** Keep theorem-level class assumptions that are already implied by a hypothesis bundled in the theorem statement.

## Prefer Structured Equality Hypotheses

**Do:** Use structured assumptions such as `EqOn f g s` and `f =ᶠ[𝓝[s] x] g` for local congruence results.
**Don't:** Use ad hoc assumptions of the form `∀ x ∈ s, f x = g x` when a standard structured predicate already exists.

## Prefer `IsUnit` for Invertibility-Only Arguments

**Do:** State lemmas with `IsUnit c` when only invertibility of `c` is required by the proof.
**Don't:** Require stronger ambient classes or extra side conditions such as `GroupWithZero` plus `c ≠ 0` for invertibility-only lemmas.

## Make Semantically Important Binders Explicit

Public declarations should keep key parameters visible in the binder list.

**Do:** Write semantically central binders explicitly in theorem and definition statements when users need to see or name them.
**Don't:** Rely on relaxed auto-implicit inference to hide key parameters in public declaration surfaces.

## Keep Proof Convenience Assumptions Out of Statement Surfaces

**Do:** Use local `classical` blocks and proof-local instance synthesis when extra decidability is only needed in the proof.
**Don't:** Add stronger statement-level assumptions such as global decidability or specialized finite-instance assumptions just to simplify proof scripts.

## Question `LinearOrder` When `PartialOrder` Suffices

When a lemma or definition uses `LinearOrder` as a hypothesis, verify that the full linear order is actually necessary. Often `PartialOrder` with additional properties is sufficient.

**Do:** Check whether the lemma truly needs totality (`∀ a b, a ≤ b ∨ b ≤ a`) or just antisymmetry and partial comparability
**Don't:** Assume `LinearOrder` is needed just because it was used in a previous version or because some elements are comparable

**Reference (PR 6728, eric-wieser):**
> "Do we actually need `LinearOrder` here, or is `PartialOrder` sufficient?"

## Prefer Universe-Polymorphic Declarations When Generalizing

When a lemma or definition is generalizable across universes, make it universe-polymorphic rather than fixing a specific universe level.

**Do:** Use `{u : UniverseLevel}` or named universe parameters to allow cross-universe usage
**Don't:** Lock declarations to a specific `Sort*` when the statement works at any universe

**Reference (PR 6723, eric-wieser):**
> "Making the type universe-polymorphic here is the right approach."

## `Finset ι` Is More General Than `Fintype ι` When Finiteness Is Already Known

When a result assumes a set/index type is finite, prefer `Finset ι` (which gives direct API access) over `Set.Finite ι` (which requires going through `Set.Finite` interface). `Finset` is the right choice when finiteness is already known from the context.

**Do:** Use `Finset ι` and `ι ∈ s` (set membership) when finiteness is known upfront
**Don't:** Require `Set.Finite ι` and use `Set.Finite.mem` when `Finset` API already covers the use case

**Why:** `Finset` gives direct access to `Finset.sum`, `Finset.prod`, `Finset.card`, and other finite operations. `Set.Finite` is better when finiteness is a property to be proven (e.g., "the image of a finite set under a function is finite"), but when you already know finiteness, `Finset` is the more convenient API.

**Also:** Use `Finset.image` and `Finset.mem_image_of_mem` (dot notation) instead of `Set.image` and `Set.mem_image_of_mem` when working in a `Finset` context — the `Finset` versions are more specific and reduce unnecessary universe polymorphism.

**Reference (PR 7236, j-loreaux + loefflerd):**
> "Is `Finset ι` more general than `Fintype ι`? ... I think `Finset` is what you want if you know it's a finite set from the start."

## Keep `Fintype` Local When It Is Only a Proof Device

If a theorem statement only needs structural finiteness or emptiness facts, do not force a global `Fintype` assumption just to run a proof.

**Do:** Keep theorem assumptions minimal and introduce local instances such as `letI := Fintype.ofIsEmpty` or `letI := Fintype.ofFinite α` inside the proof when enumeration is needed.
**Don't:** Add statement-level `[Fintype α]` assumptions when they are only used for an internal `dsimp`/rewriting step.

**Rationale:** This keeps theorem surfaces general while preserving proof ergonomics where finite enumeration is temporarily convenient.

**Reference (PR 8816, eric-wieser + jcommelin):**
> "Can we have a statement that merely needs `Finite` instead of `Fintype`?"
> "We should keep this lemma, but stated using a `letI := Fintype.ofIsEmpty`."

## Generalize Results to Kernels When the Generalization Is Natural

When a result about independence, conditional expectation, or measure theory is proved for a specific measure, consider whether it generalizes naturally to independence with respect to a kernel (`κ : ι → Measure Ω`). Kernels subsume both deterministic measures and partitions.

**Do:** State results in terms of `iIndepSets π μ` (where `μ : Measure Ω`) and `kernel.iIndepSets` (where `κ : ι → Kernel Ω γ`) in a unified way
**Don't:** Keep results specific to one measure type when a kernel generalization is straightforward

**Why:** Kernels (`Kernel Ω γ`) generalize both `Measure Ω` (a kernel with no input) and `Partitions` (deterministic kernels). Results about independence with respect to a kernel automatically specialize to independence with respect to a measure, covering more use cases without duplication.

**Also:** Add `.meas_biInter` and `.meas_iInter` lemmas as a convenient API surface on the independence hypothesis, so downstream code can write `h.meas_biInter s hf` instead of expanding the full definition.

**Reference (PR 7251, RemyDegenne):**
> "I think it's fine to generalize the `iIndepSets` definition to kernels. It's good to have the results about independence in terms of kernels."


## Check Whether a Lemma Already Exists Before Adding It

Before adding a new lemma, verify that it is not already derivable from an existing lemma (e.g., via `prod_congr`, `add_comm`, etc.).

**Do:** Check whether the desired result follows from an existing lemma with a one-line application
**Don't:** Add a new named lemma that is just `prod_congr` away from an existing one

**Example (PR 8612, YaelDillies):**
> "I don't think we want that lemma? It's just a `prod_congr` away from an existing one."

**Rationale:** Unnecessary lemmas clutter the API and create maintenance burden. If a result follows trivially from an existing lemma, don't add a new named lemma.

## Prefer Semilinear Maps Over Domain-Specific Module Copies

When the same mathematical result can be expressed in terms of a semilinear map or a specialized domain-module copy, prefer the semilinear map formulation.

**Do:** State the result in terms of maps between existing module types (e.g., `M →ₗ[R][σ] N`)
**Don't:** Introduce new domain-module copy types (`M × N`) that duplicate existing module API

**Rationale:** Semilinear maps are the canonical API in mathlib for structure-preserving maps with a ring homomorphism. Results stated in terms of semilinear maps are more reusable and avoid API duplication.

**Reference (PR 8638, eric-wieser):**
> "given these instances are non-canonical, I think it might have been better to state the results here in terms of maps."

## Verify That `SMulCommClass` Is Actually Constructible Before Generalizing

When generalizing from a commutative scalar action to `SMulCommClass`, the generalization is only valid if the `SMulCommClass` instance can actually be constructed. Do not assert that a `SMulCommClass` exists — construct it or verify the proof works without it.

**Do:** Check whether the generalization preserves the ability to construct `SMulCommClass`; if the non-commutative case requires a different proof approach, keep the stronger assumption or mark as a separate PR
**Don't:** Claim a `SMulCommClass` generalization is valid when the proof depends on commutativity that isn't reflected in the new assumption

**Rationale:** `SMulCommClass` is a Prop that can be stated but not always proved — the proof must actually work in the new generality. Non-commutative generalizations may require different definitions or separate PRs.

**Reference (PR 7538, sgouezel):**
> "Can we actually prove `SMulCommClass`? ... I suspect the answer is no."

## Remove Unnecessary Lambdas from Theorem Statements

When a theorem is intended to be used for rewriting, do not add unnecessary `fun` lambdas to its statement. Each extra lambda blocks `rw` from matching and causes `convert` to fail.

**Do:** State rewrite-target theorems with the minimal surface — no wrapper lambdas
**Don't:** Wrap intermediate expressions in `fun` when the theorem's purpose is to express a relationship that should be usable as a rewrite rule

**Why:** A lambda creates an abstraction barrier. `rw` can only rewrite at the top level or under reducible constants — it cannot look through lambdas. Similarly, `convert` fails when the rewrite path contains lambda-wrapped intermediate expressions.

**Reference (PR 8522, kim-em + kmill):**
> "This PR removes unnecessary lambda in theorem statements. We want to be able to `rw` by these lemmas."
> "we can't remove the lambda in theorems we want to rewrite by, as then `rw` can't use them when lambdas appear"
> "No, even just those lemmas cause problems with `convert`. Sad."

## Keep Existence Statements Universe-Stable

Existence theorems should not accidentally allow witnesses to vary with irrelevant universe choices.

**Do:** State existential results so witnesses are independent of universe artifacts.
**Don't:** Use theorem shapes where an existential witness can appear to depend on universe parameters.

**Rationale:** Universe-sensitive existential surfaces are unstable API and can cause subtle reuse issues.

**Reference (PR 9000, sgouezel):**
> "There is an issue ... that the `n₀` could depend on the universe."

## Avoid Speculative Abstractions Without Concrete Use Cases

Generalization should be justified by real downstream use or standard literature terminology.

**Do:** Keep statements at the concrete level when only one relation/structure is actually used.
**Don't:** Introduce broad abstractions preemptively when no clear user needs or domain references exist.

**Rationale:** Speculative abstractions increase API complexity and review load without immediate payoff.

**Reference (PR 9081, YaelDillies):**
> "I'm not sure we actually want this ... other than `≠`?"

## Weaken Equivalence Assumptions to Surjective Homomorphisms When Possible

When a proof only needs image-surjectivity behavior, do not keep an `Equiv` assumption.

**Do:** Restate lemmas with `f : G ->* N` plus `hf : Surjective f` when the proof supports it.
**Don't:** Keep stronger `f : G ≃* N` assumptions out of habit.

**Rationale:** Weaker assumptions make results broadly reusable and align with existing map/comap theorem families.

**Reference (PR 9185, eric-wieser):**
> "This lemma should only need `f` to be surjective, not an equivalence."

## Keep Prop Assumptions in Theorem Binders, Not Shared `variable` Blocks

Theorem-specific proposition assumptions should be written in each theorem statement so declarations remain readable in isolation.

**Do:** put assumptions like `(hfl : ...)` directly in the theorem binder list when they are part of the theorem contract.
**Don't:** hide theorem-specific Prop assumptions in a section-level `variable` block.

**Rationale:** readers and reviewers should be able to understand each theorem without reconstructing ambient section context.

**Reference (PR 10120, sgouezel):**
> "Prop assumptions like `hfl` should be mentioned in the theorems, not in the `variable` line..."

## Prefer Structured Nonemptiness Predicates

Use canonical `Nonempty` predicates when the API already supports them, rather than inequality-to-empty-set encodings.

**Do:** use forms like `s.Nonempty`.
**Don't:** use `s ≠ ∅` when the statement and downstream lemmas are naturally expressed with `Nonempty`.

**Rationale:** structured predicates compose better with existing lemma families and avoid extra coercion/rewrite steps.

**Reference (PR 10186, urkud):**
> "We use `s.Nonempty` instead of `s ≠ ∅`."

## Keep Non-Strict Generalizations as Additional Lemmas

If a proposed generalization changes assumptions in a non-comparable way, keep both lemmas.

**Do:** Add generalized variants alongside existing theorems when neither strictly implies the other.
**Don't:** Replace an existing lemma with a variant that is not a strict strengthening.

**Rationale:** Non-strict replacements can regress downstream users and rewrite workflows.

**Reference (PR 9185, eric-wieser):**
> "Given this is not a strict generalization, these should be in addition to the existing lemmas not instead of them."


## Split Strong-Hypothesis Equalities from Weak-Hypothesis Bounds

When an elegant equality theorem needs a strong assumption but the core monotone/bound statement does not, publish both layers instead of forcing all users into the strong assumption.

**Do:** expose weak-assumption lemmas first (for example `..._le` or `..._subset` forms), then derive equality corollaries under stronger hypotheses.
**Don't:** make every downstream user assume the strongest class (for example `PerfectRing`) when only a subset of lemmas truly needs it.

**Rationale:** this preserves maximal reuse while still offering strong canonical theorems where assumptions justify them.

**Reference (PR 9311, acmepjz/alreadydone):** review pushed for non-`PerfectRing` variants alongside stronger perfect-ring equalities.

## Avoid Artificial Source-Side Order Assumptions

Do not add ad hoc order structure on a source type just to make one proof route go through.

**Do:** reformulate results with map/injectivity hypotheses so ordering assumptions live on the target structure where they are semantically needed.
**Don't:** introduce arbitrary `LinearOrder`-style structure on source objects (for example free algebraic objects) only as proof scaffolding.

**Rationale:** artificial source-side structure leaks implementation details into API assumptions and blocks reuse.

**Reference (PR 9890, adomani/alreadydone):** review pushed to avoid “weird order on `FreeMonoid`” and state the lemma through a suitable map criterion.
