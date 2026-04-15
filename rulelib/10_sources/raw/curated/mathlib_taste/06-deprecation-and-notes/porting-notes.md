# Porting Notes — Mathlib3 → Mathlib4

## Do Not Mix Documentation Improvements with Porting PRs

Porting PRs should focus on porting. Do not add documentation or improve docstrings during a port.

**Do:** Port first, improve docs in a follow-up PR
**Don't:** Mix doc improvements with porting work

**Reference (PR 4020):** "The docs linter has been disabled in CI. Adding docs should be done separately from porting files." (PR 4020)
**Reference (PR 4203):** "This docstring contained a typo. Adding docs is not needed during the port."
**Reference (PR 4275):** "I would be strongly inclined to not add documentation during the port."

## Porting Notes Should Explain WHY, Not Just WHAT

When a porting note is needed, explain the reason for the change, not just the fact of it.

**Do:** "simpNF linter complains because the LHS simplifies further. Porting note: removed @[simp]"
**Don't:** Just "ported from mathlib3" without context

**Reference (PR 4311):** "should say why, please: 'simpNF linter complains'"

## Do Not Stack Multiple PRs on Outdated Mathport

When a PR depends on another Mathlib4 port that hasn't landed yet, do not port multiple stacked PRs on an old mathport binary.

**Do:** Wait for upstream PR to go through mathport and land, then rebase and port the dependent file
**Don't:** Port a stack of 3–4 PRs on old mathport output

**Why:** "The later PRs are hard to review... You end up using a version of the file from an older `mathport` binary, meaning you don't get the fixes for `open` vs `open scoped`, or any name fixes introduced by missing `#align`s elsewhere in mathlib4."

**Reference (PR 4341):** Large stacked port; reviewer explicitly noted the problem.

## Bounded `∃` Quantifier Elaboration Differs in Lean 4

Lean 3 `∃ x ∈ s, p x` elaborates differently than Lean 4 `∃ x ∈ s, p x`.

**Lean 3:** elaboration produces a binder over `x ∈ s` directly
**Lean 4:** elaborates to `∃ x, x ∈ s ∧ p x`

**Impact:** Ported code with bounded existentials may need adjustment. Use `Classical.choose` or `obtain` carefully.

**Reference (PR 4341):** "Lean 4 interprets bounded `∃ x ∈ s, p x` as `∃ x, x ∈ s ∧ p x`" — elaboration difference noted.

## `to_additive` Cannot Handle Semiring-Related Transformations

`to_additive` does not handle `CommSemiring.toCommMonoid → AddCommMonoid` or similar Semiring-classified structures.

**Do:** Write additive versions manually rather than relying on `to_additive` for Semiring structures
**Don't:** Assume `to_additive` will correctly transform Semiring-based definitions

**Why:** "I think it's because the `CommSemiring` argument, that `CommSemiring.toCommMonoid` does not get `to_additive`-ised to `CommSemiring.toAddCommMonoid"

**Reference (PR 4090):** "to_additive cannot deal with anything Semiring-related."
**Reference (PR 4350):** Same limitation confirmed.

## FunLike: Normal Form Is `FunLike.coe`, Not `toFun_eq`

When porting from `CoeFun` to `FunLike`, the simp normal form is `FunLike.coe`.

**Do:** Add porting note when moving from `CoeFun` to `FunLike`; use `FunLike.coe` as simp normal form
**Don't:** Keep `toFun_eq` as the simp normal form

**Reference (PR 4432):** "The `simp` normal form for a quadratic form is `FunLike.coe`, not `toFun`."
**Reference (PR 4358):** "Porting note about moving from `CoeFun` to `FunLike`" requested.

## `@[coe]` Required on Coercion Definitions

When a coercion definition doesn't work with `FunLike`, check whether `@[coe]` attribute is missing.

**Do:** Add `@[coe]` to the coercion definition
**Don't:** Remove lemmas or add workarounds without checking for `@[coe]`

**Reference (PR 4358):** "It's because the coercion didn't have the `@[coe]` attribute."

## `norm_cast` Linter: LHS Must Contain at Least One `coe`

`norm_cast` linting fails when the LHS of a lemma doesn't contain a coercion.

