# Reviewer Report: PR #32210

Title: feat: iteratedFDeriv as a linear map on test functions
Author: ADedecker
Mode: dataset
Deep Review Mode: hybrid
Files changed: 2
Findings: 6

## Routed Slots
- `proof_work`: deep (score 6)
  reasons: always-on skim; default skim slot; proof-bearing declarations changed
- `existing_api_reuse_search`: deep (score 5)
  reasons: always-on skim; new or changed declaration headers; new definitions may overlap with existing API
- `compat_meta`: deep (score 4)
  reasons: always-on skim; default skim slot; porting or alignment markers found
- `documentation`: deep (score 4)
  reasons: always-on skim; default skim slot; new or changed declaration headers
- `generalization_hypothesis_strength`: deep (score 3)
  reasons: always-on skim; theorem or lemma statement changes
- `naming`: deep (score 3)
  reasons: always-on skim; new or changed declaration headers
- `public_api_shape`: deep (score 3)
  reasons: always-on skim; new or changed declaration headers
- `simp_rewrite_normal_form`: deep (score 3)
  reasons: always-on skim; rewrite or simp markers found
- `performance_transparency`: skim (score 2)
  reasons: always-on skim; new definitions or abbreviations added
- `surface_style`: skim (score 2)
  reasons: always-on skim; default skim slot
- `abstraction_ownership_source_core_bridge`: skim (score 1)
  reasons: always-on skim
- `file_import_namespace_home`: skim (score 1)
  reasons: always-on skim
- `typeclass_instance_design`: skim (score 1)
  reasons: always-on skim

## Findings
1. [high/high] Keep the short `iteratedFDerivLM` name for the smooth `ð_K` API, not the order-truncated `n,k` variant
   location: `Mathlib/Analysis/Distribution/ContDiffMapSupportedIn.lean:333`
   slot: `public_api_shape`
   evidence: `llm_rule_grounded`
   nearby lines: 333, 363, 372, 403
   rule ids: `CR-93eecdc7c345`
   rationale: This hunk renames `iteratedFDerivWithOrderLM` to `iteratedFDerivLM` for the finite-order construction `ð^n_K(E,F) ââ[ð] ð^k_K(E, E [Ãi]âL[â] F)`. But the support evidence shows `ContDiffMapSupportedIn.iteratedFDerivLM` is already the established smooth `ð_K` entry point, and the PR description also treats the `[WithOrder]` and smooth APIs as distinct companions. Shortening the more specialized/truncated API to the canonical name makes the public surface less clear and removes the ergonomic distinction that the old `WithOrder` suffix provided. The same review signal appears on nearby added lines 333, 363, 372, 403, so this is merged as one root-cause finding.
   suggested action: Restore an order-explicit public name for the `n,k` version (for example `iteratedFDerivWithOrderLM`) and keep `iteratedFDerivLM` for the smooth/top-order operator; if you want a shared implementation, hide that behind private/internal definitions rather than changing the public owner name.
  semantic support: leansearch semantic matches for 'noncomputable def iteratedFDerivLM (i : ℕ) :': ContDiffMapSupportedIn.iteratedFDerivLM, ContDiffMapSupportedIn.iteratedFDerivWithOrderLM, ContDiffMapSupportedIn.iteratedFDerivLM_apply
  nearby API: `ContDiffMapSupportedIn.iteratedFDerivLM` in `Mathlib.Analysis.Distribution.ContDiffMapSupportedIn` (distance 0.187)
  nearby API: `ContDiffMapSupportedIn.iteratedFDerivWithOrderLM` in `Mathlib.Analysis.Distribution.ContDiffMapSupportedIn` (distance 0.198)
  semantic support: leansearch semantic matches for 'iterated F Deriv L M': ContDiff.continuous_iteratedDeriv, ContDiff.differentiable_iteratedDeriv', ContDiffMapSupportedIn.mk.noConfusion
  nearby API: `ContDiff.continuous_iteratedDeriv` in `Mathlib.Analysis.Calculus.IteratedDeriv.Defs` (distance 0.306)
  nearby API: `ContDiff.differentiable_iteratedDeriv'` in `Mathlib.Analysis.Calculus.IteratedDeriv.Defs` (distance 0.303)
