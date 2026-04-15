# Reviewer Report: PR #4000

Title: [Merged by Bors] - fix: re-port Init/Algebra/Order
Author: eric-wieser
Mode: dataset
Files changed: 3
Findings: 7

## Routed Slots
- `proof_work`: deep (score 6)
  reasons: always-on skim; default skim slot; proof-bearing declarations changed
- `existing_api_reuse_search`: deep (score 5)
  reasons: always-on skim; new or changed declaration headers; new definitions may overlap with existing API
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
- `performance_transparency`: skim (score 3)
  reasons: always-on skim; instance/class changes may affect inference cost; new definitions or abbreviations added
- `surface_style`: skim (score 2)
  reasons: always-on skim; default skim slot
- `abstraction_ownership_source_core_bridge`: skim (score 1)
  reasons: always-on skim

## Findings
1. [high/high] new instance or typeclass-related declaration needs explicit design scrutiny
   location: `Mathlib/Init/Algebra/Order.lean:184`
   slot: `typeclass_instance_design`
   rule ids: `CR-c862d589499e`
   rationale: The PR body explicitly mentions instance-related corrections, and the diff introduces typeclass or instance declarations. Typeclass-design rules treat new instances as high-impact changes because they affect global inference behavior.
   suggested action: Re-check whether this really needs to be an instance, whether the inference behavior is intended, and whether an explicit lemma or local instance would be safer.
2. [high/high] new instance declaration needs explicit design scrutiny
   location: `Mathlib/Init/Algebra/Order.lean:392`
   slot: `typeclass_instance_design`
   rule ids: `CR-c862d589499e`
   rationale: The patch adds a new `instance` declaration. In Mathlib, instance additions are high-impact because they affect global typeclass inference and can change behavior far from the local file.
   suggested action: Re-check whether this should really be an instance, whether the inferred scope is intended, and whether a named theorem or explicit local instance would be safer.
3. [high/high] new instance declaration needs explicit design scrutiny
   location: `Mathlib/Init/Algebra/Order.lean:398`
   slot: `typeclass_instance_design`
   rule ids: `CR-c862d589499e`
   rationale: The patch adds a new `instance` declaration. In Mathlib, instance additions are high-impact because they affect global typeclass inference and can change behavior far from the local file.
   suggested action: Re-check whether this should really be an instance, whether the inferred scope is intended, and whether a named theorem or explicit local instance would be safer.
4. [high/high] new instance declaration needs explicit design scrutiny
   location: `Mathlib/Init/Algebra/Order.lean:404`
   slot: `typeclass_instance_design`
   rule ids: `CR-c862d589499e`
   rationale: The patch adds a new `instance` declaration. In Mathlib, instance additions are high-impact because they affect global typeclass inference and can change behavior far from the local file.
   suggested action: Re-check whether this should really be an instance, whether the inferred scope is intended, and whether a named theorem or explicit local instance would be safer.
5. [high/high] new instance declaration needs explicit design scrutiny
   location: `Mathlib/Order/WithBot.lean:455`
   slot: `typeclass_instance_design`
   rule ids: `CR-c862d589499e`
   rationale: The patch adds a new `instance` declaration. In Mathlib, instance additions are high-impact because they affect global typeclass inference and can change behavior far from the local file.
   suggested action: Re-check whether this should really be an instance, whether the inferred scope is intended, and whether a named theorem or explicit local instance would be safer.
6. [high/high] new instance declaration needs explicit design scrutiny
   location: `Mathlib/Order/WithBot.lean:1217`
   slot: `typeclass_instance_design`
   rule ids: `CR-c862d589499e`
   rationale: The patch adds a new `instance` declaration. In Mathlib, instance additions are high-impact because they affect global typeclass inference and can change behavior far from the local file.
   suggested action: Re-check whether this should really be an instance, whether the inferred scope is intended, and whether a named theorem or explicit local instance would be safer.
7. [medium/high] proof rewrites are unfolding definitions instead of using stable API lemmas
   location: `Mathlib/Init/Algebra/Functions.lean:41`
   slot: `simp_rewrite_normal_form`
   rule ids: `CR-412b98f2bc51`
   rationale: The patch adds rewrite or simp code that unfolds definitions directly. Mathlib rewrite rules generally prefer existing API lemmas over `_def`-style unfolding because those proofs are more stable under refactors.
   suggested action: Look for an existing lemma expressing the intended behavior and rewrite through that API instead of unfolding the definition directly.

## Historical Comparison
- evaluation mode: llm
- historical threads: 1
- matched historical threads: 0
- partial-overlap threads: 0
- matched findings: 0
- partial-overlap findings: 0
- recall proxy: 0.0
- precision proxy: 0.0
- judge model: gpt-5.4