**Do:** Ensure LHS has a coercion before tagging with `norm_cast`
**Don't:** Tag lemmas without coe on LHS

**Reference (PR 4358):** "norm_cast: badly shaped lemma, lhs must contain at least one coe"

## When Reverting a Change, Remove the Associated Porting Note

If a ported change is reverted, the porting note should also be removed.

**Do:** Include porting note removal in the same commit as the revert
**Don't:** Leave stale porting notes after reverting

**Reference (PR 4009):** "Should also remove the porting note?"

## `set_option maxHeartbeats` May Be Avoidable with `deriveNat` or `letI`

Before adding `set_option maxHeartbeats`, check whether `deriveNat` or `letI` short-cut instances can avoid the timeout.

**Do:** Check if `deriveNat` for numerals or `letI : SMul (R ⧸ I) (R ⧸ I) := Mul.toSMul _` as a prop instance solves the problem
**Don't:** Add `set_option maxHeartbeats` without exploring `letI` or better numeral handling

**Reference (PR 4456):** "I think there is at least one `set max ...` that can be removed using the new definition."

## Use `Classical!` Not `Classical` to Avoid Unwanted Instances

`classical` pulls in TC instances that `classical!` avoids.

**Do:** Replace `classical` with `classical!` when unwanted `DecidableEq` or other instances are inferred
**Don't:** Keep `classical` when it causes instance inference problems

**Reference (PR 4420):** "The solution is to replace `classical` in these lemmas with `classical!`"

## `simps (config := { rhsMd := semireducible })` Replaced by `simps!`

In Mathlib4 ports, `simps (config := { rhsMd := semireducible })` is replaced by `simps!`.

**Do:** Replace with `simps!` and verify generated lemmas still type-check
**Don't:** Keep the Lean 3 `rhsMd := semireducible` form

**Reference (PR 4522):** `@[simps (config := { rhsMd := semireducible })]` replaced with `simps!`.

## `apply_congr` Behavior Changed in Lean 4

`apply_congr` may not work as well in Lean 4 as in Lean 3.

**Do:** Decide whether to avoid `apply_congr` or fix it in a separate PR
**Don't:** Assume `apply_congr` port behavior matches Lean 3

**Reference (PR 4352):** "`apply_congr` not working as good as it used to."

## `simps` Generates Lemmas That May Not Be Needed

`simps` generates projection lemmas that may not be used in mathlib3.

**Do:** Verify `simps`-generated lemmas are used in mathlib3 before keeping them; remove unused ones with a note
**Don't:** Keep all `simps` output blindly

**Reference (PR 4401):** "These are lemmas generated by `simps`, without much thought in the original writing of this file. I verified they aren't used in mathlib3, and removed them with a note."

## Porting Note for Deleted `@[simp]` Lemmas

When removing a `@[simp]` lemma that was in mathlib3, add a porting note explaining why.

**Do:** Add porting note: "Removed @[simp]; superseded by `ZeroHomClass.map_zero`"
**Don't:** Delete the lemma silently

**Reference (PR 4432):** "porting note: removed @[simp] because it is superseded by `ZeroHomClass.map_zero`"

## Mathport Output May Need Header/SHA Updates

Mathport output may miss header comments, SHA, and import changes.

**Do:** Check that the file header matches other Mathlib4 files; add missing SHA/import comments
**Don't:** Assume mathport output is complete

**Reference (PR 4209):** "This file is missing the SHA, import, and header comment changes."

## Keep Diff Reviewable: Rebase on Mathport, Don't Force Push

When submitting a port, rebase on the latest mathport output rather than force-pushing.

**Do:** Rebase cleanly; use `git revert` to undo commits
**Don't:** Force push during review; this destroys history for reviewers

**Reference (PR 4555):** "force pushing was pretty unhelpful, as it means there's no history for me to review your reversions."
**Reference (PR 4555):** "when you want to undo a commit, please use `git revert` to undo it."

## Split Fix PRs from Porting PRs

Bug fixes should be separate from porting PRs.

**Do:** Submit fix PR targeting mathlib4 master, port PR separately
**Don't:** Mix fix and port in one PR

