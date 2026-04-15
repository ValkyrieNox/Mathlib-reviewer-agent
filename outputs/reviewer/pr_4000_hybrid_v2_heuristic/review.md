# Reviewer Report: PR #4000

Title: [Merged by Bors] - fix: re-port Init/Algebra/Order
Author: eric-wieser
Mode: dataset
Deep Review Mode: hybrid
Files changed: 3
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
1. [high/high] Do not make the derived `<`-order views from `LinearOrder` global instances
   location: `Mathlib/Init/Algebra/Order.lean:398`
   slot: `typeclass_instance_design`
   evidence: `llm_rule_grounded`
   rule ids: `CR-1cbc250258b3`
   rationale: `isStrictWeakOrder_of_linearOrder` (line 398) and `isStrictTotalOrder_of_linearOrder` (line 404) are not hierarchy-parent instances; they are derived unbundled properties of `(Â· < Â·)` obtainable from `[LinearOrder Î±]`. Adding them as global instances in `Init/Algebra/Order` changes instance search for every linear order and creates new overlapping search paths for relation-property classes. The diff itself already flags this with `TODO(Leo): decide whether we should keep this instance or not`, which is strong evidence these should not be merged as unconditional global instances yet.
   suggested action: Demote these two declarations to named theorems/defs, or make them local instances only at the call sites that actually need typeclass synthesis. If you keep them as instances, the PR should justify that they are intended canonical global inference endpoints and remove the in-code TODO.
  semantic support: leansearch semantic matches for 'class PartialOrder (α : Type u) extends Preorder α': PartialOrder, IsPartialOrder.toIsPreorder, IsPartialOrder.mk
  nearby API: `PartialOrder` in `Mathlib.Order.Defs.PartialOrder` (distance 0.209)
  nearby API: `IsPartialOrder.toIsPreorder` in `Mathlib.Order.Defs.Unbundled` (distance 0.220)
  semantic support: leansearch semantic matches for 'Partial Order': IsPartialOrder, PartialOrder, PartialOrder.mk
  nearby API: `IsPartialOrder` in `Mathlib.Order.Defs.Unbundled` (distance 0.275)
  nearby API: `PartialOrder` in `Mathlib.Order.Defs.PartialOrder` (distance 0.240)
2. [medium/high] Replace the vague `-- porting note: new` comment with a real porting note or remove it
   location: `Mathlib/Init/Algebra/Order.lean:140`
   slot: `compat_meta`
   evidence: `llm_rule_grounded`
   rule ids: `CR-9d6d05d8e062`
   rationale: The added comment `-- porting note: new` is a port-maintenance marker, but it is both nonstandard and too vague to be useful: it does not explain what differs from the Lean 3 source or why the three `Trans` instances must now be declared explicitly. The porting-note rule here is to use comments beginning exactly with `Porting note:` for intentional divergences, and to delete/update notes once they stop carrying real information.
   suggested action: Either remove this comment if the explicit `Trans` instances are now just the settled code, or replace it with a nearby `Porting note:` comment that explains the Lean 3 behavior and why these instances are explicit in Lean 4.
  semantic support: leansearch semantic matches for 'theorem le_refl : ∀ a : α, a ≤ a': le_refl, Preorder.le_refl, le_rfl
  nearby API: `le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.231)
  nearby API: `Preorder.le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.244)
  semantic support: leansearch semantic matches for 'le refl': instReflLe, instIsPreorderLe, instIsPartialOrderLe
  nearby API: `instReflLe` in `Mathlib.Order.RelClasses` (distance 0.271)
  nearby API: `instIsPreorderLe` in `Mathlib.Order.RelClasses` (distance 0.266)
3. [low/high] Use `le_rfl` or a direct reflexivity proof instead of adding `le_refl` to `simp`
   location: `Mathlib/Init/Algebra/Functions.lean:41`
   slot: `simp_rewrite_normal_form`
   evidence: `llm_rule_grounded`
   rule ids: `CR-29acd2a4371c`, `CR-412b98f2bc51`
   rationale: This branch now does `simp [max_def, if_pos h, le_refl]` after `le_refl` lost its `@[simp]` attribute in `Init/Algebra/Order`. That makes the proof depend on a noncanonical alias inside a local simp set, even though the post-rewrite goal is just reflexivity. In mathlib the stable normal form here is `le_rfl`, or a direct `simpa ... using (le_rfl : b â¤ b)`.
   suggested action: Change the `then` branch to avoid `le_refl` in the simp set, e.g. `simpa [max_def, if_pos h] using (le_rfl : b â¤ b)` (or `simp [max_def, if_pos h, le_rfl]`).
  semantic support: leansearch semantic matches for 'theorem le_refl : ∀ a : α, a ≤ a': le_refl, Preorder.le_refl, le_rfl
  nearby API: `le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.231)
  nearby API: `Preorder.le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.244)
  semantic support: leansearch semantic matches for 'le refl': LinearOrder.toPartialOrder, le_iff_lt_or_eq, Real.partialOrder
  nearby API: `LinearOrder.toPartialOrder` in `Mathlib.Order.Defs.LinearOrder` (distance 0.340)
  nearby API: `le_iff_lt_or_eq` in `Mathlib.Order.Defs.PartialOrder` (distance 0.337)
