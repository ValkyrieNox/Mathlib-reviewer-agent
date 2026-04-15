# Reviewer Report: PR #4000

Title: [Merged by Bors] - fix: re-port Init/Algebra/Order
Author: eric-wieser
Mode: dataset
Deep Review Mode: hybrid
Files changed: 3
Findings: 8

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
1. [medium/high] Ported order lemmas are awkwardly parameterized with post-colon `â`/`â` binders
   location: `Mathlib/Init/Algebra/Order.lean:52`
   slot: `generalization_hypothesis_strength`
   evidence: `llm_rule_grounded`
   rule ids: `CR-3a71d901d8b5`, `CR-b16c05104c3c`
   rationale: In this hunk, several public lemmas (`le_refl`, `lt_iff_le_not_le`, `lt_of_le_not_le`, `le_not_le_of_lt`, `le_of_eq`, `ge_trans`, `lt_irrefl`, `gt_irrefl`) are stated as `: â ...` or with anonymous `â` hypotheses instead of binding variables and proof arguments in the header. Mathlib convention is to put variables and especially named hypotheses to the left of the colon; this makes the API less awkward and follows the standard declaration-header style for public theorems.
   suggested action: Rewrite these declarations with header binders, e.g. `theorem lt_of_le_not_le {a b : Î±} (hab : a â¤ b) (hba : Â¬ b â¤ a) : a < b := ...`, `theorem le_of_eq {a b : Î±} (h : a = b) : a â¤ b := ...`, `theorem le_refl (a : Î±) : a â¤ a := ...`, and similarly for the other lemmas in this hunk.
  semantic support: leansearch semantic matches for 'theorem le_refl : ∀ a : α, a ≤ a': le_refl, Preorder.le_refl, le_rfl
  nearby API: `le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.231)
  nearby API: `Preorder.le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.244)
  semantic support: leansearch semantic matches for 'le refl': LinearOrder.toPartialOrder, le_iff_lt_or_eq, Real.partialOrder
  nearby API: `LinearOrder.toPartialOrder` in `Mathlib.Order.Defs.LinearOrder` (distance 0.340)
  nearby API: `le_iff_lt_or_eq` in `Mathlib.Order.Defs.PartialOrder` (distance 0.337)
2. [medium/high] Removing `[simp]` from `le_refl` causes an immediate local simp workaround
   location: `Mathlib/Init/Algebra/Order.lean:52`
   slot: `simp_rewrite_normal_form`
   evidence: `llm_rule_grounded`
   rule ids: `CR-29acd2a4371c`, `CR-412b98f2bc51`
   rationale: This patch drops the `[simp]` attribute from `le_refl`, and the same PR then has to compensate with `simp [max_def, if_pos h, le_refl]` in `Mathlib/Init/Algebra/Functions.lean:41`. That is a rewrite-normal-form regression: a basic reflexivity lemma stopped being available to `simp`, so downstream proofs now need ad hoc lemma mentions. For a foundational order lemma, prefer the canonical global simp behavior over sprinkling local `simp [le_refl]` workarounds.
   suggested action: Restore `@[simp]` on `le_refl` (keeping `@[refl]`), and then simplify the affected proof in `le_max_right` back to `simp [max_def, if_pos h]`. If removing `[simp]` was intentional, avoid the local `simp [le_refl]` workaround and prove that branch directly instead.
  semantic support: leansearch semantic matches for 'theorem le_refl : ∀ a : α, a ≤ a': le_refl, Preorder.le_refl, le_rfl
  nearby API: `le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.231)
  nearby API: `Preorder.le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.244)
  semantic support: leansearch semantic matches for 'le refl': instReflLe, instIsPreorderLe, instIsPartialOrderLe
  nearby API: `instReflLe` in `Mathlib.Order.RelClasses` (distance 0.271)
  nearby API: `instIsPreorderLe` in `Mathlib.Order.RelClasses` (distance 0.266)