**Reference (PR 4512):** "Could this please be split into two pieces? One doing the fix, and the other the porting PR"

## Forward-Ports: One Commit per Mathlib3 PR

When forward-porting, keep commits one-to-one with mathlib3 commits.

**Do:** One commit per mathlib3 PR
**Don't:** Combine multiple mathlib3 PRs into one forward-port commit

**Reference (PR 4470):** "It's easier to review forward-ports one commit at a time."

## Golfing Directly in Mathlib4 Is Preferred

Proof golfing should be done directly in Mathlib4, not via mathlib3→forward-port.

**Do:** Submit golf PR directly targeting Mathlib4
**Don't:** Golf in mathlib3 and then forward-port

**Reference (PR 4470):** "Are you golfing proofs? Then why not do it directly in mathlib 4?"

## Wait for Upstream Mathlib3 PR to Land Before Porting

When a Mathlib4 file depends on a Mathlib3 change, wait for the Mathlib3 change to go through mathport first.

**Do:** Wait for upstream PR to land in Mathlib4, then rebase/port
**Don't:** Port dependent files on outdated mathport output

**Reference (PR 4334):** "Should we wait for leanprover-community/mathlib#19075?" — "I'd advocate for wait&rebase"

## Lean Version Changes Can Make Porting Notes Obsolete

New Lean versions may eliminate the need for workarounds that were required in earlier versions.

**Do:** Check if a workaround is still needed after updating Lean version
**Don't:** Assume a porting note is still necessary

**Reference (PR 4335):** "It seems like it isn't needed anymore? Huh." — behavior changed in new Lean version.

## Variable Scoping Inside Sections Can Be Subtle

When a `variable` is updated inside a `section`, it doesn't affect the outer `variable` binding.

**Do:** Be careful about variable scoping when moving code between sections and files
**Don't:** Assume inner section changes propagate outward

**Reference (PR 4580):** "The binder of the variable `K` has been updated inside a `section`, so it did not affect the binder of the `K`."

## Avoid Introducing Unnecessary Explicit Type Variables

When porting, don't introduce explicit type variables that weren't in mathlib3.

**Do:** Match mathlib4 output; avoid `{α β : Type _}` where not needed
**Don't:** Add unnecessary universe or type variable annotations

**Reference (PR 4455):** "Can you remove the `{α β : Type _}` from the lemma above too"

## Continuity Attributes May Be Needed in Lean 4 Where Lean 3 Didn't Need Them

Lean 4 `aesop` may need explicit `[ continuity]` attributes where Lean 3 elaborated differently.

**Do:** Add `[ continuity]` or `[aesop safe]` on functions that need continuity
**Don't:** Assume Lean 3 automatic behavior transfers to Lean 4 `aesop`

**Reference (PR 4023):** Significant discussion about `continuity` attribute needed for certain lemmas.

## Unused Sections Should Be Removed

If a section no longer has any `variable` declarations after changes, remove the section.

**Do:** Remove empty sections; `variable` declarations should precede the code they affect
**Don't:** Keep sections that only add noise

**Reference (PR 4293):** "after fighting the non-existence of `omit/include`, the end result no longer needs the sectioning."
**Reference (PR 4071):** "`variable` declaration is now after the structure, which is weird."

## Do Not Change Case in Quoted Lean 3 Code in Comments

Lean 3 quoted code in comments should preserve original casing.

**Do:** Leave quoted Lean 3 code as-is in comments
**Don't:** Change capitalization in quoted Lean 3 code

**Reference (PR 4360):** "This is a quoted Lean 3 proof, so I'm going to revert this chunk"

## Mathlib3 Names vs Mathlib4 Names

Mathlib4 uses different naming conventions than Mathlib3.

**Do:** Update Mathlib3 names to Mathlib4 conventions during port
**Don't:** Keep Mathlib3 names just because mathport preserved them

**Examples:** `aemeasurable` → `aeMeasurable`; `enat` → `ENat` or `ennreal` conventions
**Reference (PR 4361):** "These names are still mathlib3"

## Porting Note for `Classical` Instance Workarounds

When a missing instance needs a shortcut instance, add a porting note.

