# Reviewer Report: PR #4009

Title: update reenableeta
Author: gebner
Mode: dataset
Files changed: 649
Findings: 12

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
1. [medium/high] semicolon-heavy proof line makes the local proof structure harder to review
   location: `Mathlib/Algebra/Algebra/Subalgebra/Basic.lean:1192`
   slot: `proof_work`
   rule ids: `CR-1ca0a68e1c5f`
   rationale: The diff adds a tactic line with multiple semicolon chains. Proof-structure rules in Mathlib prefer clearer local structure over dense semicolon chaining when the proof is no longer trivial.
   suggested action: Split the proof into smaller steps using `have`, `refine`, or line breaks so the local control flow is easier to read.
2. [medium/high] multiple new instance declarations in one file need joint design scrutiny
   location: `Mathlib/Algebra/Category/GroupCat/Basic.lean:57`
   slot: `typeclass_instance_design`
   nearby lines: 57, 61, 65, 108, 116, 152, ...
   rule ids: `CR-c862d589499e`
   rationale: The patch adds 13 new `instance` declarations in `Mathlib/Algebra/Category/GroupCat/Basic.lean` around lines 57, 61, 65, 108, 116, 152, .... In Mathlib, batches of new instances are especially high-impact because they reshape global inference behavior across the whole local API surface, not just at one line. The same review signal appears on nearby added lines 57, 61, 65, 108, 116, 152, ..., so this is merged as one root-cause finding.
   suggested action: Review the instance surface in this file as one design change: confirm each instance is necessary, appropriately scoped, and not better expressed as lemmas or explicit local instances.
3. [medium/high] multiple new instance declarations in one file need joint design scrutiny
   location: `Mathlib/Algebra/Category/GroupCat/EpiMono.lean:75`
   slot: `typeclass_instance_design`
   nearby lines: 75, 121, 173, 390, 396, 442, ...
   rule ids: `CR-c862d589499e`
   rationale: The patch adds 8 new `instance` declarations in `Mathlib/Algebra/Category/GroupCat/EpiMono.lean` around lines 75, 121, 173, 390, 396, 442, .... In Mathlib, batches of new instances are especially high-impact because they reshape global inference behavior across the whole local API surface, not just at one line. The same review signal appears on nearby added lines 75, 121, 173, 390, 396, 442, ..., so this is merged as one root-cause finding.
   suggested action: Review the instance surface in this file as one design change: confirm each instance is necessary, appropriately scoped, and not better expressed as lemmas or explicit local instances.
4. [medium/high] new reducibility marker changes transparency behavior
   location: `Mathlib/Algebra/Category/GroupCat/EpiMono.lean:126`
   slot: `performance_transparency`
   rule ids: `CR-7591d8e4c5b8`
   rationale: The patch changes a transparency or performance-control marker. These changes are review-sensitive in Mathlib because they can alter reduction behavior, proof search cost, and long-term maintainability.
   suggested action: Check whether the transparency/performance marker is necessary, whether a more local proof change would suffice, and whether the new setting could have wider inference or reduction costs.
5. [medium/high] added line exceeds the Mathlib line-width budget
   location: `Mathlib/Algebra/Category/GroupCat/EpiMono.lean:156`
   slot: `surface_style`
   rule ids: `CR-42b585f847df`
   rationale: The patch introduces a long line. Surface-style rules in Mathlib strongly prefer keeping new code within the standard line-width budget for readability and stable formatting.
   suggested action: Wrap the line or restructure the expression to keep the new code within the usual Mathlib width.
6. [medium/high] added line exceeds the Mathlib line-width budget
   location: `Mathlib/Algebra/Category/GroupCat/Injective.lean:72`
   slot: `surface_style`
   rule ids: `CR-42b585f847df`
   rationale: The patch introduces a long line. Surface-style rules in Mathlib strongly prefer keeping new code within the standard line-width budget for readability and stable formatting.
   suggested action: Wrap the line or restructure the expression to keep the new code within the usual Mathlib width.