3. [medium/high] Demote the derived `<`-relation order structures from global instances
   location: `Mathlib/Init/Algebra/Order.lean:398`
   slot: `typeclass_instance_design`
   evidence: `llm_rule_grounded`
   rule ids: `CR-1cbc250258b3`
   rationale: This patch adds two new global instances, `isStrictWeakOrder_of_linearOrder` and `isStrictTotalOrder_of_linearOrder`, deriving unbundled relation classes on `(Â· < Â·)` from `[LinearOrder Î±]`. For this kind of purely derived relation structure, a theorem or local `letI` is usually safer than a global instance: otherwise every linear order gets extra typeclass search paths for `IsStrictWeakOrder Î± (Â· < Â·)` and `IsStrictTotalOrder Î± (Â· < Â·)` whether or not they are needed. The surrounding diff already includes `TODO(Leo): decide whether we should keep this instance or not`, which is strong evidence that these are not yet justified as canonical global instances.
   suggested action: Replace `isStrictWeakOrder_of_linearOrder` and `isStrictTotalOrder_of_linearOrder` with theorems (keeping the same statements) and instantiate them locally at the call sites that need them; if one is intentionally kept as a global instance, add a justification for why this relation-class instance must participate in global typeclass search.
  semantic support: leansearch semantic matches for 'class PartialOrder (α : Type u) extends Preorder α': PartialOrder.recOn, FirstOrder.Language.instModelPreorderTheoryOfPartialOrderTheory, PartialOrder.ext_lt
  nearby API: `PartialOrder.recOn` in `Mathlib.Order.Defs.PartialOrder` (distance 0.271)
  nearby API: `FirstOrder.Language.instModelPreorderTheoryOfPartialOrderTheory` in `Mathlib.ModelTheory.Order` (distance 0.269)
  semantic support: leansearch semantic matches for 'Partial Order': IsPartialOrder, PartialOrder, instIsPartialOrder_mathlib
  nearby API: `IsPartialOrder` in `Mathlib.Order.Defs.Unbundled` (distance 0.275)
  nearby API: `PartialOrder` in `Mathlib.Order.Defs.PartialOrder` (distance 0.240)
4. [low/high] Reorder the `Mathlib.Init.*` imports alphabetically
   location: `Mathlib/Init/Algebra/Order.lean:12`
   slot: `file_import_namespace_home`
   evidence: `llm_rule_grounded`
   rule ids: `CR-774845428ddd`, `CR-a1dc5a5d548c`
   rationale: In the touched import hunk, `Mathlib.Init.Algebra.Classes` was inserted after `Mathlib.Init.Logic`, leaving the `Mathlib.Init.*` imports out of alphabetical order. The import rules ask to keep imports alphabetical within each block, and this can be fixed directly in the changed lines.
   suggested action: Reorder the public imports so the `Mathlib.Init.*` block is alphabetical, e.g. place `Mathlib.Init.Algebra.Classes` before `Mathlib.Init.Data.Ordering.Basic` and `Mathlib.Init.Logic`.
  semantic support: leansearch semantic matches for 'theorem le_refl : ∀ a : α, a ≤ a': le_refl, Preorder.le_refl, le_rfl
  nearby API: `le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.231)
  nearby API: `Preorder.le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.244)
  semantic support: leansearch semantic matches for 'le refl': instReflLe, instIsPreorderLe, instIsPartialOrderLe
  nearby API: `instReflLe` in `Mathlib.Order.RelClasses` (distance 0.271)
  nearby API: `instIsPreorderLe` in `Mathlib.Order.RelClasses` (distance 0.266)
5. [low/high] Split public imports from tactic imports with a blank line
   location: `Mathlib/Init/Algebra/Order.lean:14`
   slot: `file_import_namespace_home`
   evidence: `llm_rule_grounded`
   rule ids: `CR-774845428ddd`, `CR-a1dc5a5d548c`
   rationale: The changed import block mixes the public `Mathlib.Init.*` imports directly with `Mathlib.Tactic.Relation.Rfl` and `Mathlib.Tactic.SplitIfs`. The canonical import style is to put public imports first, then after a blank line place the remaining imports.
   suggested action: Insert a blank line after the last `Mathlib.Init.*` import, and keep the two `Mathlib.Tactic.*` imports in a separate second block.
  semantic support: leansearch semantic matches for 'theorem le_refl : ∀ a : α, a ≤ a': le_refl, Preorder.le_refl, le_rfl
  nearby API: `le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.231)
  nearby API: `Preorder.le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.244)
  semantic support: leansearch semantic matches for 'le refl': instReflLe, instIsPreorderLe, instIsPartialOrderLe
  nearby API: `instReflLe` in `Mathlib.Order.RelClasses` (distance 0.271)
  nearby API: `instIsPreorderLe` in `Mathlib.Order.RelClasses` (distance 0.266)