**Do:** "There is one instance that isn't found automatically. It is flagged by a porting note."
**Don't:** Leave missing instances without explanation

**Reference (PR 4590):** "I just added some more information about the shortcut instance" in porting note.
# Porting Notes

## Preserve Original Library Note in Comment Block

When adding a porting note that references a library decision, preserve the original library note in a comment block.

**Do:** Include the original comment or library note text inside the porting note comment block
**Don't:** Describe the fix without referencing the original decision

**Reason:** Future readers can understand the history. jcommelin on PR 2748: "Porting notes should preserve the original library note in a comment block."

## Remove Porting Notes from Statements When Fix Is Applied

When a porting note describes a fix to a theorem statement, remove the porting note from the statement once the fix is applied.

**Do:** Once the theorem statement is corrected, remove the porting note annotation
**Don't:** Keep porting notes on corrected theorem statements

**Reason:** Porting notes describe temporary Lean 3→4 adjustments; they should not remain after the statement is finalized. jcommelin on PR 2718: "Porting notes should be removed from the statement when we apply the fix."

## Add Porting Note Tag When Commenting on Changes

If you add a comment that describes the change you made, add a porting note tag.

**Do:** Add `-- Porting note:` prefix to any comment describing a migration change
**Don't:** Add plain comments describing Lean 3→4 differences without the porting note tag

**Reason:** The `Porting note:` tag allows automated tools and reviewers to identify migration-related comments. jcommelin on PR 2718: "If you add a comment that describes the change you made, add a porting note tag."

## Document Every `nolint` with a Porting Note

Every `nolint` directive needs an explanation in a porting note, even when the `nolint` seems self-explanatory.

**Do:** Add `-- Porting note: why this is here` immediately before or after the `nolint`
**Don't:** Add bare `nolint` directives without explaining why it is necessary

**Reason:** `nolint` suppresses linter warnings that could indicate real issues. Each suppression must be justified. jcommelin on PR 2759: "What is the reason that you add `nolint simpNF`? Please document this for each case in a porting note."

## Document Instance Removals with Porting Notes

When removing instances (e.g., for performance reasons), document the reason in a porting note.

**Do:** Add a porting note explaining why the instance was removed or disabled
**Don't:** Remove instances silently without documentation

**Example:** PR 2769 removed an instance that caused `simpNF` issues; the removal was documented. PR 2773 disabled two instances for `set_option maxHeartbeats` performance — each had a porting note.

## Use Explicit Type Ascriptions for Quotient Elaboration

When porting quotient types, adding explicit type ascriptions significantly speeds up elaboration and avoids `whnf` timeouts.

**Do:** `have : Ideal.Quotient.mk I x = Ideal.Quotement.mk I y := by ...` with explicit type annotation
**Don't:** Rely on type inference to resolve quotient coercion equalities

**Reason:** Quotient elaboration in Lean 4 can trigger expensive `whnf` searches without explicit type hints. j-loreaux on PR 2757: "adding type ascriptions both sped up elaboration significantly as well as avoided whnf timeouts."

## Use `let` Over `have` for Simple Value Extraction

When extracting a simple value from an exists-witness or destructuring, prefer `let` over `have` for data values.

**Do:** `let ⟨z, h⟩ := exists_lt_norm_lt α (norm_nonneg _) hxy`
**Don't:** `have ⟨z, h⟩ := exists_lt_norm_lt α ...` for pure data extraction

**Reason:** `let` introduces a term-level value; `have` asserts a proposition. For pure data destructuring with no proposition being proved, `let` is cleaner. Ruben-VandeVelde on PR 2792.

## Document `positivity` Exceptions with Porting Notes

When a proof must avoid `positivity` (because it causes `whnf` timeouts), add a porting note documenting this.

**Do:** Add a porting note: `-- Porting note: avoiding positivity here due to whnf timeouts`
**Don't:** Remove `positivity` calls silently without documenting the reason

**Reason:** Future contributors need to know why a proof avoids a tactic that normally would help. j-loreaux on PR 2758: "there were a few other places in this file that I had to avoid `positivity` as well. They should have porting notes."

## `set_option synthInstance.eta` as Temporary Workaround