7. [medium/high] new instance declaration needs explicit design scrutiny
   location: `Mathlib/Algebra/Category/GroupCat/Injective.lean:112`
   slot: `typeclass_instance_design`
   rule ids: `CR-c862d589499e`
   rationale: The patch adds a new `instance` declaration. In Mathlib, instance additions are high-impact because they affect global typeclass inference and can change behavior far from the local file.
   suggested action: Re-check whether this should really be an instance, whether the inferred scope is intended, and whether a named theorem or explicit local instance would be safer.
8. [medium/high] multiple new instance declarations in one file need joint design scrutiny
   location: `Mathlib/Algebra/Category/MonCat/Basic.lean:77`
   slot: `typeclass_instance_design`
   nearby lines: 77, 81, 85, 149, 179, 183, ...
   rule ids: `CR-c862d589499e`
   rationale: The patch adds 7 new `instance` declarations in `Mathlib/Algebra/Category/MonCat/Basic.lean` around lines 77, 81, 85, 149, 179, 183, .... In Mathlib, batches of new instances are especially high-impact because they reshape global inference behavior across the whole local API surface, not just at one line. The same review signal appears on nearby added lines 77, 81, 85, 149, 179, 183, ..., so this is merged as one root-cause finding.
   suggested action: Review the instance surface in this file as one design change: confirm each instance is necessary, appropriately scoped, and not better expressed as lemmas or explicit local instances.
9. [medium/high] multiple new instance declarations in one file need joint design scrutiny
   location: `Mathlib/Algebra/Category/Ring/Basic.lean:47`
   slot: `typeclass_instance_design`
   nearby lines: 47, 59, 63, 66, 69, 96, ...
   rule ids: `CR-c862d589499e`
   rationale: The patch adds 38 new `instance` declarations in `Mathlib/Algebra/Category/Ring/Basic.lean` around lines 47, 59, 63, 66, 69, 96, .... In Mathlib, batches of new instances are especially high-impact because they reshape global inference behavior across the whole local API surface, not just at one line. The same review signal appears on nearby added lines 47, 59, 63, 66, 69, 96, ..., so this is merged as one root-cause finding.
   suggested action: Review the instance surface in this file as one design change: confirm each instance is necessary, appropriately scoped, and not better expressed as lemmas or explicit local instances.
10. [medium/high] added line exceeds the Mathlib line-width budget
   location: `Mathlib/Algebra/Category/Ring/Basic.lean:453`
   slot: `surface_style`
   rule ids: `CR-42b585f847df`
   rationale: The patch introduces a long line. Surface-style rules in Mathlib strongly prefer keeping new code within the standard line-width budget for readability and stable formatting.
   suggested action: Wrap the line or restructure the expression to keep the new code within the usual Mathlib width.
11. [medium/high] added line exceeds the Mathlib line-width budget
   location: `Mathlib/Algebra/ContinuedFractions/Computation/CorrectnessTerminating.lean:6`
   slot: `surface_style`
   rule ids: `CR-42b585f847df`
   rationale: The patch introduces a long line. Surface-style rules in Mathlib strongly prefer keeping new code within the standard line-width budget for readability and stable formatting.
   suggested action: Wrap the line or restructure the expression to keep the new code within the usual Mathlib width.
12. [medium/high] proof rewrites are unfolding definitions instead of using stable API lemmas
   location: `Mathlib/Algebra/ContinuedFractions/Computation/CorrectnessTerminating.lean:206`
   slot: `simp_rewrite_normal_form`
   rule ids: `CR-412b98f2bc51`
   rationale: The patch adds rewrite or simp code that unfolds definitions directly. Mathlib rewrite rules generally prefer existing API lemmas over `_def`-style unfolding because those proofs are more stable under refactors.
   suggested action: Look for an existing lemma expressing the intended behavior and rewrite through that API instead of unfolding the definition directly.

## Historical Comparison
- evaluation mode: heuristic
- historical threads: 14
- matched historical threads: 0
- partial-overlap threads: 0
- matched findings: 0
- partial-overlap findings: 0
- recall proxy: 0.0
- precision proxy: 0.0
