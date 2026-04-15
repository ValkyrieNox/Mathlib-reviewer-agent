# Blind Comment Recall Hits

Strict comment recall: 18/721 = 0.0250

Partial overlaps: 56

## Strict Hits

### PR 12266 | Mathlib/Topology/PartitionOfUnity.lean:None | comment #74
PR: None
Original comment:
```text
```suggestion
/-- A variation of **Urysohn's lemma**.

In a locally compact T2 space `X`, for a compact set `t` and a
```
and rewrap below
```
Generated review:
```text
REVISE: This change is operating at the right bridge/view layer overall, reusing `PartialRefinement`, `BumpCovering`, and `PartitionOfUnity` rather than inventing a new owner abstraction, but the public surface still needs cleanup: the docstring on `BumpCovering.exists_isSubordinate_hasCompactSupport_of_locallyFinite_t2space` is mathematically incorrect for the theorem it documents (it says “normal”/“closed” although the statement assumes `LocallyCompactSpace` + `T2Space` and `IsCompact s`), and the new declarations/proofs visibly leave many ASCII lambdas `fun ... =>` instead of the required `fun ... ↦` form.
```
Judge reason: Original asks for a docstring rewrite for this partition-of-unity/Urysohn variation; generated review flags that the theorem's docstring is incorrect and needs cleanup, which is the same underlying documentation issue.

### PR 19245 | Mathlib/Algebra/Order/Ring/Finset.lean:None | comment #19
PR: None
Original comment:
```text
Don't these lemmas also work for something much weaker than semiring? It looks like this one needs less than `sup'_mul₀`.
```
Generated review:
```text
REVISE: The new `Nat.cast_finsetSup'`/`cast_finsetInf'` bridge lemmas look directionally right, but this PR needlessly changes the public API of existing `Nat.cast_min`/`Nat.cast_max` by flipping formerly implicit binders to explicit ones just to feed them to `comp_sup...`, which can break downstream uses without adding mathematical content; keep those declarations stable and eta-expand locally instead. Also, `cast_finsetSup` is presented only under `[CanonicallyLinearOrderedSemifield R]`, which looks stronger than the proof ingredients visible in the diff (`cast_max` plus preservation of `0`), so the public bridge should be organized around the weakest natural ordered-semiring/canonical-order abstraction rather than an unnecessarily specific field-level target.
```
Judge reason: Both raise that the assumptions are stronger than necessary and that the lemmas should be stated under weaker typeclass hypotheses.

### PR 19245 | Mathlib/Algebra/Order/Ring/Finset.lean:None | comment #21
PR: None
Original comment:
```text
```suggestion
variable [LinearOrderedSemiring R] {s : Finset ι}

set_option linter.docPrime false in
@[simp, norm_cast]
lemma cast_finsetSup' (f : ι → ℕ) (hs) : ((s.sup' hs f : ℕ) : R) = s.sup' hs fun i ↦ (f i : R) := by
  induction hs using Finset.Nonempty.cons_induction <;> simp [*]

set_option linter.docPrime false in
@[simp, norm_cast]
lemma cast_finsetInf' (f : ι → ℕ) (hs) : (↑(s.inf' hs f) : R) = s.inf' hs fun i ↦ (f i : R) := by
  induction hs using Finset.Nonempty.cons_induction <;> simp [*]
```

