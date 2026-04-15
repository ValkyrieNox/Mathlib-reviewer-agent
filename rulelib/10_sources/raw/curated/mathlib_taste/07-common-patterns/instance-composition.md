# Instance Composition

## Keep Instance Dependencies Direct

Avoid indirect instance chains that introduce noncomputability. Keep structurally related instances defined near each other.

**Do:** `Finset.monoid` should not transitively depend on `Set.semigroup`
**Don't:** Create long instance chains that cause `noncomputable` to trickle downstream

**Why:** Indirect dependencies cause computability issues, import order fragility, and make instance resolution harder to trace.

## Reject Non-Commuting Instance Cycles

Do not create non-commuting instance cycles.

## Avoid Blanket Typeclass Matrices

Do not add broad instance coverage for all type combinations (e.g., `HDiv * * *` for all numeric types).

## No Metavariables in Non-Out-Params During TC Search

Typeclass search should not have to solve non-out-parameter metavariables.

**Do:** Make non-out-parameter arguments concrete before instance search.
**Don't:** Introduce instances that require solving non-out-params like `Group ?α`.

## Coercion Instances Must Avoid Inference Loops

Coercions are high-risk for global inference behavior and macro elaboration.

**Do:** Prefer stricter coercion patterns that keep inference deterministic.
**Don't:** Add broad coercion instances that can trigger dangerousInstances warnings or nontermination.

## Choose the Correct Coercion Class

Pick coercion classes by side-condition fit, not by convenience.

**Do:** Use `CoeTC` when neither `CoeHead` nor `CoeTail` side conditions apply.
**Don't:** Force `CoeHead` or `CoeTail` in signatures that violate their intended side conditions.

## Keep a Single Canonical Hom Coercion Path

Hom-like APIs should coerce through one canonical symbol.

**Do:** Route coercions through `FunLike.coe` and keep canonical coercion projections marked with `@[coe]`.
**Don't:** Keep parallel `CoeFun` pathways that unfold to different projection chains.

## Add `CoeFun` Instances Only When `FunLike` Is Insufficient

Coercion behavior should remain on the canonical `FunLike` path unless a concrete failure requires more.

**Do:** Keep `FunLike` coercions canonical, make arguments explicit first, and add a focused `CoeFun` instance only when unresolved coercion failures persist without performance regressions.
**Don't:** Reintroduce broad `CoeFun` instances as a first-line fix or keep them when they trigger timeout regressions elsewhere.

## Remove Stale `dangerousInstance` Suppressions

Lint suppressions should exist only when a live issue remains.

**Do:** Remove `@[nolint dangerousInstance]` when the linter does not report a real issue.
**Don't:** Keep `dangerousInstance` suppressions as precautionary leftovers.

## Place Foundational Instances Near the Owning Type

Keep core instances close to the defining type to reduce API drift and discovery friction.

**Do:** Place manually-added foundational instances near the canonical type definition files.
**Don't:** Scatter foundational instances far from the owning type without a dependency reason.

## Use Canonical Constructors to Avoid Instance Diamonds

**Do:** Build instances from canonical constructors such as `Function.Injective.addCommMonoidWithOne` and direct subtype constructors like `⟨n, n.cast_nonneg'⟩`.
**Don't:** Add bespoke intermediate instance definitions when canonical constructors already provide the required structure.

## Promote Repeated Local Workarounds to One Canonical Instance

When one file needs the same local instance workaround repeatedly, lift it to one canonical instance.

**Do:** Add one global instance in the owning type file when the instance is broadly needed across the module family.
**Don't:** Repeat local `haveI` or local-instance patches across many declarations.

## Add Category-Hom `FunLike` Instances in Owning Basic Files

Morphisms in concrete algebraic categories should expose the same coercion interfaces across files.

**Do:** Define `FunLike` instances for category-hom types in the category basic file so downstream files infer coercions uniformly.
**Don't:** Patch downstream proofs with local coercion instances or manual arrow expansion.

## Mirror Derive-Handler Shape for Manual `ConcreteCategory` Instances

When `deriving` fails for `ConcreteCategory`, use the same shape as derive-handler output.

**Do:** Write manual instances as `by dsimp [TypeName]; infer_instance` when that succeeds.
**Don't:** Hand-build concrete-category records field-by-field when the derive-handler shape is available.

## Prefer Hom-Class Instances Over Ad Hoc Coercion Patches

Use the canonical morphism class surface for bundled order and algebraic homs.

**Do:** Add or reuse canonical `...HomClass` instances in owning hom files and let category files consume them.
**Don't:** Patch each downstream category file with one-off coercion or `FunLike` workarounds.

## `1` vs `one` Absorbing Element Naming

Prefer `one` in `Pi` contexts where `Pi.single 1` would conflict with `1`. Use explicit `one` to avoid ambiguity.

**Do:** `one : α` in `Pi` contexts where `1` is ambiguous
**Don't:** `1` in contexts where it means `Pi.single 1`

## Prefer Inference Over Explicit `inst` Arguments

When an instance is already available in local context, let typeclass inference use it.

**Do:** Rely on typeclass inference for local instance arguments by default.
**Don't:** Pass explicit `inst...` terms unless inference fails for a concrete reason.

## Fill Cast Fields Explicitly in Composite Instances

Composite instances should not rely on inherited default cast implementations.

**Do:** Define `natCast` and `intCast` fields explicitly, including proof fields, in Pi-like and lifted wrapper instances.
**Don't:** Assume inherited defaults will reduce correctly in function-space or transport wrappers.

## Extend the Strongest Correct Base Instance

When composing instances, start from the largest already-correct base instance to avoid drift and duplicated obligations.