6. [low/high] Use `alias` for `lt_of_le_not_le` and `le_not_le_of_lt`
   location: `Mathlib/Init/Algebra/Order.lean:62`
   slot: `existing_api_reuse_search`
   evidence: `llm_rule_grounded`
   rule ids: `CR-b41226e10594`, `CR-cb9cbbed66b2`
   rationale: The declarations at lines 66â71 are exactly the two directions of the immediately preceding `lt_iff_le_not_le`, implemented as `.mpr` and `.mp`. The canonical reuse guidance prefers exposing commonly used iff directions with `alias` rather than separate wrapper theorem bodies, so there is one canonical source theorem and the alternate names are derived from it.
   suggested action: Keep `lt_iff_le_not_le` as the primary theorem and introduce `lt_of_le_not_le` / `le_not_le_of_lt` via an `alias` declaration instead of separate theorem definitions.
  semantic support: leansearch semantic matches for 'theorem le_refl : ∀ a : α, a ≤ a': le_refl, Preorder.le_refl, le_rfl
  nearby API: `le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.231)
  nearby API: `Preorder.le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.244)
  semantic support: leansearch semantic matches for 'le refl': instReflLe, instIsPreorderLe, instIsPartialOrderLe
  nearby API: `instReflLe` in `Mathlib.Order.RelClasses` (distance 0.271)
  nearby API: `instIsPreorderLe` in `Mathlib.Order.RelClasses` (distance 0.266)
7. [low/high] Replace vague lowercase porting note in `Init/Algebra/Order`
   location: `Mathlib/Init/Algebra/Order.lean:140`
   slot: `compat_meta`
   evidence: `llm_rule_grounded`
   rule ids: `CR-9d6d05d8e062`
   rationale: The modified hunk still contains `-- porting note: new` immediately before the added `Trans` instances. Per the porting-note convention, intentional port divergences should use the exact prefix `Porting note:` and explain what changed and why; `new` is too vague to serve as durable porting metadata. If these instances are no longer a noteworthy divergence, the note should be removed instead of kept as transitional scaffolding.
   suggested action: Either delete the comment, or rewrite it as a standardized `-- Porting note: ...` sentence that states which instances were missing in the Lean 3 source/earlier ad-hoc port and why they are added here.
  semantic support: leansearch semantic matches for 'theorem le_refl : ∀ a : α, a ≤ a': le_refl, Preorder.le_refl, le_rfl
  nearby API: `le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.231)
  nearby API: `Preorder.le_refl` in `Mathlib.Order.Defs.PartialOrder` (distance 0.244)
  semantic support: leansearch semantic matches for 'le refl': instReflLe, instIsPreorderLe, instIsPartialOrderLe
  nearby API: `instReflLe` in `Mathlib.Order.RelClasses` (distance 0.271)
  nearby API: `instIsPreorderLe` in `Mathlib.Order.RelClasses` (distance 0.266)
8. [low/high] Standardize the `WithBot` porting-note comment
   location: `Mathlib/Order/WithBot.lean:454`
   slot: `compat_meta`
   evidence: `llm_rule_grounded`
   rule ids: `CR-9d6d05d8e062`
   rationale: This hunk adds a maintenance comment `-- porting note: added, previously this was found via unfolding `WithBot`` above a new instance. The comment is substantively useful, but it does not follow the required standardized spelling `Porting note:` for intentional port differences. Using the exact prefix matters for consistency and for later cleanup of port-only notes.
   suggested action: Change the comment to begin exactly `-- Porting note:`; keep or tighten the existing explanation about the instance previously being obtained by unfolding `WithBot`.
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
- precision proxy: 0.125
