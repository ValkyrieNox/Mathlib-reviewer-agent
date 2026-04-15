# Reviewer Report: PR #4000

Title: [Merged by Bors] - fix: re-port Init/Algebra/Order
Author: eric-wieser
Mode: dataset
Deep Review Mode: hybrid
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
1. [high/medium] Drop the redundant `IsStrictWeakOrder` instance for `<` on a linear order
   location: `Mathlib/Init/Algebra/Order.lean:398`
   slot: `typeclass_instance_design`
   evidence: `llm_rule_grounded`
   rule ids: `CR-1cbc250258b3`
   policy ids: `CR-e133ef3b88bb`
   rationale: This hunk adds both `isStrictWeakOrder_of_linearOrder` and the stronger `isStrictTotalOrder_of_linearOrder` immediately below, and the diff itself leaves a `TODO` asking whether these should be instances. Keeping the weaker one as a separate global instance adds an extra inference path for the same `<`-relation view on every `LinearOrder`; Mathlib normally relies on superclass projection from the stronger structure instead of duplicating such derived instances.
   suggested action: Remove `instance isStrictWeakOrder_of_linearOrder` and let typeclass search obtain `IsStrictWeakOrder Î± (Â· < Â·)` from `isStrictTotalOrder_of_linearOrder`; if a named result is still useful, keep it as a non-instance theorem.
  semantic support: leansearch semantic matches for 'class PartialOrder (α : Type u) extends Preorder α': PartialOrder, IsPartialOrder.toIsPreorder, IsPartialOrder.mk
  nearby API: `PartialOrder` in `Mathlib.Order.Defs.PartialOrder` (distance 0.209)
  nearby API: `IsPartialOrder.toIsPreorder` in `Mathlib.Order.Defs.Unbundled` (distance 0.220)
  semantic support: leansearch semantic matches for 'Partial Order': IsPartialOrder, PartialOrder, instIsPartialOrder_mathlib
  nearby API: `IsPartialOrder` in `Mathlib.Order.Defs.Unbundled` (distance 0.275)
  nearby API: `PartialOrder` in `Mathlib.Order.Defs.PartialOrder` (distance 0.240)
2. [medium/high] Reorder the `Mathlib.Init.*` imports and split off the tactic imports
   location: `Mathlib/Init/Algebra/Order.lean:11`
   slot: `file_import_namespace_home`
   evidence: `llm_rule_grounded`
   rule ids: `CR-774845428ddd`, `CR-a1dc5a5d548c`
   rationale: In the touched import block, `Mathlib.Init.Logic` now appears before `Mathlib.Init.Algebra.Classes`, so the `Mathlib.Init.*` imports are no longer alphabetical. The same hunk also keeps the tactic imports immediately adjacent to the public imports; the canonical import rule asks for public imports first, then a blank line, then the other imports.
   suggested action: Rewrite the top of the file so the public imports are alphabetized (for example `Mathlib.Init.Algebra.Classes`, `Mathlib.Init.Data.Ordering.Basic`, `Mathlib.Init.Logic`) and insert a blank line before `Mathlib.Tactic.Relation.Rfl` / `Mathlib.Tactic.SplitIfs`.
  semantic support: leansearch semantic matches for 'theorem le_refl : ∀ a : α, a ≤ a': le_refl, Preorder.le_refl, le_rfl
  nearby API: `le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.231)
  nearby API: `Preorder.le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.244)
  semantic support: leansearch semantic matches for 'le refl': LinearOrder.toPartialOrder, le_iff_lt_or_eq, Real.partialOrder
  nearby API: `LinearOrder.toPartialOrder` in `Mathlib.Order.Defs.LinearOrder` (distance 0.340)
  nearby API: `le_iff_lt_or_eq` in `Mathlib.Order.Defs.PartialOrder` (distance 0.337)
3. [medium/high] Restore a global simp lemma for reflexive `â¤` instead of local `simp [le_refl]` patches
   location: `Mathlib/Init/Algebra/Order.lean:52`
   slot: `simp_rewrite_normal_form`
   evidence: `llm_rule_grounded`
   rule ids: `CR-29acd2a4371c`, `CR-412b98f2bc51`
   rationale: This change removes `@[simp]` from `le_refl`, and the fallout is visible immediately in `Mathlib/Init/Algebra/Functions.lean:41`, where `simp [max_def, if_pos h]` had to become `simp [max_def, if_pos h, le_refl]`. For the canonical normal form of order goals, `a â¤ a` should simplify through the global simp set rather than by adding `le_refl` ad hoc at individual call sites. Leaving it this way encourages fragile local simp sets instead of the standard rewrite behavior.
   suggested action: Either restore `@[simp]` on `le_refl` here, or provide an equivalent globally tagged reflexivity lemma available at this stage (for example the usual `le_rfl`-style simp lemma), and then remove the local `le_refl` addition from `le_max_right`.
  semantic support: leansearch semantic matches for 'theorem le_refl : ∀ a : α, a ≤ a': le_refl, Preorder.le_refl, le_rfl
  nearby API: `le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.231)
  nearby API: `Preorder.le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.244)
  semantic support: leansearch semantic matches for 'le refl': instReflLe, instIsPreorderLe, instIsPartialOrderLe
  nearby API: `instReflLe` in `Mathlib.Order.RelClasses` (distance 0.271)
  nearby API: `instIsPreorderLe` in `Mathlib.Order.RelClasses` (distance 0.266)