**Do:** Extend the strongest compatible base instance and add only missing fields.
**Don't:** Rebuild from weaker base classes when a stronger base instance already captures the required structure.

## Do Not Add Redundant Weaker Instances

If a stronger instance already implies the target structure, reuse it instead of adding a duplicate instance declaration.

**Do:** Derive from existing stronger instances (for example `CompleteBooleanAlgebra`-backed order instances) when they already provide the needed fields.
**Don't:** Add parallel weaker instances that restate structure already available through stronger canonical instances.

## Avoid Redundant Concrete Cast Instances

Concrete cast instances should follow one canonical path per type.

**Do:** Reuse the existing cast-class pipeline and keep only the required cast lemmas.
**Don't:** Add duplicate standalone cast instances for concrete types when canonical casts already exist.

## Remove Ad Hoc Cast Instances that Compete with Canonical Paths

Cast-instance cleanup should eliminate parallel coercion routes.

**Do:** Remove extra cast instances such as ad hoc `NatCast` implementations when the canonical derived path already exists.
**Don't:** Keep competing concrete cast instances that introduce coercion ambiguity or defeq instability.

## Prefer Canonical Coercions Over `toFun` Workarounds

When coercion elaboration becomes fragile, fix the coercion path instead of adding projection-heavy workarounds.

**Do:** Add or repair canonical `FunLike` and `@[coe]` coercion instances so lemmas can use coercion application forms.
**Don't:** Scatter explicit `.toFun` projections as a workaround for simp or elaboration failures.

## Keep Exactly One Most-General Instance Implementation

When multiple implementation routes are possible for the same class behavior, keep one canonical most-general implementation.

**Do:** Route specialized instances through the single most-general implementation to avoid diamonds.
**Don't:** Add parallel instance implementations for the same behavior in multiple files or classes.

## Place Canonical Instances in the Owning Typeclass File

Foundational instances for core typeclasses should live with the typeclass hierarchy that owns them.

**Do:** Put canonical class-extending instances in the main owning algebra/typeclass files.
**Don't:** Introduce foundational class instances inside tactic or feature-specific files.

## Keep Default Operation Bodies Behind Named Definitions

Default class operations should stay opaque at instance transparency boundaries.

**Do:** Put default operation bodies in named helper definitions and reference those helpers from class fields.
**Don't:** Inline default operation lambdas directly in class field defaults when transparency-sensitive automation relies on opacity.

## Keep Defeq Instance Shims Local

Definitional-equality bridge instances should be local to avoid global search loops.

**Do:** Use local `haveI` bridges inside affected proofs when converting between defeq-equivalent instance heads.
**Don't:** Add global two-way bridge instances just to satisfy a local theorem.

## Keep Exactly One Declaration per Instance Head

Duplicate instances with the same head create review noise and fragile behavior.

**Do:** Keep a single canonical declaration for each instance head in a file.
**Don't:** Leave duplicate instances with the same head, even if they are separated by large blocks.

## Prefer `TypeMax` Universe Forms When They Reduce Manual Instance Scaffolding

**Do:** Use `TypeMax` universe forms when they allow canonical instances to synthesize directly.
**Don't:** Use equivalent universe expressions that force manual instance declarations in generic code.

## Match Core Instance Head Shapes for Shared Classes

**Do:** Match core parameter and out-parameter layout when adding shared class instances such as GetElem.
**Don't:** Introduce alternate instance heads that overlap core behavior and create competing instance search paths.

## Make Decidable Relation Instances Maximally General

Relation decider instances should assume only what the relation needs.

**Do:** Parameterize relation-decider instances by component relation decidability assumptions.
**Don't:** Require stronger global assumptions when relation-level assumptions are sufficient.

## Avoid Convenience Instances with No Search Value

**Do:** Prefer explicit definitions plus `inferInstance` when typeclass search already finds the needed structure.
**Don't:** Add new global instances whose only purpose is to avoid one local explicit call.

## Pair Dual Well-Founded Instances

**Do:** Add both `WellFoundedLT` and `WellFoundedGT` instances for new constructions, and derive one from the other through order duality when possible.
**Don't:** Add only one well-founded direction on a new instance family and leave the dual direction missing.

## Give Reused Nontrivial Instances Stable Names

**Do:** Give nontrivial product or dual instances stable explicit names when later proofs need to reference them directly.
**Don't:** Rely on autogenerated anonymous instance names for instances that will be reused in declarations.

## Performance-Driven Instance Rewrites Need Evidence Plus a Maintainability Plan

When replacing canonical helper-based instance derivations with explicit/direct inheritance for performance, reviewers expect both reproducible evidence and an exit strategy for maintainability.

**Do:** attach benchmark evidence, explain the search-path root cause, and (when possible) track a follow-up generator/metaprogram path to reduce boilerplate.
**Don't:** merge large manual instance expansions based only on anecdotal slowdown claims with no maintainability mitigation.

**Reference (PR 10617, YaelDillies/eric-wieser/mattrobball):**
> "Do we understand why we can't use `Function.Injective.something` without a big performance penalty?"
> "Can we have a programmatic way to generate those instances ..."

## Document Instance Strengthening Relationships on Weaker Instance

When removing a weaker instance for a stronger one, add a doc note on the weaker location explaining the relationship.

**Do:** `/-- Note: \`AddMonoid.nat_smulCommClass\` requires stronger assumptions on \`α\` --/`
**Don't:** Remove instance silently without documentation

**Reference (PR 9455, eric-wieser):**
> Reviewer requested doc notes be added when moving scalar compatibility instances.

## Generalization Before Specialization: `Nat.iterateM` before TM-specific `step_chain`

Consider general monadic iteration patterns before specialized variants.

**Reference (PR 9449, eric-wieser):**