4. [low/high] Reorder the `Init` imports alphabetically in `Init/Algebra/Order`
   location: `Mathlib/Init/Algebra/Order.lean:12`
   slot: `file_import_namespace_home`
   evidence: `llm_rule_grounded`
   rule ids: `CR-774845428ddd`, `CR-a1dc5a5d548c`
   rationale: The new `import Mathlib.Init.Algebra.Classes` was inserted between `Mathlib.Init.Logic` and `Mathlib.Init.Data.Ordering.Basic`, so the visible import block is no longer alphabetized. The canonical import rules ask to keep imports alphabetical within each block, and this hunk is the concrete place where that ordering was disturbed.
   suggested action: Reorder the import block so the `Mathlib.Init.*` imports are alphabetized within their block, unless there is a specific dependency-order reason that should be preserved and documented.
  semantic support: leansearch semantic matches for 'theorem le_refl : ∀ a : α, a ≤ a': le_refl, Preorder.le_refl, le_rfl
  nearby API: `le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.231)
  nearby API: `Preorder.le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.244)
  semantic support: leansearch semantic matches for 'le refl': instReflLe, instIsPreorderLe, instIsPartialOrderLe
  nearby API: `instReflLe` in `Mathlib.Order.RelClasses` (distance 0.271)
  nearby API: `instIsPreorderLe` in `Mathlib.Order.RelClasses` (distance 0.266)
5. [low/high] Standardize the `WithBot` compatibility comment to `Porting note:`
   location: `Mathlib/Order/WithBot.lean:454`
   slot: `compat_meta`
   evidence: `llm_rule_grounded`
   rule ids: `CR-9d6d05d8e062`
   rationale: The comment `-- porting note: added, previously this was found via unfolding `WithBot`` documents an intentional port divergence in a modified hunk, but it does not use the standardized `Porting note:` prefix. Since these notes are intended as searchable maintenance markers for Lean 3/Lean 4 differences, the exact form matters, and obsolete notes should be removed rather than left as ad hoc comments.
   suggested action: Rewrite this as `Porting note: added explicitly because this was previously found via unfolding `WithBot`` (or remove it if the explicit instance no longer needs special explanation).
  semantic support: leansearch semantic matches for 'theorem le_refl : ∀ a : α, a ≤ a': le_refl, Preorder.le_refl, le_rfl
  nearby API: `le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.231)
  nearby API: `Preorder.le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.244)
  semantic support: leansearch semantic matches for 'le refl': instReflLe, instIsPreorderLe, instIsPartialOrderLe
  nearby API: `instReflLe` in `Mathlib.Order.RelClasses` (distance 0.271)
  nearby API: `instIsPreorderLe` in `Mathlib.Order.RelClasses` (distance 0.266)
6. [low/medium] Use an `alias` for the exact forward direction of `lt_iff_le_not_le`
   location: `Mathlib/Init/Algebra/Order.lean:70`
   slot: `existing_api_reuse_search`
   evidence: `llm_rule_grounded`
   rule ids: `CR-b41226e10594`, `CR-cb9cbbed66b2`
   rationale: `le_not_le_of_lt` is exactly the `.mp` projection of `lt_iff_le_not_le`; the diff shows its body is just `lt_iff_le_not_le.mp hab`. For this kind of reusable iff direction, Mathlib style prefers exposing the alternate name with `alias` so that `lt_iff_le_not_le` remains the single canonical proof rather than maintaining a separate theorem declaration with an equivalent body.
   suggested action: Replace the standalone declaration of `le_not_le_of_lt` with an `alias` from `lt_iff_le_not_le` for the forward direction, and keep only genuinely non-projection wrappers as separate theorems.
  semantic support: leansearch semantic matches for 'theorem le_refl : ∀ a : α, a ≤ a': le_refl, Preorder.le_refl, le_rfl
  nearby API: `le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.231)
  nearby API: `Preorder.le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.244)
  semantic support: leansearch semantic matches for 'le refl': instReflLe, instIsPreorderLe, instIsPartialOrderLe
  nearby API: `instReflLe` in `Mathlib.Order.RelClasses` (distance 0.271)
  nearby API: `instIsPreorderLe` in `Mathlib.Order.RelClasses` (distance 0.266)

## Historical Comparison
- evaluation mode: heuristic
- historical threads: 1
- matched historical threads: 1
- partial-overlap threads: 0
- matched findings: 1
- partial-overlap findings: 0
- recall proxy: 1.0
- precision proxy: 0.167
