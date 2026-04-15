# Reviewer Report: PR #4000

Title: [Merged by Bors] - fix: re-port Init/Algebra/Order
Author: eric-wieser
Mode: dataset
Deep Review Mode: heuristic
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
1. [high/high] new typeclass-related declaration needs explicit design scrutiny
   location: `Mathlib/Init/Algebra/Order.lean:184`
   slot: `typeclass_instance_design`
   evidence: `diff_only`
   rule ids: `CR-c862d589499e`
   rationale: The PR body explicitly mentions instance-related corrections, and the diff introduces a typeclass-level declaration. Typeclass-design rules treat these declarations as high-impact because they shape global inference behavior.
   suggested action: Re-check whether this declaration belongs in the typeclass layer, whether its downstream inference behavior is intended, and whether the public API surface is the right one.
2. [high/high] multiple new instance declarations in one file need joint design scrutiny
   location: `Mathlib/Init/Algebra/Order.lean:392`
   slot: `typeclass_instance_design`
   evidence: `diff_only`
   nearby lines: 392, 398, 404
   rule ids: `CR-c862d589499e`
   rationale: The patch adds 3 new `instance` declarations in `Mathlib/Init/Algebra/Order.lean` around lines 392, 398, 404. In Mathlib, batches of new instances are especially high-impact because they reshape global inference behavior across the whole local API surface, not just at one line. The same review signal appears on nearby added lines 392, 398, 404, so this is merged as one root-cause finding.
   suggested action: Review the instance surface in this file as one design change: confirm each instance is necessary, appropriately scoped, and not better expressed as lemmas or explicit local instances.
3. [high/high] multiple new instance declarations in one file need joint design scrutiny
   location: `Mathlib/Order/WithBot.lean:455`
   slot: `typeclass_instance_design`
   evidence: `diff_only`
   nearby lines: 455, 1217
   rule ids: `CR-c862d589499e`
   rationale: The patch adds 2 new `instance` declarations in `Mathlib/Order/WithBot.lean` around lines 455, 1217. In Mathlib, batches of new instances are especially high-impact because they reshape global inference behavior across the whole local API surface, not just at one line. The same review signal appears on nearby added lines 455, 1217, so this is merged as one root-cause finding.
   suggested action: Review the instance surface in this file as one design change: confirm each instance is necessary, appropriately scoped, and not better expressed as lemmas or explicit local instances.
4. [medium/high] proof rewrites are unfolding definitions instead of using stable API lemmas
   location: `Mathlib/Init/Algebra/Functions.lean:41`
   slot: `simp_rewrite_normal_form`
   evidence: `diff_only`
   rule ids: `CR-412b98f2bc51`
   rationale: The patch adds rewrite or simp code that unfolds definitions directly. Mathlib rewrite rules generally prefer existing API lemmas over `_def`-style unfolding because those proofs are more stable under refactors.
   suggested action: Look for an existing lemma expressing the intended behavior and rewrite through that API instead of unfolding the definition directly.
5. [medium/medium] there may already be an existing Mathlib API covering this new declaration
   location: `Mathlib/Init/Algebra/Order.lean:52`
   slot: `existing_api_reuse_search`
   evidence: `diff_plus_context`
   rule ids: `CR-6290d35309b6`
   rationale: leansearch returned close semantic matches for the new declaration context, with `le_rfl` in `Mathlib.Order.Defs.PartialOrder` as the nearest hit. Existing-API rules require re-checking reuse before keeping a new theorem or definition surface.
   suggested action: Inspect `le_rfl` and nearby declarations before keeping the new declaration; if the existing API already covers the use case, reuse or align with it instead.
  semantic support: leansearch semantic matches for 'le refl': le_rfl, LibraryNote.foundational_algebra_order_theory, instIsPartialOrderLe
  nearby API: `le_rfl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.253)
  nearby API: `LibraryNote.foundational_algebra_order_theory` in `Mathlib.Data.Nat.Init` (distance 0.255)
6. [medium/medium] modified hunk still carries porting-note comments that may now be stale
   location: `Mathlib/Init/Algebra/Order.lean:140`
   slot: `compat_meta`
   evidence: `diff_only`
   nearby lines: 140, 337, 419
   rule ids: `CR-625497ae5f88`
   rationale: The PR looks like a large porting or cleanup update, and `Mathlib/Init/Algebra/Order.lean` still has nearby maintenance comments inside modified hunks: -- porting note: new | /- TODO: instances of classes that haven't been defined. | -- porting note: new. In Mathlib, these comments are often transitional scaffolding; once nearby code is rewritten, they frequently need removal, tightening, or confirmation that they remain accurate. The same review signal appears on nearby added lines 140, 337, 419, so this is merged as one root-cause finding.
   suggested action: Re-check the nearby porting or maintenance comments in this hunk. Remove stale notes, or rewrite them so they only keep information that is still genuinely useful after the current change.
7. [medium/medium] modified hunk still carries porting-note comments that may now be stale
   location: `Mathlib/Order/WithBot.lean:454`
   slot: `compat_meta`
   evidence: `diff_only`
   nearby lines: 454, 1216
   rule ids: `CR-625497ae5f88`
   rationale: The PR looks like a large porting or cleanup update, and `Mathlib/Order/WithBot.lean` still has nearby maintenance comments inside modified hunks: -- porting note: added, previously this was found via unfolding `WithBot` | -- porting note: added, previously this was found via unfolding `WithTop`. In Mathlib, these comments are often transitional scaffolding; once nearby code is rewritten, they frequently need removal, tightening, or confirmation that they remain accurate. The same review signal appears on nearby added lines 454, 1216, so this is merged as one root-cause finding.
   suggested action: Re-check the nearby porting or maintenance comments in this hunk. Remove stale notes, or rewrite them so they only keep information that is still genuinely useful after the current change.