2. [medium/high] Do not repurpose `iteratedFDerivLM` for the finite-order map; the existing API already distinguishes this from `iteratedFDerivWithOrderLM`
   location: `Mathlib/Analysis/Distribution/ContDiffMapSupportedIn.lean:333`
   slot: `existing_api_reuse_search`
   evidence: `llm_rule_grounded`
   nearby lines: 333, 363, 372, 403
   rule ids: `CR-6290d35309b6`
   rationale: This hunk renames the existing finite-order construction `ContDiffMapSupportedIn.iteratedFDerivWithOrderLM` to `iteratedFDerivLM`. But `ContDiffMapSupportedIn.iteratedFDerivLM` is already the established smooth-case API in Mathlib, so reusing that name for a different signature is API churn rather than reuse. Please keep the finite-order declaration under `iteratedFDerivWithOrderLM` and preserve the existing smooth-case `iteratedFDerivLM` name. The same review signal appears on nearby added lines 333, 363, 372, 403, so this is merged as one root-cause finding.
   suggested action: Restore the finite-order definition under the existing name `iteratedFDerivWithOrderLM`; if you want the shorter name for new code, add it only as a compatibility alias/deprecation path instead of replacing the canonical existing declaration.
  semantic support: leansearch semantic matches for 'noncomputable def iteratedFDerivLM (i : ℕ) :': ContDiffMapSupportedIn.iteratedFDerivLM, ContDiffMapSupportedIn.iteratedFDerivWithOrderLM, ContDiffMapSupportedIn.iteratedFDerivLM_apply
  nearby API: `ContDiffMapSupportedIn.iteratedFDerivLM` in `Mathlib.Analysis.Distribution.ContDiffMapSupportedIn` (distance 0.187)
  nearby API: `ContDiffMapSupportedIn.iteratedFDerivWithOrderLM` in `Mathlib.Analysis.Distribution.ContDiffMapSupportedIn` (distance 0.198)
  semantic support: leansearch semantic matches for 'iterated F Deriv L M': ContDiffMapSupportedIn.iteratedFDerivLM, ContDiffMapSupportedIn.iteratedFDerivWithOrderLM, ContDiffMapSupportedIn.iteratedFDerivLM_apply
  nearby API: `ContDiffMapSupportedIn.iteratedFDerivLM` in `Mathlib.Analysis.Distribution.ContDiffMapSupportedIn` (distance 0.213)
  nearby API: `ContDiffMapSupportedIn.iteratedFDerivWithOrderLM` in `Mathlib.Analysis.Distribution.ContDiffMapSupportedIn` (distance 0.233)
3. [medium/high] The renamed `*_apply` lemmas should be aliases of the existing `iteratedFDerivWithOrderLM_*` API, not replacements
   location: `Mathlib/Analysis/Distribution/ContDiffMapSupportedIn.lean:363`
   slot: `existing_api_reuse_search`
   evidence: `llm_rule_grounded`
   nearby lines: 333, 363, 372, 403
   rule ids: `CR-b41226e10594`, `CR-cb9cbbed66b2`
   rationale: `iteratedFDerivLM_apply`, `iteratedFDerivLM_apply_of_le`, and `iteratedFDerivLM_apply_of_gt` are just the old `iteratedFDerivWithOrderLM_*` lemmas with renamed heads and essentially identical proofs. Replacing the old names loses an already reusable API for no new mathematical content. If shorter names are desired, expose them via `alias` (or keep both during deprecation) rather than deleting and reproving equivalent lemmas. The same review signal appears on nearby added lines 333, 363, 372, 403, so this is merged as one root-cause finding.
   suggested action: Keep the existing `iteratedFDerivWithOrderLM_apply`, `_of_le`, and `_of_gt` lemmas, and define any new shorter names via `alias`/compatibility wrappers instead of replacing the old theorems.
  semantic support: leansearch semantic matches for 'noncomputable def iteratedFDerivLM (i : ℕ) :': ContDiffMapSupportedIn.iteratedFDerivLM, ContDiffMapSupportedIn.iteratedFDerivWithOrderLM, ContDiffMapSupportedIn.iteratedFDerivLM_apply
  nearby API: `ContDiffMapSupportedIn.iteratedFDerivLM` in `Mathlib.Analysis.Distribution.ContDiffMapSupportedIn` (distance 0.187)
  nearby API: `ContDiffMapSupportedIn.iteratedFDerivWithOrderLM` in `Mathlib.Analysis.Distribution.ContDiffMapSupportedIn` (distance 0.198)
  semantic support: leansearch semantic matches for 'iterated F Deriv L M': ContDiffMapSupportedIn.iteratedFDerivLM, ContDiffMapSupportedIn.iteratedFDerivWithOrderLM, ContDiffMapSupportedIn.iteratedFDerivLM_apply
  nearby API: `ContDiffMapSupportedIn.iteratedFDerivLM` in `Mathlib.Analysis.Distribution.ContDiffMapSupportedIn` (distance 0.213)
  nearby API: `ContDiffMapSupportedIn.iteratedFDerivWithOrderLM` in `Mathlib.Analysis.Distribution.ContDiffMapSupportedIn` (distance 0.233)