4. [medium/high] Forward the `WithBot`/`WithTop` `DecidableEq` aliases via inference, not `instDecidableEqOption`
   location: `Mathlib/Order/WithBot.lean:455`
   slot: `typeclass_instance_design`
   evidence: `llm_rule_grounded`
   rule ids: `CR-1cbc250258b3`
   rationale: Both new declarations are just re-exporting `Option`'s `DecidableEq`, but they hard-code the upstream instance name `instDecidableEqOption`. The instance-design guidance here is to reuse existing instances through inference rather than depending on generated instance names directly.
   suggested action: Change both aliases to `by infer_instance` or `inferInstanceAs (DecidableEq (Option Î±))`, at lines 455 and 1217, instead of referring to `instDecidableEqOption`.
  semantic support: leansearch semantic matches for 'class PartialOrder (α : Type u) extends Preorder α': PartialOrder, IsPartialOrder.toIsPreorder, IsPartialOrder.mk
  nearby API: `PartialOrder` in `Mathlib.Order.Defs.PartialOrder` (distance 0.209)
  nearby API: `IsPartialOrder.toIsPreorder` in `Mathlib.Order.Defs.Unbundled` (distance 0.220)
  semantic support: leansearch semantic matches for 'Partial Order': IsPartialOrder, PartialOrder, instIsPartialOrder_mathlib
  nearby API: `IsPartialOrder` in `Mathlib.Order.Defs.Unbundled` (distance 0.275)
  nearby API: `PartialOrder` in `Mathlib.Order.Defs.PartialOrder` (distance 0.240)
5. [low/high] Expose `lt_of_le_not_le` and `le_not_le_of_lt` as aliases of `lt_iff_le_not_le`
   location: `Mathlib/Init/Algebra/Order.lean:62`
   slot: `existing_api_reuse_search`
   evidence: `llm_rule_grounded`
   rule ids: `CR-b41226e10594`, `CR-c2f349a42d4c`, `CR-cb9cbbed66b2`
   rationale: The new bodies at lines 66-71 are exactly the two directions of the immediately preceding equivalence `lt_iff_le_not_le`, implemented as `.mpr` and `.mp`. This is the canonical case for `alias`/projection reuse in Mathlib: keep `lt_iff_le_not_le` as the single proof source and derive the directional names from it rather than maintaining separate wrapper theorems.
   suggested action: Replace the standalone definitions of `lt_of_le_not_le` and `le_not_le_of_lt` with an alias of `lt_iff_le_not_le`, e.g. `alias lt_iff_le_not_le â lt_of_le_not_le le_not_le_of_lt` (or equivalent projection-based definitions), while preserving the existing theorem names and `#align`s.
  semantic support: leansearch semantic matches for 'theorem le_refl : ∀ a : α, a ≤ a': le_refl, Preorder.le_refl, le_rfl
  nearby API: `le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.231)
  nearby API: `Preorder.le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.244)
  semantic support: leansearch semantic matches for 'le refl': instReflLe, instIsPreorderLe, instIsPartialOrderLe
  nearby API: `instReflLe` in `Mathlib.Order.RelClasses` (distance 0.271)
  nearby API: `instIsPreorderLe` in `Mathlib.Order.RelClasses` (distance 0.266)
6. [low/high] Replace the placeholder porting note before the new `Trans` instances
   location: `Mathlib/Init/Algebra/Order.lean:140`
   slot: `compat_meta`
   evidence: `llm_rule_grounded`
   rule ids: `CR-15805155e347`, `CR-9d6d05d8e062`
   rationale: The added comment `-- porting note: new` is not in the standard `Porting note:` form and does not explain the divergence. For porting comments, Mathlib convention is to use a nearby `Porting note:` comment only when there is an intentional non-mechanical difference, and to state what changed and why; otherwise the note should be removed as stale scaffolding.
   suggested action: Either delete this comment if no explanation is needed, or replace it with a concrete `-- Porting note: ...` sentence explaining why these explicit `Trans` instances are added here in the Lean 4 port.
  semantic support: leansearch semantic matches for 'theorem le_refl : ∀ a : α, a ≤ a': le_refl, Preorder.le_refl, le_rfl
  nearby API: `le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.231)
  nearby API: `Preorder.le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.244)
  semantic support: leansearch semantic matches for 'le refl': instReflLe, instIsPreorderLe, instIsPartialOrderLe
  nearby API: `instReflLe` in `Mathlib.Order.RelClasses` (distance 0.271)
  nearby API: `instIsPreorderLe` in `Mathlib.Order.RelClasses` (distance 0.266)
7. [low/high] Standardize the new `WithBot` porting note
   location: `Mathlib/Order/WithBot.lean:454`
   slot: `compat_meta`
   evidence: `llm_rule_grounded`
   rule ids: `CR-9d6d05d8e062`
   rationale: The new comment `-- porting note: added, previously this was found via unfolding `WithBot`` is clearly a porting note, but it does not use the standardized `Porting note:` prefix required for intentional port divergences. Since this hunk adds an explicit compatibility instance, the note should either follow the standard form or be removed once it is no longer needed.
   suggested action: Rewrite the comment to begin exactly `-- Porting note:` and keep the explanation of why the explicit `DecidableEq (WithBot Î±)` instance is needed; remove it entirely if this is no longer a meaningful divergence note.
  semantic support: leansearch semantic matches for 'theorem le_refl : ∀ a : α, a ≤ a': le_refl, Preorder.le_refl, le_rfl
  nearby API: `le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.231)
  nearby API: `Preorder.le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.244)
  semantic support: leansearch semantic matches for 'le refl': instReflLe, instIsPreorderLe, instIsPartialOrderLe
  nearby API: `instReflLe` in `Mathlib.Order.RelClasses` (distance 0.271)
  nearby API: `instIsPreorderLe` in `Mathlib.Order.RelClasses` (distance 0.266)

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