When instance synthesis causes problems, `set_option synthInstance.eta false` (or `true`) can be a temporary workaround. Document its use with a porting note.

**Do:** Add `-- Porting note: temporary workaround for instance synthesis issue (leanprover/lean4#...)` and link to the issue
**Don't:** Leave `set_option` workarounds without documentation

**Reason:** `synthInstance.eta` toggles eta expansion behavior during instance synthesis. This is a low-level workaround that should be tracked. eric-wieser on PR 2788.

## Porting Notes Should Be Precise: State What Was Added vs. Preserved

Generic "Porting note:" comments don't help future readers. Be specific about what was added and what was preserved from mathlib3.

**Do:** "Added because `simp` no longer proves this; `simp only [← lemma1, lemma2]` was needed."
**Don't:** "Porting note:" without explaining what changed and what mathlib3 behavior was.

(PR 3431, PR 3443)

## Lean 4 No Longer Flags Unnecessary `noncomputable` Markers

Lean 4's `simp` no longer flags unnecessary `noncomputable` markers. When `noncomputable` is kept for porting reasons, add a porting note.

**Do:** `-- Porting note: noncomputable added because...` when keeping `noncomputable` that could potentially be removed in Lean 4.
**Don't:** Leave unexplained `noncomputable` markers that were needed in mathlib3.

(PR 3537, PR 3737)

## Document Removed `@[simp]` in Ports

When `@[simp]` is removed during porting, add a porting note explaining why the LHS became unusable.

**Do:** `-- Porting note: removed `@[simp]` because `hg.comp hf` LHS became unusable`
**Don't:** Remove `@[simp]` silently.

(PR 3692)

## Document Dot Notation Workarounds with Porting Notes

When dot notation stops working due to structure changes, document the workaround.

**Do:** `-- Porting note: Added, since dot notation no longer works on Function.update. open Function`
**Don't:** Add `open Function` silently without explaining why.

(PR 3747)

## Reference Issue Numbers in Porting Notes for Discoverability

When using `etaExperiment` or similar workarounds, reference the related issue number in the porting note.

**Do:** `-- Porting note: typeclass inference goes haywire. See leanprover/lean4#2074`
**Don't:** Add `etaExperiment` without referencing the relevant issue.

(PR 3668)

## Mark Newly Added Declarations in Ports with `-- Porting note: new`

When a declaration is added during porting that has no mathlib3 counterpart, mark it explicitly.

**Do:** `-- Porting note: new` above the declaration.
**Don't:** Add new declarations without noting they are new port additions.

(PR 3457)

## Slow Declarations Need Porting Notes Explaining Why

When a declaration is too slow without explicit workarounds, add a porting note.

**Do:** `-- Porting note: too slow without this lemma extraction` or `set_option maxHeartbeats` notes.
**Don't:** Leave slow declarations without explanation of why they need workarounds.

(PR 3932, PR 3903)

## Don't Change Formatting Style During Forward-Port

Don't change formatting (spaces around `;`, line breaks, etc.) during forward-porting — it adds noise to the diff.

**Do:** Keep the forward-port diff close to source shape; send style changes as separate PRs.
**Don't:** Mix formatting cleanup into forward-port diffs.

(PR 3925: "I think we decided not to change it during (forward) porting as it just adds noise")

## Maintain Import Ordering from mathlib3

Import order can affect elaboration in subtle ways. Keep the same import order as mathlib3.

**Do:** Keep the mathlib3 import sequence during ports.
**Don't:** Reorder imports for style when the order affects elaboration behavior.

(PR 3609)

## Align to the Nearest Useful Generalized Statement

`#align` targets do not need strict syntactic identity. When Lean 4 generalizes a Lean 3 theorem, align to the nearest user-useful successor.

**Do:** keep `#align` when a theorem moved from a specialized statement (for example ring-specific) to a strictly more general one (for example monoid-level) that still subsumes the old usage.
**Don't:** drop to `#noalign` merely because binders/typeclasses changed shape while mathematical intent stayed the same.

**Reference (PR 10605, digama0):**
> "it should be the nearest match that would be useful to a user trying to align an old development"