4. [medium/high] `iteratedFDerivLM_apply_of_gt` should use a genuine strict-inequality hypothesis, not `Â¬ (k + i â¤ n)`
   location: `Mathlib/Analysis/Distribution/ContDiffMapSupportedIn.lean:372`
   slot: `public_api_shape`
   evidence: `llm_rule_grounded`
   nearby lines: 333, 363, 372, 403
   rule ids: `CR-93eecdc7c345`
   policy ids: `CR-c316b77b7012`
   rationale: The public lemma is named `_of_gt`, but its assumption is the negated branch condition `Â¬ (k + i â¤ n)`. That leaks the implementation shape of the `if` in `iteratedFDerivLM_apply` instead of exposing the natural mathematical statement, and the name no longer matches the actual hypothesis form. For user-facing API, the strict inequality `n < k + i` is the canonical condition; any conversion from `Â¬ â¤` should stay proof-local. The same review signal appears on nearby added lines 333, 363, 372, 403, so this is merged as one root-cause finding.
   suggested action: Replace this public companion with a lemma stated using a strict inequality hypothesis, e.g. `iteratedFDerivLM_apply_of_lt ... (h : n < k + i)`, and either drop the `Â¬ â¤` version or keep it private/internal if it is only useful for unfolding the definition.
  semantic support: leansearch semantic matches for 'noncomputable def iteratedFDerivLM (i : ℕ) :': ContDiffMapSupportedIn.iteratedFDerivLM, ContDiffMapSupportedIn.iteratedFDerivWithOrderLM, ContDiffMapSupportedIn.iteratedFDerivLM_apply
  nearby API: `ContDiffMapSupportedIn.iteratedFDerivLM` in `Mathlib.Analysis.Distribution.ContDiffMapSupportedIn` (distance 0.187)
  nearby API: `ContDiffMapSupportedIn.iteratedFDerivWithOrderLM` in `Mathlib.Analysis.Distribution.ContDiffMapSupportedIn` (distance 0.198)
  semantic support: leansearch semantic matches for 'iterated F Deriv L M': ContDiff.continuous_iteratedDeriv, ContDiff.differentiable_iteratedDeriv', ContDiffMapSupportedIn.mk.noConfusion
  nearby API: `ContDiff.continuous_iteratedDeriv` in `Mathlib.Analysis.Calculus.IteratedDeriv.Defs` (distance 0.306)
  nearby API: `ContDiff.differentiable_iteratedDeriv'` in `Mathlib.Analysis.Calculus.IteratedDeriv.Defs` (distance 0.303)
5. [medium/medium] port-style PR is missing explicit alignment or porting markers
   location: `Mathlib/Analysis/Distribution/ContDiffMapSupportedIn.lean`
   slot: `compat_meta`
   evidence: `diff_only`
   rule ids: `CR-625497ae5f88`
   rationale: The PR metadata looks like a porting or compatibility change, but the diff does not contain `#align` lines or porting-note markers. Compatibility rules expect those transitions to be made explicit when they are relevant.
   suggested action: Check whether this port or compatibility change should include `#align` directives or a local porting note to make the migration explicit.
6. [low/high] Top-only `structureMap*_top_apply` lemmas are over-specialized duplicates of the generic `_apply` lemmas
   location: `Mathlib/Analysis/Distribution/ContDiffMapSupportedIn.lean:403`
   slot: `generalization_hypothesis_strength`
   evidence: `llm_rule_grounded`
   nearby lines: 363, 372, 403, 465
   rule ids: `CR-51e289995cf0`
   rationale: `structureMapLM_apply` and `structureMapCLM_apply` already state the natural-strength formula for arbitrary `n : ââ`, and the `n = â¤` case is just an immediate `simp` specialization of those lemmas. Adding separate `structureMapLM_top_apply` / `structureMapCLM_top_apply` declarations introduces extra top-only API surface without increasing generality. Per the usual mathlib preference against standalone one-off helper lemmas, these look unnecessarily specialized. The same review signal appears on nearby added lines 363, 372, 403, 465, so this is merged as one root-cause finding.
   suggested action: Prefer to keep only the generic `_apply` lemmas and derive the `â¤` case by `simpa` when needed; if the top case is required purely for rewriting, consider relying on the existing `[simp]` behavior of the generic lemma instead of separate top-only declarations.
  semantic support: leansearch semantic matches for 'lemma iteratedFDerivLM_apply {i : ℕ} (f : 𝓓^{n}_{K}(E, F)) :': ContDiffMapSupportedIn.iteratedFDerivLM, ContDiffMapSupportedIn.iteratedFDerivLM_apply, ContDiffMapSupportedIn.iteratedFDerivWithOrderLM
  nearby API: `ContDiffMapSupportedIn.iteratedFDerivLM` in `Mathlib.Analysis.Distribution.ContDiffMapSupportedIn` (distance 0.176)
  nearby API: `ContDiffMapSupportedIn.iteratedFDerivLM_apply` in `Mathlib.Analysis.Distribution.ContDiffMapSupportedIn` (distance 0.179)
  semantic support: leansearch semantic matches for 'iterated F Deriv L M apply': ContDiffMapSupportedIn.iteratedFDerivLM_apply, ContDiffMapSupportedIn.iteratedFDerivWithOrderLM_apply, ContDiffMapSupportedIn.iteratedFDerivWithOrderLM
  nearby API: `ContDiffMapSupportedIn.iteratedFDerivLM_apply` in `Mathlib.Analysis.Distribution.ContDiffMapSupportedIn` (distance 0.229)
  nearby API: `ContDiffMapSupportedIn.iteratedFDerivWithOrderLM_apply` in `Mathlib.Analysis.Distribution.ContDiffMapSupportedIn` (distance 0.272)

## Historical Comparison
- evaluation mode: llm
- historical threads: 2
- matched historical threads: 0
- partial-overlap threads: 0
- matched findings: 0
- partial-overlap findings: 0
- recall proxy: 0.0
- precision proxy: 0.0
- judge model: gpt-5.4
