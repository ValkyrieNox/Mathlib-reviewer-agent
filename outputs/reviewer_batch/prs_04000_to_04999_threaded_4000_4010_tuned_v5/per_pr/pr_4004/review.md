# Reviewer Report: PR #4004

Title: [Merged by Bors] - feat: port RingTheory.TensorProduct 
Author: kbuzzard
Mode: dataset
Files changed: 2
Findings: 5

## Routed Slots
- `proof_work`: deep (score 6)
  reasons: always-on skim; default skim slot; proof-bearing declarations changed
- `existing_api_reuse_search`: deep (score 5)
  reasons: always-on skim; new or changed declaration headers; new definitions may overlap with existing API
- `performance_transparency`: deep (score 5)
  reasons: always-on skim; instance/class changes may affect inference cost; new definitions or abbreviations added
- `compat_meta`: deep (score 4)
  reasons: always-on skim; default skim slot; porting or alignment markers found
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
- `surface_style`: skim (score 2)
  reasons: always-on skim; default skim slot
- `abstraction_ownership_source_core_bridge`: skim (score 1)
  reasons: always-on skim

## Findings
1. [medium/high] added line exceeds the Mathlib line-width budget
   location: `Mathlib/RingTheory/TensorProduct.lean:83`
   slot: `surface_style`
   rule ids: `CR-71d95916ab2a`
   rationale: The patch introduces a long line. Surface-style rules in Mathlib strongly prefer keeping new code within the standard line-width budget for readability and stable formatting.
   suggested action: Wrap the line or restructure the expression to keep the new code within the usual Mathlib width.
2. [medium/high] multiple new instance declarations in one file need joint design scrutiny
   location: `Mathlib/RingTheory/TensorProduct.lean:432`
   slot: `typeclass_instance_design`
   nearby lines: 432, 434, 437, 439, 491, 518, ...
   rule ids: `CR-c862d589499e`
   rationale: The patch adds 10 new `instance` declarations in `Mathlib/RingTheory/TensorProduct.lean` around lines 432, 434, 437, 439, 491, 518, .... In Mathlib, batches of new instances are especially high-impact because they reshape global inference behavior across the whole local API surface, not just at one line. The same review signal appears on nearby added lines 432, 434, 437, 439, 491, 518, ..., so this is merged as one root-cause finding.
   suggested action: Review the instance surface in this file as one design change: confirm each instance is necessary, appropriately scoped, and not better expressed as lemmas or explicit local instances.
3. [medium/high] proof rewrites are unfolding definitions instead of using stable API lemmas
   location: `Mathlib/RingTheory/TensorProduct.lean:475`
   slot: `simp_rewrite_normal_form`
   rule ids: `CR-412b98f2bc51`
   rationale: The patch adds rewrite or simp code that unfolds definitions directly. Mathlib rewrite rules generally prefer existing API lemmas over `_def`-style unfolding because those proofs are more stable under refactors.
   suggested action: Look for an existing lemma expressing the intended behavior and rewrite through that API instead of unfolding the definition directly.
4. [medium/high] new reducibility marker changes transparency behavior
   location: `Mathlib/RingTheory/TensorProduct.lean:621`
   slot: `performance_transparency`
   rule ids: `CR-24f1ba2ded52`
   rationale: The patch changes a transparency or performance-control marker. These changes are review-sensitive in Mathlib because they can alter reduction behavior, proof search cost, and long-term maintainability.
   suggested action: Check whether the transparency/performance marker is necessary, whether a more local proof change would suffice, and whether the new setting could have wider inference or reduction costs.
5. [medium/medium] new use of `_root_` needs canonical-home justification
   location: `Mathlib/RingTheory/TensorProduct.lean:499`
   slot: `file_import_namespace_home`
   rule ids: `CR-774845428ddd`
   rationale: The patch introduces `_root_`, which often indicates namespace or ownership pressure. File/home rules expect this to be unusual and justified.
   suggested action: Prefer the canonical namespace or declaration home unless `_root_` is genuinely necessary.

## Historical Comparison
- evaluation mode: heuristic
- historical threads: 3
- matched historical threads: 1
- partial-overlap threads: 0
- matched findings: 1
- partial-overlap findings: 0
- recall proxy: 0.333
- precision proxy: 0.2