these can all be easily golfed and generalised
```
Generated review:
```text
REVISE: The new `Nat.cast_finsetSup'`/`cast_finsetInf'` bridge lemmas look directionally right, but this PR needlessly changes the public API of existing `Nat.cast_min`/`Nat.cast_max` by flipping formerly implicit binders to explicit ones just to feed them to `comp_sup...`, which can break downstream uses without adding mathematical content; keep those declarations stable and eta-expand locally instead. Also, `cast_finsetSup` is presented only under `[CanonicallyLinearOrderedSemifield R]`, which looks stronger than the proof ingredients visible in the diff (`cast_max` plus preservation of `0`), so the public bridge should be organized around the weakest natural ordered-semiring/canonical-order abstraction rather than an unnecessarily specific field-level target.
```
Judge reason: The generated review's complaint that `cast_finsetSup` is stated only for `[CanonicallyLinearOrderedSemifield R]` and should be generalized matches this suggestion to golf/generalize the bridge lemmas to a weaker `LinearOrderedSemiring` setting.

### PR 19245 | Mathlib/Algebra/Order/Ring/Finset.lean:None | comment #23
PR: None
Original comment:
```text
following the above, this one doesn't need floor semiring any more.
```
Generated review:
```text
REVISE: The new `Nat.cast_finsetSup'`/`cast_finsetInf'` bridge lemmas look directionally right, but this PR needlessly changes the public API of existing `Nat.cast_min`/`Nat.cast_max` by flipping formerly implicit binders to explicit ones just to feed them to `comp_sup...`, which can break downstream uses without adding mathematical content; keep those declarations stable and eta-expand locally instead. Also, `cast_finsetSup` is presented only under `[CanonicallyLinearOrderedSemifield R]`, which looks stronger than the proof ingredients visible in the diff (`cast_max` plus preservation of `0`), so the public bridge should be organized around the weakest natural ordered-semiring/canonical-order abstraction rather than an unnecessarily specific field-level target.
```
Judge reason: Both comments say the lemma should no longer require such a strong structure and can be stated with weaker assumptions.

### PR 26074 | Mathlib/Dynamics/BirkhoffSum/MeasurePreserving.lean:None | comment #2
PR: None
Original comment:
```text
I would guess it's enough to assume everywhere that f is `QuasiMeasurePreserving`, right?
```
Generated review:
```text
REVISE: In `Mathlib/Dynamics/BirkhoffSum/QuasiMeasurePreserving.lean`, the new proofs still use ASCII lambda arrows in several places (`fun _ => ...`, `fun i => ...`, `fun _ h _ => h`), which violates the stated Lean style requirement to use `↦`; from the diff the mathematical content and the choice to organize these lemmas around the `QuasiMeasurePreserving` owner abstraction look appropriate, but this style regression should be fixed before approval.
```
Judge reason: Both concern replacing stronger assumptions with `QuasiMeasurePreserving`; the generated review explicitly says organizing the lemmas around `QuasiMeasurePreserving` is appropriate.

### PR 26074 | Mathlib/Dynamics/BirkhoffSum/MeasurePreserving.lean:None | comment #3
PR: None
Original comment:
```text
Indeed, that suffices. I was unaware of `QuasiMeasurePreserving` previously. Updated correspondingly.
```
Generated review:
```text
REVISE: In `Mathlib/Dynamics/BirkhoffSum/QuasiMeasurePreserving.lean`, the new proofs still use ASCII lambda arrows in several places (`fun _ => ...`, `fun i => ...`, `fun _ h _ => h`), which violates the stated Lean style requirement to use `↦`; from the diff the mathematical content and the choice to organize these lemmas around the `QuasiMeasurePreserving` owner abstraction look appropriate, but this style regression should be fixed before approval.
```
Judge reason: This comment confirms the switch to `QuasiMeasurePreserving`, which the generated review also recognizes as the right organization.

### PR 26107 | Mathlib/NumberTheory/NumberField/CMField.lean:None | comment #1
PR: None
Original comment:
```text
Do we really want this as a separate definition? What about an `abbrev` or `notation`? The same for `ringOfIntegersComplexConj` above. I am just worried that all these definitions will at some point create annoying barriers to `simp` or whatever.
```
Generated review:
```text
REVISE: The new `ringOfIntegersComplexConj` and `unitsComplexConj` declarations are bridge/view aliases, but in the diff they are only renamed wrappers around the canonical `RingOfIntegers.mapAlgEquiv` and `Units.mapEquiv` interfaces, which leaves a parallel wrapper API in violation of the exact-interface-reuse/no-gratuitous-packaging rules; moreover the added proofs still contain forbidden named-argument forwarding such as `MulAction.mem_fixedBy_zpowers_iff_mem_fixedBy (g := ...) (a := ...)` and `Complex.conj_rootsOfUnity (n := ...)`, so I would tighten this to direct canonical reuse and idiomatic unnamed proof calls before approving.
```
Judge reason: It raises the same core concern that `unitsComplexConj` and `ringOfIntegersComplexConj` should not be separate wrapper definitions, preferring canonical reuse over extra API layers.

### PR 26107 | Mathlib/NumberTheory/NumberField/CMField.lean:None | comment #7
PR: None
Original comment:
```text
Again I am not sure if we want a separate definition.
```
Generated review:
```text
REVISE: The new `ringOfIntegersComplexConj` and `unitsComplexConj` declarations are bridge/view aliases, but in the diff they are only renamed wrappers around the canonical `RingOfIntegers.mapAlgEquiv` and `Units.mapEquiv` interfaces, which leaves a parallel wrapper API in violation of the exact-interface-reuse/no-gratuitous-packaging rules; moreover the added proofs still contain forbidden named-argument forwarding such as `MulAction.mem_fixedBy_zpowers_iff_mem_fixedBy (g := ...) (a := ...)` and `Complex.conj_rootsOfUnity (n := ...)`, so I would tighten this to direct canonical reuse and idiomatic unnamed proof calls before approving.
```
Judge reason: It matches the same concern that a separate definition may be undesirable and that the code should avoid introducing extra wrapper declarations.

### PR 26985 | Mathlib/Analysis/Calculus/ImplicitFunction/OfProdDomain.lean:127 | comment #20
PR: None
Original comment:
```text
```suggestion
  apply Eventually.image_of_prod (r := fun x y ↦ f (x, y) = f u ↔ ψ x = y) hψ
```
Minor point: I believe the style these days is to use `↦` instead of `=>`. See other instances throughout the PR.
```
Generated review:
```text
REVISE: The new `ProdDomain` bridge looks mathematically faithful and keeps the source-facing implicit function central, but the final Lean surface still violates the hard style requirements in the prompt: the diff introduces several ASCII lambdas `fun ... =>` in new/touched declarations and proofs, notably in `Mathlib/Analysis/Calculus/ImplicitFunction/ProdDomain.lean` (the body of `implicitFunctionOfProdDomain`, `implicitFunctionOfProdDomain_def`, `eventually_apply_eq_iff_implicitFunctionOfProdDomain`, and the relation passed to `Eventually.image_of_prod`) and in the new proof term for `leftFun_eq_iff_implicitFunction` in `Implicit.lean`; these should be rewritten with `fun ... ↦` before approval.
```
Judge reason: Both identify the same style problem: using ASCII `fun ... =>` where Mathlib style prefers `fun ... ↦`, including in `ProdDomain.lean`.

### PR 27742 | Mathlib/Data/Nat/Nth.lean:287 | comment #10
PR: None
Original comment:
```text
This is a weird spelling for
```suggestion
    (hmaps : Set.MapsTo f { n : ℕ | n < {x | p x}.encard } (setOf p))
    (hmono : StrictMonoOn f { n : ℕ | n < {x | p x}.encard }) {n : ℕ} :
```
right? What's the reason you are using it?
```
Generated review:
```text
REVISE: These lemmas are a bridge/view characterization of the core object `Nat.nth`, but they add new public API in terms of the legacy predicate `∀ hf : Set.Finite (setOf p), n < hf.toFinset.card` rather than the now-canonical cardinality interface; the file comment itself says this pattern only survives from before `Set.encard`, so the refinement is not at the right abstraction level. The mathematics seems aimed correctly at `Nat.nth`, but the statements should be recast around `n < {x | p x}.encard` (or an equivalent named canonical domain notion) instead of exposing finite-witness bookkeeping in the public surface.
```
Judge reason: Both focus on the same underlying concern: the API is stated using the older finite-witness/cardinality spelling instead of the more canonical `Set.encard` formulation.

### PR 27742 | Mathlib/Data/Nat/Nth.lean:287 | comment #12
PR: None
Original comment:
```text
I agree that we should opt for local consistency for now but I think we should plan for a future in which the spelling Yaël highlights comes to exist. How about we add a comment at the top of the file along the lines of:
```
## Implementation details

Much of the below was written before `Set.encard` existed and partly for this reason uses the
pattern `∀ hf : Set.Finite (setOf p), n < hf.toFinset.card` rather than `n < {x | p x}.encard`.
We should consider changing this.
```
I note there is already a paragraph (`There has been some discussion ...`) which would also naturally fit into this new section.
```
Generated review:
```text
REVISE: These lemmas are a bridge/view characterization of the core object `Nat.nth`, but they add new public API in terms of the legacy predicate `∀ hf : Set.Finite (setOf p), n < hf.toFinset.card` rather than the now-canonical cardinality interface; the file comment itself says this pattern only survives from before `Set.encard`, so the refinement is not at the right abstraction level. The mathematics seems aimed correctly at `Nat.nth`, but the statements should be recast around `n < {x | p x}.encard` (or an equivalent named canonical domain notion) instead of exposing finite-witness bookkeeping in the public surface.
```
Judge reason: Both identify the same abstraction-level issue: public lemmas should eventually move from the legacy finite-witness/cardinality pattern to the canonical `Set.encard` interface, even if current local consistency is maintained temporarily.

### PR 28953 | Mathlib/Analysis/Complex/AbsMax.lean:None | comment #1
PR: None
Original comment:
```text
That seems to do with `LinearAlgebra` more so than anything else.
```
Generated review:
```text
REVISE: At the declaration level this diff looks semantically neutral and the new homes are plausible canonical owners (`Analysis` for `Complex.Norm`/`Order`, `LinearAlgebra` for `Complex.FiniteDimensional`), but as a bridge/view layer reorganization it does not preserve the public module API: `Mathlib.Data.Complex.{Cardinality,Norm,Order,FiniteDimensional}` are removed outright, only in-repo imports are updated, and the `file-removed` label confirms there are no `deprecated_module` compatibility shims, so downstream users importing the old paths will break even though the mathematical content is unchanged.
```
Judge reason: This comment argues the content belongs with `LinearAlgebra`, and the generated review explicitly identifies `LinearAlgebra` as the plausible canonical home for `Complex.FiniteDimensional`.

### PR 28953 | Mathlib/Analysis/Complex/AbsMax.lean:None | comment #2
PR: None
Original comment:
```text
You mean `Complex.FiniteDimensional`? Sure! There is no `Complex` folder inside `LinearAlgebra`, though --- would you prefer that I create one?
```
Generated review:
```text
REVISE: At the declaration level this diff looks semantically neutral and the new homes are plausible canonical owners (`Analysis` for `Complex.Norm`/`Order`, `LinearAlgebra` for `Complex.FiniteDimensional`), but as a bridge/view layer reorganization it does not preserve the public module API: `Mathlib.Data.Complex.{Cardinality,Norm,Order,FiniteDimensional}` are removed outright, only in-repo imports are updated, and the `file-removed` label confirms there are no `deprecated_module` compatibility shims, so downstream users importing the old paths will break even though the mathematical content is unchanged.
```
Judge reason: The original comment is about moving `Complex.FiniteDimensional` into the `LinearAlgebra` area, and the generated review captures that same placement concern by naming `LinearAlgebra` as its plausible canonical owner.

### PR 28953 | Mathlib/Analysis/Complex/AbsMax.lean:None | comment #3
PR: None
Original comment:
```text
I mean complex linear algebra is an essential thing to life. So yes.
```
Generated review:
```text
REVISE: At the declaration level this diff looks semantically neutral and the new homes are plausible canonical owners (`Analysis` for `Complex.Norm`/`Order`, `LinearAlgebra` for `Complex.FiniteDimensional`), but as a bridge/view layer reorganization it does not preserve the public module API: `Mathlib.Data.Complex.{Cardinality,Norm,Order,FiniteDimensional}` are removed outright, only in-repo imports are updated, and the `file-removed` label confirms there are no `deprecated_module` compatibility shims, so downstream users importing the old paths will break even though the mathematical content is unchanged.
```
Judge reason: This is agreement that the complex linear algebra material should move under `LinearAlgebra`, which is directly reflected in the generated review's assessment of `Complex.FiniteDimensional`.

### PR 32210 | Mathlib/Analysis/Distribution/TestFunction.lean:486 | comment #1
PR: None
Original comment:
```text
As I commented on Luigi's PR #30240, I think this (and the other declarations that already exist like this) should be an `abbrev`. I think the fears about the `if` showing up are overblown, and it would be better to have fewer distinct definitions floating around. Currently, we're talking about having *all* of the following:

`{iteratedFDeriv, FDeriv} × {LM, CLM} × {WithOrder, ⊤} × {TestFunctions, Distributions}` which is already 16 (!!) closely related declarations. It would be nice to cut those in half.
```
Generated review:
```text
REVISE: At the `core/canonical` layer, this PR reintroduces the `WithOrder`/smooth-specialization split for `TestFunction.iteratedFDerivWithOrderLM` and `TestFunction.iteratedFDerivLM`, even though the same diff simultaneously removes that duplication from `ContDiffMapSupportedIn` and renames the order-tracking operator to the canonical `iteratedFDerivLM`; that leaves two parallel public root declarations for the same notion, contrary to the surrounding abstraction style and the “no duplicate wheel/public wrapper API” requirement. Please align `TestFunction` with the refined owner API by making the order-aware map the primary public `iteratedFDerivLM` (with the smooth case only as a specialization/lemma if desirable), rather than adding a second smooth-only wrapper.
```
Judge reason: Both comments object to proliferating closely related declarations and argue for collapsing the API around a single primary definition rather than maintaining parallel wrappers. The generated review's complaint about reintroducing a `WithOrder`/smooth split and creating duplicate public declarations matches the original concern.

### PR 34249 | Mathlib/GroupTheory/GroupAction/Hom.lean:652 | comment #3
PR: None
Original comment:
```text
The name here should be just `instFunLike`, you can even just omit it and Lean will supply:
```suggestion
@[to_additive existing (dont_translate := M N) (relevant_arg := A)]
instance : FunLike (A →ₑ*[φ] B) A B where
```
```
Generated review:
```text
REVISE: This is a `bridge/view` PR, so the existing additive owner API needs to be preserved exactly, but the diff reintroduces the additive `Zero`/`coe_zero`/`zero_apply` declarations under `_root_.DistriMulActionHom...` rather than `DistribMulActionHom...`; that typo creates a stray parallel namespace and breaks the canonical additive public names instead of reusing them verbatim.
```
Judge reason: Both are fundamentally about preserving the exact existing additive public API names in a bridge/view PR rather than introducing noncanonical names; the original comment focuses on `instFunLike`, and the generated review states that exact additive names must be reused verbatim.

### PR 36767 | Mathlib/Geometry/Manifold/Notation.lean:None | comment #1
PR: None
Original comment:
```text
What do you think about this rewording?
```suggestion
by searching in local context for either a `FiberBundle F E` or
`TopologicalSpace (TotalSpace F E)` instance.

We could try a more systematic search of `TotalSpace F E` anywhere in the local context,
but the current heuristic is faster and sufficient so far. -/
```
```
Generated review:
```text
REVISE: The new `findModelFiber?` logic in `Mathlib/Geometry/Manifold/Notation.lean` correctly broadens `T%` so a local `TopologicalSpace (Bundle.TotalSpace F E)` can determine the model fiber even without `[FiberBundle F E]`, but the failure path and updated negative test still claim that a `FiberBundle` instance is the missing requirement; after this change that diagnostic is no longer accurate and will push users toward a strictly stronger assumption than necessary, so the error should mention both supported inference routes (or more neutrally that the model fiber could not be inferred).
```
Judge reason: The generated review matches the core concern that messaging should reflect both inference routes, not just `FiberBundle`, which is exactly what this rewording suggestion addresses.

### PR 36767 | Mathlib/Geometry/Manifold/Notation.lean:None | comment #4
PR: None
Original comment:
```text
```suggestion
    trace[Elab.DiffGeo.TotalSpaceMk] "Could not find a relevant `FiberBundle` instance in context"
```
```
Generated review:
```text
REVISE: The new `findModelFiber?` logic in `Mathlib/Geometry/Manifold/Notation.lean` correctly broadens `T%` so a local `TopologicalSpace (Bundle.TotalSpace F E)` can determine the model fiber even without `[FiberBundle F E]`, but the failure path and updated negative test still claim that a `FiberBundle` instance is the missing requirement; after this change that diagnostic is no longer accurate and will push users toward a strictly stronger assumption than necessary, so the error should mention both supported inference routes (or more neutrally that the model fiber could not be inferred).
```
Judge reason: Both comments target the failure-path wording that still says only a `FiberBundle` instance is being searched for or missing, despite the new broader inference behavior.
