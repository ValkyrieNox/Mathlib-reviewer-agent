# Reviewer Report: PR #26985

Title: [Merged by Bors] - feat(Analysis/Calculus/ImplicitFunction): define implicitFunctionOfProdDomain
Author: agjftucker
Mode: dataset
Files changed: 4
Findings: 3

## Routed Slots
- `proof_work`: deep (score 6)
  reasons: always-on skim; default skim slot; proof-bearing declarations changed
- `existing_api_reuse_search`: deep (score 5)
  reasons: always-on skim; new or changed declaration headers; new definitions may overlap with existing API
- `documentation`: deep (score 4)
  reasons: always-on skim; default skim slot; new or changed declaration headers
- `file_import_namespace_home`: deep (score 3)
  reasons: always-on skim; import or namespace level changes
- `generalization_hypothesis_strength`: deep (score 3)
  reasons: always-on skim; theorem or lemma statement changes
- `naming`: deep (score 3)
  reasons: always-on skim; new or changed declaration headers
- `public_api_shape`: deep (score 3)
  reasons: always-on skim; new or changed declaration headers
- `simp_rewrite_normal_form`: deep (score 3)
  reasons: always-on skim; rewrite or simp markers found
- `typeclass_instance_design`: deep (score 3)
  reasons: always-on skim; instance or class related changes
- `performance_transparency`: skim (score 3)
  reasons: always-on skim; instance/class changes may affect inference cost; new definitions or abbreviations added
- `compat_meta`: skim (score 2)
  reasons: always-on skim; default skim slot
- `surface_style`: skim (score 2)
  reasons: always-on skim; default skim slot
- `abstraction_ownership_source_core_bridge`: skim (score 1)
  reasons: always-on skim

## Findings
1. [medium/high] proof rewrites are unfolding definitions instead of using stable API lemmas
   location: `Mathlib/Analysis/Calculus/ImplicitContDiff.lean:42`
   slot: `simp_rewrite_normal_form`
   rule ids: `CR-412b98f2bc51`
   rationale: The patch adds rewrite or simp code that unfolds definitions directly. Mathlib rewrite rules generally prefer existing API lemmas over `_def`-style unfolding because those proofs are more stable under refactors.
   suggested action: Look for an existing lemma expressing the intended behavior and rewrite through that API instead of unfolding the definition directly.
2. [medium/medium] there may already be an existing Mathlib API covering this new declaration
   location: `Mathlib/Analysis/Calculus/Implicit.lean:131`
   slot: `existing_api_reuse_search`
   rule ids: `CR-c2f349a42d4c`
   rationale: leansearch returned close semantic matches for the new declaration context, with `ImplicitFunctionData.prodFun_apply` in `Mathlib.Analysis.Calculus.Implicit` as the nearest hit. Existing-API rules require re-checking reuse before keeping a new theorem or definition surface.
   suggested action: Inspect `ImplicitFunctionData.prodFun_apply` and nearby declarations before keeping the new declaration; if the existing API already covers the use case, reuse or align with it instead.
  semantic support: leansearch semantic matches for 'prod Fun apply': ImplicitFunctionData.prodFun_apply, IsContDiffImplicitAt.implicitFunction_apply, ImplicitFunctionData.prodFun
  nearby API: `ImplicitFunctionData.prodFun_apply` in `Mathlib.Analysis.Calculus.Implicit` (distance 0.267)
  nearby API: `IsContDiffImplicitAt.implicitFunction_apply` in `Mathlib.Analysis.Calculus.ImplicitContDiff` (distance 0.276)
3. [medium/medium] new typeclass-related declaration needs explicit design scrutiny
   location: `Mathlib/Analysis/Calculus/ImplicitContDiff.lean:105`
   slot: `typeclass_instance_design`
   rule ids: `CR-c862d589499e`
   rationale: The diff introduces a new typeclass-related declaration. Typeclass-design rules treat class and structure additions as high-scrutiny changes because they shape downstream inference and API organization.
   suggested action: Re-check whether this declaration belongs in the typeclass layer, whether its downstream inference behavior is intended, and whether the public API surface is the right one.

## Historical Comparison
- evaluation mode: llm
- historical threads: 15
- matched historical threads: 1
- partial-overlap threads: 0
- matched findings: 1
- partial-overlap findings: 0
- recall proxy: 0.067
- precision proxy: 0.333
- judge model: gpt-5.4
