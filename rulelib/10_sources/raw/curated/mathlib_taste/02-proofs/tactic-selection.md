# Tactic Selection

## `refine foo ?_` over `refine' foo _`

When proving a goal using a lemma with an existential variable (underscore), prefer `refine foo ?_` over `refine' foo _`.

**Do:** `refine Nat.dvd_prime_power_covers ?_`
**Don't:** `refine' Nat.dvd_prime_power_covers _`

**Rationale:** `?_` introduces a metavariable that can be filled by later unification. `refine'` is an older variant that doesn't follow the same convention. More importantly, the underscore form can be confused with implicit arguments. PR 8732.

## `exact` over `refine` for Closed Goals

Use `exact` when a goal can be closed with a single term. Use `refine` only when elaborating under binders or when subgoals remain.

**Do:** `exact h`
**Don't:** `refine h` when `exact` would suffice

`exact` is sturdier — it elaborates the term against the goal, whereas `apply`/`refine` elaborate with no expected term.

## Prove the Next Lemma First, Then Reuse

When two lemmas are closely related and one implies the other, prove the one that appears next in the file first, then reuse it in the second proof.

**Do:** Prove `B` using `A`, rather than proving `A` first and then rebuilding the same argument for `B`
**Avoid:** Duplicating the same proof structure in two lemmas when one can reuse the other

**Rationale:** Proving the next lemma first means you can reference it in subsequent proofs. It also avoids the need for `simpa` workarounds that restructure the proof.

**Reference (PR 8477, sgouezel):**
> "Prove `B` first, then prove `A`, then rewrite `B` using `A`."

## `exact` over `apply` for Closing Goals

When a goal can be closed directly by a term, use `exact` rather than `apply`.

**Do:** `exact Integrable.const_mul (exp_neg_integrableOn_Ioc hr) _`
**Don't:** `apply Integrable.const_mul ...` when the goal matches directly

**Rationale:** `exact` is more direct and signals intent clearly. `apply` is for when you need the elaborator to infer arguments through the goal type.

**Reference (PR 8253, RemyDegenne):**
> "When `apply` closes a goal, it's better for readability of the proof to use `exact` instead."

## Use `rwa` When a Rewrite Closes the Goal

When `rw` already closes the goal, use `rwa` instead of `rw` followed by `exact`.

**Do:** `rwa [h, mul_comm] at hB`
**Don't:** `rw [h, mul_comm] at hB; exact hB` (or `rw [h]; exact h`)

**Reason:** `rwa` combines the rewrite and assumption steps cleanly, avoiding the need for a separate `exact`. PR 6051.

## Use `decide` Directly for Decidable Closing Goals

When a decidable proposition closes the goal, use the shortest direct proof form.

**Do:** Use `decide` or `by decide` for direct closure.
**Don't:** Use `exact by decide` when no additional term shaping is needed.

## `simpa only` over `simp [list]`

When you know exactly which lemmas should fire, use `simpa only [lemma1, lemma2]` for explicitness.

**Do:** `simpa only [mul_comm, add_assoc]`
**Don't:** `simp [lemma1, lemma2]` when `simpa only` is cleaner

## Prefer `gcongr` for Monotonicity Steps in Inequality Proofs

When an inequality step is a monotonicity transport, use `gcongr` and keep only the residual side goal.

**Do:** Replace repetitive `mul_le_mul` and `add_le_add` scaffolding with `by gcongr`.
**Don't:** Keep long monotonicity boilerplate when `gcongr` closes the structural part.

## Register Reusable Monotonicity Lemmas with `[gcongr]`

When the same monotonicity bridge is used repeatedly across files, register it once.

**Do:** Add `[gcongr]` on stable monotonicity lemmas in the owning module.
**Don't:** Duplicate local monotonicity rewrite scaffolding in each downstream proof.

## Matcher Tactics Should Fail on No-Match by Default

User-facing matcher tactics should signal no progress as a failure.

**Do:** Keep no-match behavior failing by default and opt out only in internal recursive orchestrators that intentionally continue.
**Don't:** Let user-facing matcher commands silently succeed when they perform no split.

## Do Not Put `@[simp]` on Match-Based Definitions

When a definition is written by pattern matching, avoid tagging the definition itself with `@[simp]`.

**Do:** Keep the definition untagged and add explicit branch simp lemmas.
**Don't:** Add `@[simp]` to the definition and depend on broad unfolding behavior.

## Port Def-Level `@[simp]` to Equation Lemmas in Lean 4

Lean 3 ports that relied on def-level simp behavior should expose explicit equation lemmas in Lean 4.

**Do:** Remove broad def-level `@[simp]` attributes and add targeted `@[simp]` lemmas for the intended equations.
**Don't:** Copy Lean 3 def-level `@[simp]` onto Lean 4 recursive definitions when it changes simplification behavior.

## Keep `@[simp]` Lemmas in Simp-Normal Form

If `simpNF` reports that the left-hand side simplifies further, restate the lemma in normal form.

**Do:** Rewrite the statement to the normalized left-hand side before keeping `@[simp]`.
**Don't:** Keep non-normal-form simp lemmas or suppress the lint result.

## Do Not Tag `@[simp]` on Lemmas That Reduce to a Typeclass

If a lemma would rewrite a goal TO a typeclass (e.g., `PreconnectedSpace α`), do not tag it `@[simp]`.

**Do:** Leave such lemmas untagged or tag as `@[simp 1100 high]` if needed
**Don't:** Tag with `@[simp]` — `simp` will rewrite the goal to the typeclass and then make no further progress

**Example (PR 6022):** A lemma `isPreconnected_univ` that rewrites `IsPreconnected (Set.univ : Set α)` to `PreconnectedSpace α` should NOT be `@[simp]`, because `simp` would rewrite to the typeclass goal `PreconnectedSpace α` and get stuck.

## Keep Critical `@[simp]` Interfaces Stable During Porting

When dropping a `@[simp]` attribute would break established downstream rewriting, keep the attribute and document the exception locally.

**Do:** Keep `@[simp]` with a local `@[nolint simpNF]` and a nearby `Porting note:` when compatibility depends on that rewrite.
**Don't:** Remove a long-standing `@[simp]` attribute solely to silence `simpNF` if it breaks downstream `simp` or `norm_cast` usage.

## Put Simpler Expression on RHS of `@[simp]` Equality Lemmas

For `@[simp]` equality lemmas, put the simpler/normal form on the right-hand side to guide the simplification direction.

**Do:** `fromColumns A.toColumns₁ A.toColumns₂ = A` — RHS `A` is simpler
**Don't:** Put the complex form on the RHS (e.g., `A = fromColumns A.toColumns₁ A.toColumns₂`)

**Reason:** `simp` rewrites from LHS to RHS. Putting the simpler form on RHS ensures `simp` normalizes toward the simpler expression. PR 6052.

## `rfl` Proofs Have Value for `dsimp`

When both sides of a `simp` lemma equality are definitionally equal, use `rfl` as the proof.

**Reason:** `dsimp` (definitional simplification) can use `rfl`-proven lemmas but cannot use lemmas whose proofs are non-trivial. Writing `rfl` when both sides are definitional preserves this value for `dsimp`. PR 6052.

## Use Explicit Simp Priorities for Competing Rewrite Lemmas

When two or more `@[simp]` lemmas compete on the same shape, set priorities explicitly so simplification is stable.

**Do:** Assign explicit priorities such as `@[simp 1100]` to the preferred rewrite path.
**Don't:** Leave competing simp lemmas at default priority and debug nondeterministic `simpNF` failures later.

## Investigate `simp` Regressions Before Rewriting Proofs

When a ported proof stops closing with `simp`, treat this as a potential API regression first.

**Do:** Audit missing or changed `@[simp]` lemmas and restore compatible simplification behavior before rewriting the proof body.
**Don't:** Replace a failing `simp` proof with ad hoc rewrites until simplification-regression causes are checked.

## Replace Non-Terminating `simp` with Targeted Rewrites

When `simp` loops, times out, or burns excessive heartbeats, switch to explicit rewrites and track the missing automation hook.

**Do:** Replace looping `simp` with `rw`, `simpa only`, or targeted `norm_cast` steps, and record which missing lemma would restore the short path.
**Don't:** Keep non-terminating `simp` calls or hide the issue with opaque workaround proof terms.

## Remove Structural-Eta `@[simp]` Lemmas with Variable Heads

Structural-eta equalities can make a simp lemma reduce to a variable-headed left-hand side.

**Do:** Rely on definitional equality and delete `coe_mk`-style simp lemmas when `simpVarHead` reports variable-head left-hand sides.
**Don't:** Keep variable-head simp lemmas only to preserve legacy rewrite habits.

## Explain Port-Driven `@[simp]` Attribute Removals

Removing a historical simp attribute during a port needs local context.

**Do:** Add a nearby `Porting note:` that names the linter reason when an established `@[simp]` attribute is removed.
**Don't:** Remove established `@[simp]` attributes silently.

## `rfl` Only for Definitional Equality

Use `rfl` only when the goal is definitional equality. Otherwise use `by simp`.

## Use `apply_fun f at h` for Functional Extensionality on Hypotheses

When you need to apply a function to both sides of an equality hypothesis, use `apply_fun f at h`.

**Do:** `apply_fun Matrix.mulVec (A⁻¹) at h`
**Don't:** Manually construct the functional extensionality step with `congr` + `funext`

**Example (PR 6051):** `apply_fun Matrix.mulVec (A⁻¹) at h` followed by `simpa [mulVec_mulVec, nonsing_inv_mul A hA, one_mulVec] using h`

**Reason:** `apply_fun` is the standard automation for this pattern and is more robust than manual `congr` / `funext` chains.

## Use Arithmetic Solvers for Arithmetic Contradictions

Arithmetic contradictions should use arithmetic tactics, not propositional fallback.

**Do:** Use `linarith` or `nlinarith` for linear arithmetic contradiction or inequality goals.
**Don't:** Use propositional tactics such as `tauto` for arithmetic goals when arithmetic solvers express intent directly.

## Avoid Sledgehammer Arithmetic Tactics for Simple Goals

Performance-sensitive reviews regularly ask to replace heavy arithmetic tactics when the goal is elementary.

**Do:** prefer lightweight rewrites, `positivity`, targeted `ring`/`linarith`, or direct inequalities when they solve the goal cleanly.
**Don't:** default to expensive `nlinarith`/`field_simp` pipelines for simple bounds where shorter/faster proofs are available.

## Track Local Context by `FVarId` in Metaprograms

Tactic internals must track hypotheses by stable identifiers.

**Do:** Key local-context bookkeeping by `FVarId`, maintain an `FVarSubst` map across revert-intro cycles, and apply substitutions after each context mutation.
**Don't:** Reuse old `FVarId` values or key tactic state by user names and stale `LocalDecl` snapshots.

## Use `try` Only for Intentional Best-Effort Steps

`try` is allowed only when no-match is an expected branch in a larger progress check.

**Do:** Wrap local decomposition steps in `try` when later logic explicitly checks whether any progress happened.
**Don't:** Wrap core tactic logic in `try` just to suppress actionable failures.

## Tactic-Granting Tactics Must Reject Invalid Input

Goal-indexed tactics must error on invalid indices, not silently accept out-of-bounds values.

**Do:** Check bounds and raise a structured error
**Don't:** Silently ignore invalid input

## Preserve Core Error Messages

When delegating to `apply`/`simp`/etc., preserve their error messages rather than replacing with generic ones.

## Prefer `obtain ⟨v⟩ := hn` over `cases hn` for Inhabited/Exists Witnesses

When extracting a witness from an inhabited type or exists statement, prefer `obtain ⟨v⟩ := hn` (with unicode `⟨⟩`) over `cases hn`.

**Do:** `obtain ⟨v⟩ := hn` (or `obtain ⟨v⟩ := hn` with unicode angle brackets)
**Don't:** `cases hn` when `hn : ∃ x, ...` or `hn : Inhabited α`

**Example (PR 6060):** `obtain ⟨v⟩ := hn` avoids choice and is more direct than `cases hn`

**Reason:** `obtain` directly binds the witness without creating extra subgoal noise from `cases`.

## Use `rcases` over `cases'`

For new Lean 4 code, use `rcases` directly. Reserve `cases'` for compatibility contexts only.

## `Simp.Result` Pipelines over Manual Plumbing

When implementing simp-driven tactics, prefer `Simp.Result` combinators over manual `Expr × Expr` pairing.

## Custom Simp Sets for Extensibility

If a tactic is rewrite-based, implement it as a custom simp set (`registerSimpAttr`) so it can be extended to other quantifiers.

## Tactic Macros Expand to Generic Proof Forms

Existential tactic macros should expand to generic constructor syntax (`` `(tactic|(refine ⟨...⟩; try trivial)) ``), not hardcoded constructors like `Exists.intro`.

## Preserve Established Tactic Semantics During Ports

When porting Lean 3 tactics, match established behavior unless an intentional change is documented and justified.

## Use `show_term` to Unblock Critical Ports When Tactics Lag

When tactic support is missing or unstable, move to term mode and keep progress.

**Do:** Extract a term-mode proof using `show_term` and keep port momentum.
**Don't:** Block a critical port waiting for tactic implementation if a faithful term proof is available.

## Test Failure Modes Explicitly

Tactic implementations must include `fail_if_success` tests for invalid inputs and edge cases.

**Test:** Out-of-bounds indices, ill-typed goals, dependent types.
**Don't:** Only test the happy path.

## Context-Mutating Tactics Need Dependent-Hypothesis Tests

Tactics that clear, change, or rewrite local hypotheses must be tested with dependency-sensitive contexts.

**Do:** Add tests where another hypothesis depends on the mutated local declaration and verify behavior remains correct.
**Don't:** Validate context-mutating tactics only on independent hypotheses.

## `optParams` for Optional Arguments; Trailing Position

Optional arguments in tactic helper APIs must use `optParams` and appear at the end of the parameter list.

## Section-Scoped State Must Be Restored

Tactic commands that modify section-scoped options must include tests verifying the option is restored after the section closes.

## Match Lean 3 Edge Behavior in Ports

When porting a tactic, read the implementation to understand edge cases. Test that the port matches Lean 3 behavior exactly.

## Name Hypotheses at Introduction Time

Prefer introducing explicit names when binders or induction hypotheses are created.

**Do:** Use binder naming in `intro` and `induction'` steps so hypothesis names are stable and meaningful.
**Don't:** Rely on `rename_i` to patch hidden names later in the proof.

## Prefer `split_ifs with h` Over Post-Hoc Renaming

When splitting conditionals, bind branch hypotheses at the split point.

**Do:** `split_ifs with h`
**Don't:** Run `split_ifs` and then patch names with `rename_i`

## Use Targeted `?_` Holes in `refine` and `convert` Proofs

When elaboration must solve some constraints immediately, mark only the goals you want as explicit holes.

**Do:** Replace only intended placeholders with `?_` and let Lean solve the rest eagerly
**Don't:** Leave all placeholders ambiguous and then debug accidental metavariable goals

## Split `have` and `obtain` When Placeholder Elaboration Is Fragile

Some `obtain` proof bodies handle placeholders unreliably.

**Do:** Build the witness-producing term in a prior `have`, then destruct it with `obtain`.
**Don't:** Keep brittle `obtain ... := by ... ?_ ...` bodies when placeholder goals fail to synthesize.

## Avoid Non-Terminal `simp` / `dsimp`

Use simplification as a finishing step, or make intermediate simplification explicitly scoped.

**Do:** Use `simpa`/`exact` to close, or use `simp only [...]` / `dsimp only` for a clearly bounded intermediate step.
**Don't:** Leave broad non-terminal `simp` / `dsimp` steps that hide what changed in the goal state.

**Reference (PR 8253, RemyDegenne):**
> "This `simp` does not close all goals, which makes it a non-terminal simp. Those are bad, because what simp does depends on which lemmas are tagged simp in the whole library. ... replace all non-terminal simp by `simp only` (use `simp?` and replace with the suggestion)."

## Use `←` Arrows Inside `rw` Not `symm`

When rewriting with an equality that needs to be applied in reverse direction, use the `←` arrow syntax inside `rw` rather than `symm`.

**Do:** `rw [← Iio_union_Icc_eq_Iic hzy, lintegral_union measurableSet_Icc]`
**Don't:** `rw [h.symm, ...]` when `← h` suffices

**Rationale:** The `←` arrow is more compact and directly expresses intent.

**Reference (PR 8253, RemyDegenne):**
> "We use arrows instead of `symm` inside of `rw`."

## One Tactic Per Line

Write one tactic per line, except when closing trivial goals.

**Do:**
```lean
intro x hx
split_ifs with h
· rfl
```
**Don't:** Multiple tactics on one line when they do different things.

**Reference (PR 8253, RemyDegenne):**
> "Please use only one tactic per line, unless you are closing a trivial goal in one line."

## `contrapose!` Then `assumption` for Negation-Heavy Proofs

When a proof involves negations, `contrapose!` followed by `assumption` is cleaner than multiple contraposition steps.

**Do:** `contrapose! h; assumption`
**Don't:** Multiple manual contraposition and `simp` steps

**Rationale:** `contrapose!` simplifies negations automatically.

**Reference (PR 8253, RemyDegenne):**
> "`contrapose!` will simplify the negations. Then, `assumption` is able to close the goal."

## Use `ae_of_all` for Proving A.E. Equalities

When proving an a.e. equality where the predicate holds everywhere, `ae_of_all` is the clean idiomatic form.

**Do:** `ae_of_all _ (fun x ↦ by simp [exponentialPdf_of_neg hx])`
**Don't:** Separate `have` + `filter_upwards` when the predicate holds everywhere trivially

**Reference (PR 8253, RemyDegenne):**
> "`ae_of_all _ (fun _ ↦ ...)` pattern for proving a.e. equalities."

## Remove Trailing `;` at End of Line

A semicolon at the end of a tactic line (not followed by another tactic on the same line) does nothing — remove it.

**Do:** `ext x` — clean, no trailing semicolon
**Don't:** `ext x ;` — the `;` has no effect

**Reference (PR 8253, RemyDegenne):**
> "A `;` at the end of a line does not do anything. You should remove them everywhere."

## Use `Interval` Notation (`Iic`, `Iio`, `Icc`) Over Explicit Set Builders

In measure theory and analysis, prefer interval notation over explicit set comprehensions.

**Do:** `∫⁻ x in Iic y, f x`, `∫⁻ x in Icc z y, f x`
**Don't:** `∫⁻ x in {x | x ≤ y}, f x`

**Rationale:** Interval notation is more readable and composes better with library lemmas.

**Reference (PR 8253, RemyDegenne):**
> "Why not use the intervals `Ixx` here as well?"

## Use `restrict` Not `restrictₗ` for Measure Restriction

When restricting a measure to a set, use `restrict` (the measure restriction operator), not `restrictₗ` (the linear map restriction operator).

**Do:** `volume.restrict {x | x ≥ 0}`
**Don't:** `volume.restrictₗ {x | x ≥ 0}` — `restrictₗ` is for linear maps

**Reference (PR 8253, RemyDegenne):**
> "`restrictₗ` is not the standard way to talk about restriction of a measure (it's the restriction as a linear map). use `restrict`."

## Use `lt_succ_self` Not `lt.base` for `n < n + 1`

When referring to `n < n + 1`, use `lt_succ_self` rather than `lt.base`.

**Do:** `exact lt_succ_self`
**Don't:** `exact lt.base` — less descriptive name

**Rationale:** `lt_succ_self` directly communicates the mathematical content.

**Reference (PR 8252, ericrbg):**
> "I've never seen `lt.base` used; is there a better lemma for it?"

## Avoid `unfold` When `rw`/`simp` Suffices

Don't use `unfold` as a separate step when `rw` or `simp` can apply definitions directly.

**Do:** `rw [exponentialCdfReal, cdf_eq_toReal]; simp only [expMeasure, measurableSet_Iic, withDensity_apply]`
**Don't:** `unfold exponentialCdfReal; rw [cdf_eq_toReal]; ...` — separate unfold step is unnecessary

**Reference (PR 8253, RemyDegenne):**
> "`unfold` is useful for you when writing the code, but the `refine` tactic on the next line does not need it."

## Avoid Non-Terminal `simp` / `dsimp`

Use simplification as a finishing step, or make intermediate simplification explicitly scoped.

**Do:** Use `simpa`/`exact` to close, or use `simp only [...]` / `dsimp only` for a clearly bounded intermediate step.
**Don't:** Leave broad non-terminal `simp` / `dsimp` steps that hide what changed in the goal state.

## Prefer `simp?` Output for Mid-Proof Simplification

When simplification is needed mid-proof, keep the rewrite set explicit.

**Do:** Replace broad mid-proof simplification with `simp?`-suggested `simp only` lemmas.
**Don't:** Leave open-ended `simp` calls in intermediate proof steps.

## Avoid Pipeline Chains in Proof Terms

Proof terms should stay readable in left to right elaboration order.

**Do:** Use named intermediate terms or direct combinator composition without long pipeline chains.
**Don't:** Build long proof terms with repeated `|>` usage.

## Avoid `rfl` on Complex Coercion Goals; Use `dsimp` Instead

When a `rfl` proof times out on coercion-heavy goals (e.g., structure projections, `CoeSort`), switch to `dsimp`.

**Do:** `by dsimp` or `dsimp only [...]` for coercion unfolding goals
**Don't:** `rfl` on goals involving structure coercions, quotients, or `CoeSort` projections — it can timeout after minutes

**Evidence:** `SetLike.coe_injective rfl` timed out after ~8 minutes on PR 2790; `by dsimp` closed it instantly. kmill's analysis showed `rfl` was triggering expensive `whnf` on `coe_restrictScalars` and `Algebra.coe_top`. jcommelin: "It's somewhat concerning that `rfl` doesn't time out (I wonder whether it gets to the kernel or not?)."

## Use `filter_upwards [..] with ...` to Handle Filter Conjunctions

`filter_upwards [h₁, h₂, ...] with ...` is the standard idiom for working with filter conditions in mathlib, especially in topology/measure theory.

**Do:** `filter_upwards [h₁, h₂] with x hx₁ hx₂`
**Don't:** `Eventually.and` or `inter_mem h₁ h₂` patterns

**Example (PR 6047):** `filter_upwards [em (δ ≠ 0), htE] with δ x_nonzero hxE`

**Reason:** `filter_upwards` abstracts the conjunction of filter conditions cleanly and produces more readable proofs. It is the idiomatic mathlib4 filter handling idiom.

## Unfold Function Composition Explicitly in Rewrite Steps

When a rewrite depends on function-composition unfolding, make that unfolding explicit.

**Do:** Use `simp_rw [Function.comp]` (or another explicit rewrite) before finishing the step.
**Don't:** Use opaque `rfl`-only closing steps when the real intent is composition unfolding.

## Keep `erw` Spans Minimal and Typed

Use `erw` as a narrow fallback for unavoidable definitional-equality boundaries.

**Do:** Prefer typed `rw` steps with explicit arguments such as `(x := ...)`, plus `comp_apply` or `dsimp` normalization, then keep any remaining `erw` local to one rewrite.
**Don't:** Write long `erw` chains when explicit typed `rw` steps can make the rewrite boundary clear.

## Tune `aesop` Rule Penalties in Rule Sets

When broad and specific automation lemmas compete, explicitly set penalties so search order matches proof intent.

**Do:** Assign higher penalties to broad lemmas and lower penalties to specialized lemmas in the same `rule_sets` family.
**Don't:** Keep all competing rules at default penalty when `aesop` repeatedly chooses unstable paths.

## Use Explicit Automation Attributes for Reusable Measurability Paths

For reusable measurability and strong-measurability lemmas, declare the intended automation entrypoint directly.

**Do:** Add explicit `@[measurability]` or `@[aesop ... (rule_sets [...])]` attributes on canonical lemmas used across files.
**Don't:** Rely on incidental unfolding or local ad hoc hints to make automation succeed.

## Split Combined `simp` Bridge Lemmas into Directional Aux Lemmas

If a combined conjunction/disjunction theorem is not a good `@[simp]` target, keep it non-simp and expose directional simp lemmas.

**Do:** Keep the core combined lemma plain, then add separate left/right `@[simp]` auxiliary lemmas.
**Don't:** Force a bundled conjunction/disjunction theorem into `@[simp]` when `simpNF` or rewrite behavior is poor.

## Keep `simps` Semantics Instead of Replacing with Ad Hoc `simp` Patches

When projection lemmas are part of the API, preserve `simps` behavior and repair configuration.

**Do:** Fix `simps` projection configuration or use explicit `simps!` projections when default generation fails.
**Don't:** Replace failing `simps` behavior with unrelated `@[simp]` patches that change the generated projection surface.

## Use `aesop_cat` for Proposition Automation in Category Ports

Category-port cleanup should replace legacy proposition automation with the current tactic.

**Do:** Replace legacy `obviously` or `tidy` proposition automation with `by aesop_cat` where that closes the goal.
**Don't:** Keep legacy proposition automation markers once `aesop_cat` is available.

## Auto-Param Tactic Wrappers Must Be Terminal

Tactic wrappers used by auto-params must fail fast when they do not close goals.

**Do:** Set wrapper options such as `terminal := true` for auto-param tactics.
**Don't:** Run nonterminal automation in auto-param paths.

## Keep Nonterminal Wrappers as Explicit Exploration Tools

Nonterminal variants are useful for local debugging and tactic exploration only.

**Do:** Provide clearly named exploratory variants such as `*_nonterminal` and keep warning text next to their declaration.
**Don't:** Make nonterminal variants the default automation path for stable library proofs.

## Benchmark Global Aesop Case Rules Before Merge

Global `cases` rules on common types can slow unrelated proof search.

**Do:** Run benchmark checks before merging new global Aesop case rules.
**Don't:** Add global case rules without checking cross-file performance impact.

## Configure Category Automation with Local `aesop` Rule Attributes

**Do:** Use local `attribute [aesop ... (rule_sets [CategoryTheory])]` declarations when `aesop_cat` needs category-specific case rules in one file or section.
**Don't:** Restore removed legacy automation tactics or broaden global automation rules when only local category automation is needed.

## Validate Instance-Sensitive Rewrite Steps Before Applying Them

**Do:** Check that the inferred theorem type is definitionally equal to the target expression before applying a rewrite generated with inferred instances.
**Don't:** Apply inequality-negation rewrites blindly when multiple order instances can elaborate to different expressions.

## Use Focused Branches for Non-Closing `tfae_have` Steps

**Do:** Write each `tfae_have` proof in a focused branch such as `· rw [...]` or `· exact ...`, and keep one consistent focused style in the block.
**Don't:** Chain non-closing steps inline when they can leave side goals or mix focused and unfocused styles in the same `tfae` proof.

## Use Explicit Terms for Data Fields

Data-valued structure fields should be filled explicitly, not by proposition-oriented automation.

**Do:** Write explicit constructor terms for data fields when automation is aimed at proposition goals.
**Don't:** Depend on proposition-focused automation to fill data fields indirectly.

## Avoid Proof-Only Simplification Churn

Proof irrelevance means many proof-object simplifications add noise without changing theorem behavior.

**Do:** Keep proof scripts focused on semantic goals and remove proof-object simplification steps that do not improve robustness.
**Don't:** Add or keep `simp` steps whose only effect is rewriting proof terms under proof irrelevance.

## Use `let` for Data and `have` for Propositions

Term-level values should be introduced with term-level binders.

**Do:** Use `let` for data values such as morphisms, isomorphisms, and explicit constructions.
**Don't:** Use `have` for data values when no proposition is being asserted.

## Preserve Error Attribution in Generated Tactic Scripts

Generated tactics should keep branch-level source locations and explicit goal ownership.

**Do:** Wrap generated syntax in `withRef` and use named `case` branches for multi-goal refinement.
**Don't:** Use broad chained scripts that blur which generated branch produced an error.

## Keep Monadic Syntax Minimal

Monadic code should use control-flow keywords only when control flow is present.

**Do:** Use direct expression forms for single-step monadic branches.
**Don't:** Add `do` with trailing `return` when there is no branching or sequencing need.

## Keep Aesop Case Rules Local Unless Benchmarked Global

Case-rule scope should match demonstrated need.

**Do:** Add `aesop` case rules with local scope when they are only needed for a local port.
**Don't:** Promote case rules to global rule sets without benchmark evidence and cross-file demand.

## Prefer Dynamic `let` Setters in Tactic Metaprograms When Available

When implementing tactic commands that modify state, prefer dynamic `let mut` setter variants when available.

**Do:** `let replaceResult ← goal.replaceLocalDecl f r.result.eNew r.result.eqProof`
**Don't:** Directly mutating fields without using the available setter abstraction

**Reason:** Dynamic setter versions are easier to reason about since they encapsulate state updates. PR 6088.

## `withMCtx` in MetaM: ListM Does Not Checkpoint Metacontext

In `MetaM` blocks involving `ListM`, use `withMCtx` since `ListM` does not checkpoint the metacontext.

**Do:** Use `withMCtx r.mctx` to capture the metacontext before operations; use `setMCtx` (not `withMCtx`) when in `!` mode
**Don't:** Assume the metacontext is checkpointed automatically by `ListM`

**Add explanatory comments** when the metacontext handling is non-obvious. PR 6088.

## Use `addMessageContext` When Passing Messages to `addSuggestion`

When generating suggestions in tactic metaprograms, wrap messages with `addMessageContext` so they retain their local context.

**Do:** Ensure messages passed to `addSuggestion` have local context via `addMessageContext`
**Don't:** Pass raw messages that have lost their local context

**Reason:** Without `addMessageContext`, error messages and suggestions become unhelpful to users. PR 6088.

## Use `withReducible` for `computeRfl` and `evalTactic` Calls

When implementing rewrite or tactic evaluation, use `withReducible` before `computeRfl` and `evalTactic` calls.

**Do:** `def RewriteResult.computeRfl (r : RewriteResult) : MetaM RewriteResult := withReducible do`
**Don't:** Call `evalTactic` or `computeRfl` without `withReducible`

**Also:** Do not update the `mctx` to the post-`rfl` state in `computeRfl` — this captures temporary metavariables from `mkFreshExprMVar`. PR 6088.

## Prefer Named-Argument Calls Over Placeholder Argument Chains

When explicit argument control is needed, use named arguments to keep terms readable and robust.

**Do:** Use named-argument forms such as `map (argname := i)` and `f (arg := value)`.
**Don't:** Use long explicit applications with many placeholder underscores.

## Set Explicit Priorities on Competing `@[ext]` Lemmas

When multiple extensionality lemmas can solve the same goals, make ordering explicit.

**Do:** Add explicit priorities such as `@[ext high]` or `@[ext 1100]` for the preferred primary extensionality lemma.
**Don't:** Leave competing `@[ext]` lemmas at default priority and rely on declaration order.

## Test Tactic Output Shapes with Guard Assertions

For tactics that transform goals or create hypotheses, test the generated expressions directly.

**Do:** Add `guard_hyp` and `guard_target` tests for expected post-tactic expressions.
**Don't:** Validate tactic behavior using only success or printed suggestion text.

## Prefer `simpa using` Over Binder Plus `exact` Scaffolding

When a goal closes by simplification of an existing term, keep the proof step direct.

**Do:** Use `simpa using h` or `simpa using f x` for simplification-only closure.
**Don't:** Add extra `intro` or `exact` scaffolding when `simpa using` closes the same goal.

## Scope `attribute [-simp]` Edits and Verify Restoration

Simp-attribute edits for local proof repair should stay local and should not leak globally.

**Do:** Apply `attribute [-simp]` in the smallest local section and verify expected simp behavior outside that scope.
**Don't:** Disable simp lemmas globally to fix one local proof.

## Pass Explicit Arguments to `rw` When Pattern Matching Is Ambiguous

When rewrite matching fails on metavariable-heavy goals, remove ambiguity in the rewrite call.

**Do:** Pass explicit rewrite arguments or instantiate key parameters before `rw`.
**Don't:** Leave ambiguous rewrite holes and compensate with broad cleanup tactics.

## Finishing Tactics Must Not Leak Goals

Closing tactic APIs must behave as true finishers.

**Do:** Implement finishers as `MetaM Unit` and run them through finishing wrappers that report unsolved goals.
**Don't:** Expose closing tactics with goal-list return types that can silently leave pending goals.

## Separate Multi-Goal Scripts with `·` Bullets

When one proof step creates multiple goals, each branch should be explicit.

**Do:** Put each branch on its own line with `·`.
**Don't:** Keep multi-branch scripts compressed into one semicolon chain.

Metavariable-pattern rewrite failures should be fixed by instantiating rewrite-lemma arguments.

**Do:** Supply explicit arguments in rewrites such as `rw [← types_comp_apply (F.map _) (F.map _)]` when plain `rw` fails on metavariable patterns.
**Don't:** Leave unresolved rewrite TODOs when explicit argument instantiation resolves the rewrite.

## Use `conv` Plus `rw` When `simp_rw` Is Unstable

When `simp_rw` times out or rewrites too broadly, switch to targeted rewrites.

**Do:** Use `conv` with explicit `rw` at the intended subterm when `simp_rw` is unstable.
**Don't:** Keep broad `simp_rw` calls that repeatedly timeout or hide the rewritten subexpression.

## Fail Tactics on No Progress

**Do:** Make tactics fail with a no-progress error when no lemma or rule applies.
**Don't:** Let tactics succeed silently when the goal state is unchanged.

## Test No-Progress Error Paths

**Do:** Add `success_if_fail_with_msg` tests for no-progress and no-applicable-lemma paths.
**Don't:** Test only successful tactic paths while leaving error messaging unverified.

## Prefer Local `ext` Priority Tuning Over Manual `ext` Calls

When the wrong extensionality lemma fires first, fix priority instead of patching proof bodies.

**Do:** Adjust local `ext` priorities when needed so the intended extensionality lemma fires first.
**Don't:** Repeat manual `ext` lemma calls when a local-priority fix resolves the issue.

## Filter Low-Value Injectivity Rewrites in Rewrite-Suggestion Tactics

Rewrite-suggestion tactics should prioritize actionable rewrites.

**Do:** Exclude injectivity-only artifacts such as `injEq` from suggestion sets when they are not useful rewrites.
**Don't:** Flood `rw?`-style output with low-value injectivity rewrites.

## Comparator Normalization Must Cover `≠` and Track Order Requirements

Comparison-normalization helpers should handle all supported relations explicitly.

**Do:** Normalize `<`, `≤`, `=`, `≠`, `≥`, and `>` and track whether the generated proof needs an order structure.
**Don't:** Assume ordered comparisons only and break tactic support on disequality goals.

## Drop `elab_as_elim` When It Blocks Recursor Inference

**Do:** Remove `elab_as_elim` and pass explicit recursor fields when `apply` no longer infers induction data.
**Don't:** Keep `elab_as_elim` in place when it causes recurring elaboration failures in standard induction calls.

## Keep Transformer Run Equalities Out of Broad Simp Eta Reduction

**Do:** Add constructor-style wrappers such as StateT.mk or ReaderT.mk and place simplification lemmas on those wrappers.
**Don't:** Mark run-projection equalities as global simp lemmas when eta reduction would erase transformer structure.

## Add Axiom-Freedom Regression Tests for Choice Removal

**Do:** Add executable checks such as `#guard_msgs in #print axioms ...` when refactoring tactics to remove `Classical.choice` dependencies.
**Don't:** Merge choice-removal refactors without a regression test that validates the new axiom footprint.

## Preserve Canonical Simp Lemmas with Priority Tuning

**Do:** Keep canonical simp lemmas and raise their priority with attributes such as `@[simp high]` when a broader simp lemma fires first.
**Do not:** Remove canonical simp attributes when the issue is simplifier precedence rather than incorrect statement shape.

## Register Tactic-Specific Simplification in Local Aesop Rule Sets

**Do:** Register tactic-helper lemmas with local attributes such as `@[aesop norm simp (rule_sets [Restrict])]` when they serve one automation pipeline.
**Do not:** Promote tactic-specific helper lemmas to the global simp set when their utility is limited to a local tactic rule set.

## Use `choose` for Indexed Witness Extraction

**Do:** Use `choose` to extract families of witnesses from statements of shape `∀ a, ∃ b, ...`.
**Do not:** Hand-build deep nested witness terms with repetitive `use` chains when `choose` gives the same structure directly.

## Prefer Terminal `exact` Over Decorative Closing Scaffolding

**Do:** Use direct terminal steps such as `exact ...` for goal-closing lines after structure is established.
**Do not:** Keep extra `refine` or decorative bullet scaffolding on final lines that already close the goal.

## Use `dsimp only` When `apply_fun` Can't See the Goal Structure

When `apply_fun` or `congr` fails to apply because the goal doesn't "look like" the expected relation, use `dsimp only` to normalize the goal first.

**Do:** `dsimp only` before `apply_fun` to let it see that the goal is an equality.
**Don't:** Keep failing `apply_fun` calls without first checking if `dsimp only` would help.

**Note:** This is a workaround for a known bug/limitation in `apply_fun`. If the pattern recurs, consider filing a bug report. (PR 3466)

## Use `simp only [...]` When `simp` Can't Find Expected Lemmas

When `simp` fails to apply lemmas that should be present (e.g., `WithBot.coe_lt_coe`), specify the lemmas explicitly with `simp only [...]`.

**Do:** `simp only [WithBot.coe_lt_coe, other_lemma]`
**Don't:** Keep failing `simp` calls when `simp only` with explicit lemmas works.

(PR 3967: `simp_rw [WithBot.coe_lt_coe]` not firing → use explicit `simp only`)

## `contrapose!` Is Fragile; Use `contrapose` + `simp` Instead

When `contrapose! this` fails (especially in ports where `contrapose` behavior changed), split it:

**Do:** `contrapose h; simp only [...]`
**Don't:** Keep failing `contrapose!` when the split version works.

(PR 3671)

## When `obtain` Placeholder Bodies Fail, Use `have` + `obtain`

If `obtain ⟨s, ⟨..., ?_⟩⟩ := by refine ...` fails because placeholder goals don't synthesize, build the term in a `have` first:

**Do:**
```
have := zorn_subset ... (produces term with metavars)
obtain ⟨s, ⟨..., ?_⟩⟩ := this
```
**Don't:** Keep `obtain ... := by refine ... ?_ ...` when elaboration fails.

This separates term construction (in `have`) from destructuring (in `obtain`). (PR 3588)

## `simp only [← lemma1, lemma2, Function.comp, Equiv.apply_symm_apply]` When `simp` Times Out

Lean 4's `Function.comp` is no longer reducible in the same way. When `simp` fails to apply composition lemmas, use explicit `simp only [...]` with the needed lemmas.

**Do:** `simp only [← dotProduct_comp_equiv_symm, Function.comp, Equiv.apply_symm_apply]`
**Don't:** Use bare `simp` when composition-related rewrites time out.

(PR 3443)

## Use `haveI` for Explicit Typeclass Annotation

When typeclass inference needs a hint to find a specific instance, use explicit `haveI : InstanceName := ...` rather than relying on TC search finding it eventually (which can timeout).

**Do:** `haveI : FiniteDimensional K V := by infer_instance`
**Don't:** Rely on TC search timing out before finding `FiniteDimensional` instances.

**Also:** `haveI` can prevent heartbeat timeouts when TC search goes haywire. Short-cut instance declarations (prop instances with `letI`) can also speed up synthesis. (PR 3466, PR 3806)

## `letI` as a Short-Cut Instance Declaration Speedup

Adding `letI : SMul (R ⧸ I) (R ⧸ I) := Mul.toSMul _` as a prop instance before an instance declaration makes TC search nearly instantaneous instead of timing out.

**Do:** Use `letI` for short-cut prop instances in instance declarations to avoid heartbeat hacks.
**Don't:** Use `set_option maxHeartbeats` workarounds when a `letI` short-cut solves the problem.

(PR 3806)

## `letI` Over `haveI` for Prop Instances in Declarations

When declaring a prop instance inline, prefer `letI` over `haveI`.

**Do:** `letI : FiniteDimensional K V := inferInstance` — short-cut prop instance in declaration
**Don't:** `haveI : FiniteDimensional K V := inferInstance` when the instance is purely prop-level

**Rationale:** `letI` is more idiomatic for prop instances that are purely for TC inference speedups, while `haveI` is for instances that need to be available as local hypotheses.

**Reference (PR 8249, eric-wieser):**
> "`letI e := Finset.union s t h` would probably reduce more nicely"

## `piUnique` Over `piSubsingleton` When `Unique` Applies

When a Pi type has a unique element, prefer `piUnique` (based on `Unique`) over `piSubsingleton`.

**Do:** `piUnique [Unique α] (β : α → Sort*) : (∀ i, β i) ≃ β default` — `uniqueElim` is the canonical elimination term
**Don't:** `piSubsingleton` when `Unique` is available — `subsingletonElim i` is less direct

**Rationale:** `piUnique` is more natural when the index type has a `Unique` instance, and `uniqueElim` is the canonical elimination, which is cleaner than unfolding the subsingleton equivalence.

**Reference (PR 8249, fpvandoorn):**
> "I think that stating it for `Unique` is more natural than for a subsingleton type with an element."
> "`piSubsingleton_symm_apply` was bad, since it would unfold the equivalence to a very ugly expression with casts. (for `piUnique` that is hidden behind the function `uniqueElim`)."

## `to_additive existing` When the Additive Declaration Already Exists

When porting with `to_additive` fails because the additive declaration already exists, use `to_additive existing ExistingName` instead of removing the alignment.

**Do:** `attribute [simp, to_additive existing map_zero] map_one_eq_zero`
**Don't:** Delete `to_additive` attributes when they fail due to existing declarations.

(PR 3449)

## Use `·` (Dot) for Non-Closing Tactics; Consistency Over One-Style

Use `·` bullet for tactics that don't always close the goal (e.g., `rw`, `simp only`). For closing tactics (`exact`, `rfl`, `decide`), dot is optional.

**Do:** `· rw [h]; simp [h']` — `rw` doesn't close, so `·` is appropriate
**Don't:** `· exact h` — `exact` always closes, dot is unnecessary (though acceptable for consistency)

**Rationale:** Dot notation marks that a tactic may leave subgoals. Using it consistently everywhere is also acceptable. The key insight: `exact` closes the goal, `rw` doesn't necessarily. (PR 4493)

## `Classical` vs `Classical!` Affects Instance Inference

`classical!` unfolds `Classical.choice` and can prevent unwanted `DecidableEq` instances from being inferred.

**Do:** Use `classical!` instead of `classical` when the broader TC search causes timeouts or unwanted instances
**Don't:** Use `classical` blindly; it can pull in unwanted `DecidableEq` instances

**Example (PR 4420):** Replacing `classical` with `classical!` in lemmas resolved `DecidableEq` inference issues.

## Combine Non-Terminal Simp Only When No Dependency Conflict

Non-terminal `simp` calls can be combined when the earlier `simp` doesn't create goals that prevent the later lemmas from firing.

**Do:** Combine `simp [a]`, `simp [b]` into `simp only [a, b]` when no dependency conflict
**Don't:** Combine when `snorm` must be used before `edist_eq_coe_nnnorm` — combine only when safe

**Reference (PR 4383):** Non-terminal simps should be combined when dependencies allow; otherwise document the conflict.

## Use `deriveNat` for Numerals in `norm_num` Extensions

The canonical way to get a numeral expression in `norm_num` extensions is `deriveNat`, which handles definitional equality correctly.

**Do:** Use `deriveNat` for numeral terms in norm_num extensions
**Don't:** Build numerals manually with `expr` manipulation when `deriveNat` suffices

**Why:** Definitional equality matters for performance — when `n` appears in types like `Fin n`, definitional equality affects elaboration speed. (PR 4036, PR 4350)

## `Classical` + `DecidableEq` Explicitly Rather Than `Classical` Alone

When `classical` pulls in unwanted instances, pass explicit typeclass arguments or use `classical!`.

## Avoid `repeat'` in Typeclass-Heavy Proofs

`repeat'` can cause typeclass instance inference to get stuck or loop.

**Do:** Use explicit recursion or targeted `iterate` instead of `repeat'` when typeclasses are involved
**Don't:** Use `repeat'` for complex typeclass instances

**Reference (PR 4206):** `repeat'` causing typeclass instance stuck issues.

## Use `Classical!` to Avoid TC Instance Timeouts

**Do:** Use `classical!` when TC search times out due to `DecidableEq` or similar instances
**Don't:** Use `set_option maxHeartbeats` workarounds when `classical!` solves the problem

**Reference (PR 4420):** `classical` → `classical!` resolved instance inference.

## `show Term from` for Explicit Type Casting in Term Mode

When elaborating a term that needs an explicit cast, use `show ... from ...`.

**Do:** `show ℂ → ℝ from (fun x ↦ ℝ) z` — explicit casting
**Don't:** Rely on implicit coercion when `show ... from` makes intent clear

**Reference (PR 4412):** "added `show ... from` in order to cast the function from `(z : ℂ) → (fun x ↦ ℝ) z` to `ℂ → ℝ`"

## `aesop_cat` for Category Theory Proposition Automation

Replace legacy `obviously` or `tidy` automation with `aesop_cat` in category theory ports.

**Do:** `by aesop_cat` for closing proposition goals in category theory
**Don't:** Keep legacy `obviously` or `tidy` proposition automation

## `simpa` vs `simp` Efficiency: Use `simpa` When Closing

When a `simp` lemma can close the goal efficiently, use `simpa` for clarity.

**Do:** `simpa [mul_comm, add_assoc]` — cleaner than `simp [mul_comm, add_assoc]`
**Don't:** Use broad `simp` when `simpa` with explicit lemmas is sufficient

**Why:** `simpa` applies `simp` then closes with `assumption`, making the intent clear. (PR 4445)

## Use `calc` for Structured Inequality Proofs

`calc` gives readable structure for multi-step calculations.

**Do:** `calc a ≤ b := h₁ ... ≤ c := h₂ ...`
**Don't:** Write manual multi-step inequality chains without `calc` structure

**Reference (PR 4127):** "Can golf this with `calc`" — `calc` over manual reasoning.

## `exists_eventually_atTop` as a Reusable Toolkit Lemma

When a proof needs `∃ b, ∀ᶠ a in atTop, r a b` ↔ `∀ᶠ a₀ in atTop, ∃ b, ∀ a ≥ a₀, r a b`, use the reusable `exists_eventually_atTop` lemma instead of local casework.

**Do:**
```lean
rw [isBigO_atTop_iff_eventually_exists, ← eventually_congr]
exact exists_congr fun a ↦ .symm <| forall_ge_of_monotone_exists hP
```

**Don't:** Re-prove this equivalence inline in every lemma.

**Reference (PR 6198):**
> "you should add `lemma exists_eventually_atTop {α} [SemilatticeSup α] [Nonempty α] {r : α → β → Prop} : (∃ b, ∀ᶠ a in atTop, r a b) ↔ ∀ᶠ a₀ in atTop, ∃ b, ∀ a ≥ a₀, r a b`"

## `lt_trichotomy` for Case Analysis on Linear Orders

When a lemma requires case analysis on `a < b`, `a = b`, `a > b`, prefer `lt_trichotomy a b` over chained `lt_or_eq_or_gt` + `rcases`.

**Do:**
```lean
rcases lt_trichotomy b 0 with hb | rfl | hb
```
**Don't:** `rcases lt_or_eq_or_gt b 0 with h | rfl | h` when `lt_trichotomy` gives a tighter result.

**Reason:** `lt_trichotomy` directly produces the three mutually exclusive cases without extra disjunction machinery. PR 6140.

## `open Classical in` Only for `def`s; Use `classical` Tactic for `theorem`s

`open Classical in` at the statement level is deprecated; use explicit `[DecidableEq]` arguments or `classical` in the proof body.

**Do (for definitions):**
```lean
def myDef [DecidableEq α] [DecidableEq β] (f g : WithLp 0 (α × β)) : ℕ := ...
-- or, if the classical decidability is needed in the body:
open Classical in
def myDef (f g : WithLp 0 (α × β)) : ℕ := ...
```

**Do (for theorems):**
```lean
theorem myThm [DecidableEq α] [DecidableEq β] (f g : WithLp 0 (α × β)) : ℕ := by
  classical
  simp only [dif_pos rfl]
```

**Don't:** Put `open Classical in` on a theorem's statement line.

**Reference (PR 6136):**
> "`open Classical in` shouldn't be used for lemmas: ... `[DecidableEq α] [DecidableEq β]` ... the statement doesn't need the `Classical`."

## `classical simp only [...]` When Classical Reasoning Is Needed in `simp`

When a `simp` call requires classical decidability, use `classical simp only [...]` at the start of the proof rather than `open Classical in` at the statement level.

**Do:**
```lean
theorem prod_edist_eq_card [DecidableEq α] [DecidableEq β] (f g : WithLp 0 (α × β)) :
    edist f g = (if f.fst = g.fst then 0 else 1) + (if f.snd = g.snd then 0 else 1) := by
  classical
  simp only [dif_pos rfl]
```

**Reference (PR 6136):**
> "you will have to fix the proof" — the suggested fix was to move classical reasoning from statement to proof body.

## Use `[DecidableEq]` Arguments Rather Than `Classical.decidableEq` Field

When a definition needs decidable equality on a type, add explicit `[DecidableEq α]` arguments rather than relying on `Classical.decidableEq` in the structure.

**Do:** `[DecidableEq α] [DecidableEq β]` as explicit arguments
**Don't:** `Classical.decidableEq` as a field in a structure or theorem statement

**Reference (PR 6136):** Reviewer (eric-wieser) required adding explicit `[DecidableEq α]` arguments so that the `Classical` namespace was not needed at the statement level.

## `suffices` + `· simpa` for Structured Multi-Case Proofs

When a proof needs to establish multiple cases and close each with `simp`, use `suffices` with bullet-separated `simpa` calls rather than chaining `simp` calls.

**Do:**
```lean
suffices : new_goal
· simpa using h₁
· simpa using h₂
```
**Don't:** Multiple separate `simp` invocations without explicit `suffices` framing.

**Reference (PR 6118, PR 6120):**
> "Those are presumably simp lemmas, so you may increase readability a bit using the: `suffices : new goal · simpa` idiom."

## `gcongr` with `·` for Monotone Composition Proofs

When proving inequality chains involving monotone functions, `gcongr` with dot bullets gives cleaner structure than explicit `calc` when the steps are applications of monotone functions.

**Do:**
```lean
refine tendsto_exp_atBot.comp <| (tendsto_const_mul_atBot_of_neg ?_).mpr tendsto_id
exact (log_neg_iff hb).mpr hb₁
```
**Don't:** Long `calc` chains when each step is `gcongr`-closeable.

**Reference (PR 6140):** `gcongr` + `·` pattern for composing `tendsto` proofs.

## `lt_trichotomy` for Case Analysis on Linear Orders

**Confirmed by PR 6203.** `lt_trichotomy` confirmed as preferred over `lt_or_eq_or_gt` in Nobeling proof review (jcommelin suggested `rcases lt_trichotomy b 0 with hb | rfl | hb`).

## `split_ifs with h` Binds Branch Hypotheses at Split Point

When splitting conditionals, use `split_ifs with h` to bind branch hypotheses immediately at the split point rather than patching names later.

**Do:** `split_ifs with hh hh' <;> aesop`
**Don't:** `split_ifs` followed by `rename_i` to patch hypothesis names

**Reference (PR 6286):** `split_ifs with hh hh' <;> aesop` used consistently throughout Nobeling proof.

## `suffices` + `· simpa` for Structured Multi-Case Proofs

**Confirmed by PR 6225 (RemyDegenne, ADedecker).** Multiple suggestions to use `suffices : ... · simpa` idiom for measure theory indicator lemmas.

## Avoid `contrapose!` in Ports; Use `contrapose` + `simp` Instead

`contrapose! this` is fragile in Lean 4 ports where `contrapose` behavior changed. Split it:

**Do:** `contrapose h; simp only [...]`
**Don't:** Keep failing `contrapose!` when the split version works.

**Reference (PR 6286):**
> "We can just intro them both at once" — reviewer rewrote `contrapose!` with explicit introduction.

## `cases` / `intro` Patterns: Prefer `rcases` / `rintro` in Lean 4

For new Lean 4 code, use `rcases` directly and `rintro` for introduction with pattern matching. Reserve `cases`/`intro` for compatibility contexts only.

**Do:** `rintro _ ⟨x, rfl⟩` for recursive intro with pattern matching
**Don't:** `intro x; cases x` when `rintro _ ⟨x, rfl⟩` closes in one step

**Reference (PR 6286):**
> "Apparently there is a difference between `intro` and `rintro`. I thought this was gone in Lean 4." — `rintro` handles recursive destructuring that plain `intro` doesn't.

## Use `·` Dot for Non-Closing Tactics; Consistency Over One-Style

Use `·` bullet for tactics that don't always close the goal (e.g., `rw`, `simp only`). For closing tactics (`exact`, `rfl`, `decide`), dot is optional.

**Do:** `· rw [h]; simp [h']` — `rw` doesn't close, so `·` is appropriate
**Don't:** `· exact h` — `exact` always closes, dot is unnecessary (though acceptable for consistency)

**Rationale:** Dot notation marks that a tactic may leave subgoals. Using it consistently everywhere is also acceptable. The key insight: `exact` closes the goal, `rw` doesn't necessarily. (PR 4493)

## Use `simp only [...]` When `simp` Cannot Close and Non-Terminal

When `simp` cannot close the goal and the simplification is intentionally bounded, use `simp only [...]` explicitly rather than leaving a non-terminal `simp`.

**Do:** `simp only [lemma1, lemma2]` when the goal remains open after simplification
**Don't:** Leave broad `simp` calls that do not close the goal and hide what lemmas fired.

**Reference (PR 6308):** Non-terminal `simp` should be made explicit with `only`.

## `by_contra` Is Overkill; Simpler Constructs Often Suffice

`by_contra` introduces a negation and can be more heavyweight than necessary for many proof patterns.

**Do:** Use direct reasoning such as `contrapose`, `push_neg`, or structured `intro` patterns when available.
**Don't:** Reach for `by_contra` automatically when simpler constructs close the goal.

**Reference (PR 6395, eric-wieser):**
> "`by_contra` seems heavy here; simpler constructs often suffice."

## Use `@[refl]` on the Canonical Reflexive Lemma, Not Just Any Reflexive Relation

When tagging a lemma with `@[refl]`, put it on the canonical reflexive lemma in the relevant namespace.

**Do:** `@[refl] lemma Derives.refl ...` — tag the specific `refl` lemma
**Don't:** Scatter `@[refl]` on multiple lemmas in the same namespace when only one is the canonical reflexive lemma.

**Reference (PR 6385, eric-wieser):**
> "`@[refl]` belongs on `Derives.refl` specifically."

## Use `namespace` Rather Than `open` for Defining Notation Scopes

When defining notation within a module, prefer `namespace ... end` blocks over `open` declarations for the notation scope.

**Do:** `namespace CFG` with `def transforms ... end CFG`
**Don't:** Use `open CFG` for defining notation — `namespace` provides better scoping.

**Reference (PR 6385, alexjbest):**
> "`namespace CFG` should be used rather than `open CFG`."

## For `Prop` Types in Type Signatures, Prefer Inductive Definitions Over `def`

When a `Prop`-valued type appears in a type signature and has multiple constructors or conditions, an inductive type is more reliable than a `def` with `iff`.

**Do:** Use an inductive type for `Prop`-valued types in signatures when the type has structure
**Don't:** Use `def Foo : Prop := ...` when the type needs constructor cases or has complex unification behavior

**Reference (PR 6385, JLimperg):**
> "Inductive types for `Prop`s in type signatures are more reliable than `def`s."

## Avoid `Set.piecewise'`; Use Inline `if/then/else` with Existing `dite` Lemmas

`Set.piecewise'` adds a wrapper definition when existing `dite` lemmas already cover the needed cases.

**Do:** Use `if h : condition then ... else ...` directly with existing `dite` lemmas
**Don't:** Define or use `Set.piecewise'` when inline conditional already works

**Reference (PR 6373, ADedecker):**
> "`Set.piecewise'` should be avoided in favor of `if ... then ... else` directly since existing `dite` lemmas already cover these cases."

## Use `#guard_msgs` for Simple Test Assertions

When testing that a command produces expected output, `#guard_msgs` gives cleaner, more direct output than wrapping assertions in `MetaM`.

**Do:** `#guard_msgs in #check foo` for simple output testing
**Don't:** Use complex `MetaM` wrappers when `#guard_msgs` suffices for the same assertion.

**Reference (PR 6333, eric-wieser):**
> "`#guard_msgs` gives a more readable output than `MetaM` for simple test assertions."

## Use Explicit `HMul.hMul` and `LE.le` for Performance in Rewrites

When rewriting with multiplication or order operators, using fully-explicit `@[hsimp]` lemmas (`HMul.hMul`, `LE.le`) can be faster than relying on default elaboration.

**Do:** Use `simp only [HMul.hMul, LE.le]` or explicit rewrites with these lemmas for performance-critical steps.
**Don't:** Let default elaboration resolve `*` and `≤` in ways that add heartbeat cost in tight loops.

**Reference (PR 6339, eric-wieser):**
> "Explicit `HMul.hMul` and `LE.le` for performance in rewrites."

## `where` Over `have` for Auxiliary Definitions

When introducing an auxiliary definition within a proof, prefer `where` syntax over `have` when the auxiliary is performance-related or structural.

**Do:** Use `where` block for auxiliary definitions
**Don't:** Use `have` for auxiliary definitions when `where` is cleaner and more idiomatic.

**Reference (PR 6318, eric-wieser):**
> "Using `where` is definitely nicer" for performance-related auxiliary definitions.

## `calc` Blocks Prefer Inline Proofs for Short Arguments

When a `calc` block has short, direct proof steps, inline the proof rather than using deferred `?_` holes.

**Do:** `calc a ≤ b := h₁; _ = c := h₂` — inline short proofs
**Don't:** `calc a ≤ b := ?_; _ = c := ?_` when the proofs are trivial one-liners.

**Reference (PR 6307, kim-em):**
> "For short calc block steps, inline proofs are often preferable to the `?eqn` style."

## Fix Non-Terminal `simp` with `simp only [...]` or `suffices ... by simpa`

When `simp` cannot close the goal and the simplification is intentionally bounded, make it explicit with `simp only [...]` or use the `suffices` idiom.

**Do:** `simp only [map, compContinuous_apply, ContinuousMap.coe_mk]` — explicit lemma list
**Don't:** Bare `simp` that doesn't close and hides what fired

**Reference (PR 6551, ocfnash):**
> "We have to squeeze this non-terminal `simp`": `simp only [map, compContinuous_apply, ContinuousMap.coe_mk]`.

## Use `obtain hle | hlt := le_or_lt` to Avoid `push_neg`

When proving `0 ≤ p ∨ p < 0`, prefer `obtain hle | hlt := le_or_lt 0 p` which directly produces the two cases without needing `push_neg`.

**Do:** `obtain hle | hlt := le_or_lt 0 p` — saves a `push_neg` step
**Don't:** `by_cases h : 0 ≤ p; · simp [h]; push_neg at h`

**Reference (PR 6583, eric-wieser):**
> "`obtain hle | hlt := le_or_lt 0 p` saves you having to `push_neg` later."

## Unindent Chained `by_cases` to Match `else if` Structure

When `by_cases` is chained (not nested), unindenting the branches to match the `else if` visual style improves readability.

**Do:**
```lean
by_cases h0 : n = 0
· rw [dif_pos h0, commProb_cons, commProb_nil, mul_zero]
· by_cases hn : 2 | n
  · rw [dif_neg hn, ...]
  · rw [dif_neg hn, ...]
```
**Don't:** Deeply indent all `by_cases` branches equally when they are chained alternatives

**Reference (PR 6582, eric-wieser):**
> "I think it's totally fine (or even preferable) to unindent chained `by_cases` here to match the `else if`s."

## Use `(h : condition).resolve_left` for Or-Proof Disposal

When an `Or` proof needs to assume one side is false, `(h : P ∨ Q).resolve_left` is cleaner than `or.resolve_left (h : P ∨ Q)`.

**Do:** `(h₀ x.prop).resolve_left` — cleaner than `or_iff_not_imp_left.mp (h₀ x.prop)`
**Don't:** `or.resolve_left` or `or_iff_not_imp_left.mp` when `.resolve_left` suffices

**Reference (PR 6589, ADedecker):**
> "A small trick: `(h₀ x.prop).resolve_left` ([Or.resolve_left](https://leanprover-community.github.io/mathlib4_docs/mathlib/Logic/Basic.html#Or.resolve_left)) is cleaner than `or.resolve_left`."

## Use `<;>` After `congr` to Specify Goals

When `congr` creates multiple goals, `<;>` explicitly distributes the subsequent tactic to all goals.

**Do:** `congr : 1 <;> aesop` — `congr` makes two goals; `<;>` applies `aesop` to both
**Don't:** Run `congr` and then apply a tactic to only the first goal without `<;>`

**Reference (PR 6598, ADedecker):**
> "The tactic `congr : 1` in my code generates two goals. The `<;>` combinator after it tells it to apply to both."

## `simp?` for Mid-Proof Simplification Review

When simplifying mid-proof and uncertain which lemmas fire, `simp? [...]` suggests the rewrite path without executing it.

**Do:** `simp? [h_wsum, not_le]` to see what lemmas would be used before committing to `simp only`
**Don't:** Run `simp` blindly when `simp?` would show the rewrite path

**Reference (PR 6598, ADedecker):**
> "`simp? [...]` tells you which lemmas are used, both from the set of simp lemmas and the manually provided ones."

## `←` Rewrite Direction: When to Use the Reverse Operator

In `calc` blocks and rewrites, the `←` arrow reverses the rewrite direction. Use it intentionally.

**Do:** `simp only [← one_add_one_eq_two]` — reverse direction to rewrite `2` to `1 + 1`
**Don't:** Use `←` without clear intent about which direction the rewrite should go

**Reference (PR 6583, sgouezel):**
> "There is a consensus that this is the preferred style." — `simp only [← one_add_one_eq_two]`.

## `simpa rw` Over `simp only` When Rewrites Are Needed Mid-Simplification

When the primary goal is simplification but some rewrites are also needed, `simpa rw [lemma]` is cleaner than separate `simp` + `rw`.

**Do:** `simp_rw [← sum_neg_distrib]` — works inside `simpa` context
**Don't:** Multiple separate `simp` and `rw` calls when `simp_rw` handles both

**Reference (PR 6583, sgouezel):**
> "`simp_rw [sub_eq_add_neg]` should be enough."

## `GaloisConnection.monotone_intro` Over Manual Introduction

When proving a Galois connection, use `GaloisConnection.monotone_intro` to build both monotonicity directions from the order conditions rather than writing both directions manually.

**Do:**
```lean
GaloisConnection.monotone_intro
  (fun _ _ ↦ vanishingIdeal_anti_mono)
  (fun _ _ ↦ zeroLocus_anti_mono)
  le_vanishingIdeal_zeroLocus
  zeroLocus_vanishingIdeal_le
```
**Don't:** Write both `le` and `ge` directions manually when `monotone_intro` captures the structure

**Reference (PR 6650, eric-wieser):**
> "The `GaloisConnection.monotone_intro` form is cleaner than manually writing both directions."

## `SetLike.ext fun _ => (and_true/trues).symm` for Kernel Projection Lemmas

When stating kernel projection equalities on product types, use `SetLike.ext fun _ => (and_true _).symm` (or `true_and _`) to prove the extensionality.

**Do:** `SetLike.ext fun _ => (and_true _).symm` for `ker (fst G G') = .prod ⊥ ⊤`
**Don't:** Use `Subgroup.ext'` or complex proofs when the projection equality follows directly from the universal property

**Reference (PR 6639, eric-wieser):**
> "The standard pattern is `SetLike.ext fun _ => (and_true _).symm` for these kernel projection lemmas."

## `simp only [...]` to Control Lemma Firing

When only specific lemmas should fire in a simplification step, use `simp only [...]` to exclude unwanted lemmas from the simpset.

**Do:** `simp only [Pi.smul_apply]` — avoids firing unrelated smul lemmas
**Don't:** Bare `simp` when multiple lemmas compete and the wrong one fires first

**Reference (PR 6666, ocfnash):**
> "Using `simp only [Pi.smul_apply]` to avoid unwanted lemmas firing."

## `split_ifs <;> simp_all` for Conditional Proofs

When splitting conditionals and then simplifying in all branches, use `<;> simp_all` rather than multiple explicit simp calls.

**Do:** `split_ifs <;> simp_all (config := { contextual := true })`
**Don't:** Multiple `split_ifs` + separate `simp` calls in each branch

**Reference (PR 6640):**
> "`split_ifs <;> simp_all (config := { contextual := true })` is the idiomatic pattern."

## Performance Justifies Non-Standard Style: Document It

When performance considerations force non-standard style choices (e.g., `let` over `letI` for speed), add a comment documenting the performance rationale.

**Do:** `-- while `letI`s would produce a better term than `let`, they would make this already-slow definition even slower.
  letI : Invertible (2 : A) := ...`
**Don't:** Use non-standard style without any documentation when it's performance-motivated

**Reference (PR 6636, eric-wieser):**
> "This comment explains why `let` is used instead of `letI` despite the usual preference for `letI`."

## `haveI` vs `letI` for Instance Declarations

Use `letI` for short-cut prop instances in instance declarations to avoid heartbeat timeouts. Use `haveI` when the instance is needed as a hypothesis/proposition.

**Do:** `letI : SMul (R ⧸ I) (R ⧸ I) := Mul.toSMul _` as a prop instance before an instance declaration
**Don't:** Use `haveI` when no typeclass search is needed — `let` is fine for data values

**Reference (PR 6677, adomani):**
> "The `haveI` was already there in the original — the pattern `letI` vs `haveI` is for typeclass vs local instance contexts."

## Explicit Universe Level Notation in Comments

When a lemma involves universe lift operations, annotate the comment with explicit universe syntax to help readers.

**Do:**
```lean
/-- `lift.{max u v, u}` equals `lift.{v, u}`. -/
@[simp, nolint simpNF]
theorem lift_umax : lift.{max u v, u} = lift.{v, u} := ...
```
**Don't:** Verbose comments when the `{u v}` syntax is self-explanatory

**Reference (PR 6683, kmill):**
> "`lift.{max u v, u}` equals `lift.{v, u}`" — explicit universe notation in comments clarifies the lemma's intent.

## `Classical.epsilon_eq` for Rewriting with Classical Choice

`Classical.epsilon_eq` is a useful lemma for rewriting with `Classical.epsilon` when a unique witness exists.

**Do:** `Classical.epsilon_eq i hx` when `i` is the unique element satisfying `p`
**Don't:** Build custom `Classical.epsilon_spec` rewrites when `epsilon_eq` already covers the case

**Reference (PR 6692):**
> "Helper lemma to reduce `Classical.epsilon` — find a place to put this theorem."

## Use `LinearIndependent` Notation `![x, y]` in Proofs

When stating linear independence of a pair of vectors, the `![x, y]` notation is preferred for readability.

**Do:** `LinearIndependent 𝕜 ![x, y]`
**Don't:** `LinearIndependent 𝕜 (λ i, match i with | 0 => x | 1 => y end)`

**Reference (PR 6690):**
> Using `![x, y]` notation for `LinearIndependent` statements improves readability.

## Avoid `rw` Inside `Type` Context

Using `rw` in `Type` contexts is unreliable because it tries to rewrite equalities at all universe levels simultaneously. Use type-specific lemmas instead.

**Do:** Use `Fintype.card_congr` or other type-specific lemmas inside `Type` contexts
**Don't:** `rw [some_equality]` when elaborating in `Type u`

**Reference (PR 6728, eric-wieser):**
> "You can't easily `rw` in `Type`."

## `cond` and `if` for Bool Functions; Avoid `Bool.rec`

When defining a function from `Bool`, prefer `cond`/`if` over `Bool.rec`. The `Bool.rec` form is verbose and less readable for simple conditional functions.

**Do:** `cond b x y` or `if b then x else y`
**Don't:** `Bool.rec x y b` for simple boolean-to-value functions

**Reference (PR 6736, eric-wieser):**
> "`Bool.rec` is a bit unfortunate for definitional equalities; `cond` should be used."

## Use `Iff` Variants Upfront Rather Than Building Separate Directional Lemmas

When a bidirectional `Iff` lemma can be proved directly, state it first and derive the directional versions from it.

**Do:** Prove the `Iff` lemma and derive both directions as corollaries
**Don't:** Prove each direction separately without an overarching `Iff` statement

**Reference (PR 6728, eric-wieser):**
> "I think the suggestion was to prove the `iff` version directly first."

## Add `simp` to Symmetry Lemmas When the Original Lemma Has `simp`

When adding `@[simp]` to a lemma, also add `@[simp]` to its symmetry variant if one exists.

**Do:** If `antidiagonal_equiv_fin` gets `@[simp]`, also add `@[simp]` to `antidiagonal_equiv_fin_symm`
**Don't:** Add `simp` only to one direction of a symmetric lemma

**Reference (PR 6766, ocfnash):**
> "Also it seems like the `symm` lemma should perhaps also be `@[simp]`."

## `by exact` vs Direct Term Mode

When a goal can be closed by a single term, prefer writing it directly in term mode rather than wrapping in `by exact`.

**Do:** Write the closing term directly in term mode if it's short and clear
**Don't:** Use `by exact h` when `h` can be written directly without the `by exact` wrapper

**Reference (PR 6774, eric-wieser):**
> "Do we still need `by exact` here, or can we just write the term directly?"

## `obtain` with `·` Dot Notation for Multi-Case Robustness

When destructing a hypothesis into multiple cases, use `obtain` with `·` bullets rather than chaining `cases'` or `rintro` without dot notation.

**Do:**
```lean
obtain rfl | rfl | h := h
· simp
· simp
· exact Nat.mul_le_mul h.1 h.2
```
**Don't:** `cases' h with ...` or `rintro ...` without explicit dot-delimited subgoals

**Reference (PR 6818, Ruben-VandeVelde):**
> "This would be more robust as: `obtain rfl | rfl | h := h`"

## `toDual` Over `ofDual.smul` in Dual-Path Proofs

When proving properties via the dual order, prefer `hs.toDual.*` over `hs.ofDual.*` for a more direct dual-path proof.

**Do:** `ht.toDual.mul_left` — direct dual reference
**Don't:** `ht.ofDual.smul` — indirect dual path through smul

**Reference (PR 6816, diff):**
```lean
-- Before: theorem IsLowerSet.mul_left (ht : IsLowerSet t) := ht.ofDual.mul_left
-- After:  theorem IsLowerSet.mul_left (ht : IsLowerSet t) := ht.toDual.mul_left
```

## Use `with` in `convert` to Name Introduced Variables

When `convert` introduces variables, use the `with` keyword to name them rather than leaving anonymous placeholders.

**Do:** `convert prod_const_one with x _` — names the introduced `x`
**Don't:** `convert prod_const_one` — anonymous variable when naming would aid downstream proof

**Reference (PR 6893, Vierkantor):**
> "To name variables that `convert` introduces, you can use `with`."

## `cast_pos.2` / `cast_nonneg _` Over `exact_mod_cast`

When casting facts between numeric types, prefer the shorter `cast_pos.2` or `cast_nonneg _` forms over verbose `exact_mod_cast`.

**Do:** `B_ineq.trans_lt' $ cast_pos.2 $ fib_pos.2 n.succ_pos` — concise
**Don't:** `haveI : (0 : K) < fib (n + 1) := by exact_mod_cast fib_pos n.zero_lt_succ` — verbose

**Reference (PR 6893, Vierkantor):**
> Suggested `cast_pos.2` and `cast_nonneg _` over `exact_mod_cast` in multiple golf suggestions.

## Use `Nat.le_of_eq` for ≤ Transitions from Equality Hypotheses

When a hypothesis states `(p j).natDegree = i` and you need the ≤ direction, use `Nat.le_of_eq`.

**Do:** `Nat.le_of_eq (h_deg j)` — transitions from equality to ≤
**Don't:** `Nat.le_of_lt (Nat.lt_of_eq ...)` — roundabout path

**Reference (PR 6893, Vierkantor):**
> Suggested using `Nat.le_of_eq (h_deg j)` to derive `(p j).natDegree ≤ i` from `(p j).natDegree = i`.

## Avoid Defeq-Based Theorem Definitions That Could Cause TC Confusion

When a theorem is defined as `:= rfl` and relies on implicit coercion defeq, consider whether the explicit expansion form is clearer and avoids potential TC loops.

**Do:** `theorem Function.End.mul_def (f g : Function.End α) : (toEnd f * toEnd g) = toEnd (f ∘ g) := rfl` — explicit expansion
**Don't:** `theorem Function.End.mul_def (f g : Function.End α) : (f * g) = f ∘ g := rfl` — defeq abuse

**Reference (PR 6802, eric-wieser):**
> "This feels like defeq abuse to me; I'd be happier with something like `theorem Function.End.mul_def (f g : Function.End α) : (toEnd f * toEnd g) = toEnd (f ∘ g) := rfl`"

## `@[nolint]` for Unwanted Equation Lemmas Generated by `simp`

When `simp` on a definition generates unwanted equation lemmas (because a proof was used instead of definitional equality), add `@[nolint]` to suppress the auto-generated ones.

**Do:** `@[nolint simps lemma_name]` or write a better equation lemma as the primary and suppress the auto-generated one
**Don't:** Let auto-generated eqn lemmas from `simp` pollute the simp set without suppression

**Reference (PR 6880, YaelDillies):**
> "But I can just nolint it, right? I've written a better equation lemma anyway."

## `dsimp` Before `simp` to Avoid Subsingleton Timeout

In algebra proofs involving structures with many `Subsingleton` instances (tensor products, quotient algebras), use `dsimp` before `simp` to eliminate definitional equalities upfront.

**Do:** `dsimp` at the start so that `simp` doesn't try to solve `Subsingleton` instances
**Why:** The simplifier searches for `Subsingleton` instances across complex structures; `dsimp` removes the definitional layer first, reducing instance search cost

**Reference (PR 7106, eric-wieser):**
> "`dsimp` at the start so that `simp` doesn't try to solve `Subsingleton` instances."

## `rw` Before `aesop` for Single-Rewrite Goals; Don't Use `aesop` for Overkill

When a goal can be closed by a single rewrite followed by `simp`, prefer `suffices : new_goal · simpa` or `rw [← lemma] · simpa` over `aesop`.

**Do:** `rw [← not_le] at h; aesop` is overkill for a one-line rewrite — use `rw [← lemma] · simp` or `suffices : new_goal · simpa`
**Don't:** Use `aesop` for goals that are simple rewrites with `simp` closure

**Reference (PR 7131, eric-wieser):**
> "`rw [← not_le] at h; aesop` seems like overkill for a one-line rewrite."

## `aesop safe 20 apply (rule_sets [SetLike])` for SetLike Morphisms

When using `aesop` on SetLike-based morphisms, explicit priority and rule set gives deterministic behavior.

**Do:** `aesop safe 20 apply (rule_sets [SetLike])` — explicit priority `20` and SetLike rule set
**Also:** Add `mem_of_subset` as an explicit aesop lemma rather than relying on it as a general rewrite

**Reference (PR 7111, eric-wieser):**
> "I suggest `aesop safe 20 apply (rule_sets [SetLike])` for the SetLike morphisms."

## Lean 4 `by` Block Style: No Curly Braces for Single-Line `by` Blocks

Lean 4 convention prefers `fun _ _ ↦ by aesop` (arrow syntax, no braces) over `{ fun _ _ => by aesop }` (curly braces, `=>`).

**Do:** `fun _ _ ↦ by aesop` — Lean 4 term mode style
**Don't:** `{ fun _ _ => by aesop }` — Lean 3 style with braces

**Also:** Explicit `DecidableEq` arguments are preferred over relying on typeclass inference in `CoeFun`-based morphisms.

**Reference (PR 7120, BoltonBailey, j-loreaux):**

## Use `match` with `Decidable` Instead of `cases` for Lean 4 Performance

When working with `Decidable` instances (especially in recursive decidability predicates), use `match` on the `Decidable` result instead of `cases` / `by_cases`. This is a known Lean 4 performance workaround (lean4#2552).

**Do:**
```lean
match decidableBallLT n (P · <| lt_succ_of_lt ·) with
| isFalse h => isFalse (h fun _ _ => · _ _)
| isTrue h =>
  match H n Nat.le.refl with
  | isFalse p => isFalse (p <| · _ _)
  | isTrue p => isTrue fun _ h' => ...
```

**Don't:** `cases' decidableBallLT n ... with h h` or `by_cases p : P n ...` when the `Decidable` instance is already in scope

**Why:** `match` directly on the `Decidable` instance is faster than `cases` / `by_cases` in Lean 4, because it avoids extra heartbeats in the instance synthesis. This is a workaround for lean4#2552.

**Also:** Add a benchmark `example` to prevent regressions:
```lean
-- any regression should take a huge amount of heartbeats -- we are currently at 187621.
example : ∀ a, a < 25 → ∀ b, b < 25 → ∀ c, c < 25 → a ^ 2 + b ^ 2 + c ^ 2 ≠ 7 := by decide
```

**Reference (PR 7232, Vierkantor):**
> "You could also consider using `match` with `Decidable` instead of `if`/`casesOn`. This is a workaround for lean4#2552."

## Use Structured Syntax with `·` for `induction` and `cases`

When using `induction` or `cases` tactics in new code, prefer the structured syntax with `·` (dot) rather than angle brackets or manual `rcases`.

**Do:** `induction' n with · n ih` or `cases' n with` followed by dot notation branches
**Don't:** `rcases` with angle brackets when `induction'` or `cases'` with structured syntax would suffice

**Rationale:** Structured syntax is the modern mathlib convention and produces more readable proof scripts.

**Reference (PR 7307, kim-em):**
> "It would be nice if new content used the structured syntax for induction and cases."

## Angle Brackets Nest Implicitly in `fun`

Lean 4 `fun` binders can use angle brackets that nest implicitly, reducing wrapper overhead.

**Do:** `fun _ ↦ ⟨K, univ, Filter.univ_mem, lipschitzOn_univ.mpr hf⟩`
**Don't:** Wrapping the angle bracket in extra parentheses or `have` when the inner construction is a single canonical structure

**Reference (PR 7314, eric-wieser):**
> "Angle brackets nest implicitly, so you can reduce this to: `fun _ ↦ ⟨K, univ, Filter.univ_mem, lipschitzOn_univ.mpr hf⟩`"

## Replace `choose` with Destructuring Let-Bindings

When using `choose` to extract a witness from a existential, prefer `let ⟨k, hk⟩ := h` destructuring over `let ⟨k, hk⟩ := Classical.choose h`.

**Do:** `let ⟨k, hk⟩ := h; ⟨n • k, by rw [mul_smul_comm, ← hk]⟩`
**Don't:** `let ⟨k, hk⟩ := h; use n • k; rw [mul_smul_comm, ← hk]` or `choose` variants with explicit type arguments

**Reference (PR 7355, eric-wieser):**
> "Using `choose` here feels a bit sloppy; does this or something similar work? `let ⟨k, hk⟩ := h; ⟨n • k, by rw [mul_smul_comm, ← hk]⟩`"

## Use `simpa only` Over `intro` / `rw` When the Goal Closes

When a goal can be closed by a combination of `intro` and `rw`, prefer `simpa only [lemmas]` to both steps combined.

**Do:** `simpa only [zero_mul]`
**Don't:** `intro h; rw [zero_mul] at h; exact h`

**Reference (PR 7349, eric-wieser):**
> "Can this one and the one below be kept as an `intro` / `rw`?" — `simpa only` is the cleaner form

## Use `rw` Not `rewrite` in Proofs

Lean 4 prefers `rw` over `rewrite`. Use `rw` consistently.

**Do:** `rw [h, mul_comm]`
**Don't:** `rewrite [h, mul_comm]` in new proof code

**Note:** Some older Lean 3 habits use `rewrite`. Lean 4 is consistent with `rw`.

**Reference (PR 7362, alexjbest):**
> "Using rw is a lot more common than rewrite, so I'd recommend getting in to the habit of doing that also"

## Protect Dot-Notation Methods with `protected`

When a `def` inside a namespace shares the name with a structure projection, make it `protected` so it doesn't shadow the projection in `#print` output.

**Do:** `protected def pointwiseSetSMulSubmodule`
**Don't:** Plain `def` when the name coincides with a structure projection name

**Reference (PR 7140, eric-wieser):**
> "One minor drive-by suggestion: this could be a `protected def`."

## `haveI` in Proof Bodies Is Usually a Performance Signal

`haveI` in a proof body (not at instance declaration level) signals that a typeclass instance is being synthesized. This can cause performance issues. Prefer using `have` with explicit construction when possible.

**Do:** `have : SMul (R ⧸ I) (R ⧸ I) := Mul.toSMul _` followed by explicit proof use
**Don't:** `haveI : SMul (R ⧸ I) (R ⧸ I) := Mul.toSMul _` when TC synthesis might timeout

**Reference (PR 7424, eric-wieser):**
> "I would be more comfortable if the `haveI` in the body was avoided."

## `@[nolint unusedArguments]` for Unused Structure Fields

When a structure has a field that is used only in certain configurations and should be hidden in documentation, use `@[nolint unusedArguments]` to suppress the linter.

**Do:** `@[nolint unusedArguments] structure VCSPInstance ...`
**Don't:** Leave unused field names that trigger the unusedArguments linter

**Reference (PR 7419, riccardobrasca):**
> "Could you add a `nolint unusedArguments` to the structure so that the linter doesn't complain?"

## Use `fun ↦` (Arrow Syntax) in Lean 4 Term Mode Over `fun =>`

Lean 4 uses `fun ↦` (arrow syntax) in term mode, not `fun =>`. This is the canonical Lean 4 style.

**Do:** `fun x ↦ by aesop`
**Don't:** `fun x => by aesop` — this is Lean 3 style

**Reference (PR 7478, eric-wieser):**
> "`aesop` is a local abbreviation for `Aesop.RuleSet` and you should use `fun ↦` not `fun =>`."

## `exact_mod_cast` Works Well for Metric/Distance Equivalence Proofs

When proving an `↔` statement that requires casting between numeric types (e.g., `dist x y = ...` ↔ `nndist x y = ...`), `exact_mod_cast` followed by `Iff.rfl` is idiomatic.

**Do:** `exact_mod_cast Iff.rfl` — avoids extra `rw` steps
**Don't:** Multiple `rw` and `norm_cast` steps when `exact_mod_cast Iff.rfl` closes the goal

**Reference (PR 7478, eric-wieser):**
> "`exact_mod_cast Iff.rfl` might work well here."

## `DecidableEq` Cannot Be Assumed Constructively; Explicit When Needed

`DecidableEq` cannot be assumed constructively in many settings. When a definition requires decidable equality on a type, add explicit `[DecidableEq α]` arguments rather than relying on typeclass inference finding a synthetic instance.

**Do:** `[DecidableEq α]` as an explicit explicit argument when the definition depends on decidability
**Don't:** Assume `DecidableEq` is available without explicit argument when working constructively

**Reference (PR 7417, eric-wieser):**
> "the `DecidableEq` hypothesis can't be assumed constructively."

## Use `simp only [...]` with Documentation When Disabling Lemmas

When a `simp` call intentionally excludes certain lemmas (e.g., to prevent `ge_iff_le` from firing), use `simp only [...]` with an inline comment explaining why.

**Do:** `simp only [valuation.coe_natCast] -- suppress \`ge_iff_le\``
**Don't:** `simp` without `only` when specific lemmas must be excluded

**Reference (PR 7496, eric-wieser):**
> "You might want to use `simp only` here to suppress \`ge_iff_le\`."

## `decide` Executes at Runtime in Lean 4; Prefer Definitional Equality for Speed

In Lean 4, `decide` executes at runtime. For proofs about finite types where definitional equality can resolve the goal, use definitional equality (e.g., `rfl`) rather than `decide` to avoid runtime cost.

**Do:** `rfl` when the goal is definitionally equal
**Don't:** `decide` when `rfl` or definitional equality would close the goal

**Also:** Lean 4's `simp` is better at solving subgoals than Lean 3's `simp`. Don't assume `decide` is necessary when `simp?` or explicit `simp only` can close the goal.

**Reference (PR 7428, dwrensha):**
> "The `decide` command is quite slow... The Lean 4 simplifier is actually quite a bit better than the Lean 3 simplifier at solving these subgoals."

## `filter_upwards` for Filter Conjunction Idiom

`filter_upwards [..] with ..` is the standard idiomatic way to handle filter conjunctions in mathlib4, preferred over filterless definitions or manual `Eventually.and` chains.

**Do:** `filter_upwards [h₁, h₂] with x hx₁ hx₂`
**Don't:** Filterless definitions or `Eventually.and` / `inter_mem h₁ h₂` patterns

**Also:** Prefer filter-based definitions over filterless ones when working with filter properties. This is more efficient and idiomatic.

**Reference (PR 7919, sgouezel):**
> "The idiomatic way to handle filter conjunction in mathlib4 is `filter_upwards [..] with ..`."
> "`filter_up_to` should take the filter as an argument instead of having a filterless definition. This is more efficient and idiomatic."

## `gcongr` for Inequality Chains

`gcongr` with dot notation replaces explicit monotonicity scaffolding (`mul_le_mul`, `add_le_add`) in inequality proofs.

**Do:** Use `gcongr` with `·` dot notation for chained inequalities
**Don't:** Long explicit `mul_le_mul` / `add_le_add` chains when `gcongr` closes the structural part

**Reference (PR 7919, sgouezel):**
> "For inequality chains, dot notation with `·` works well and can replace many `mul_le_mul` steps."

## Merge Consecutive `simp` Calls into `simp only`

Multiple consecutive `simp` calls should be merged into a single `simp only [...]` when they are both non-terminal.

**Do:** `simp only [lemma1, lemma2, lemma3]` — one call, explicit list
**Don't:** `simp [lemma1]; simp [lemma2]; simp [lemma3]` — multiple calls when one suffices

**Reference (PR 7919, sgouezel + dupuisf):**
> "These two `simp` calls can probably be merged."
> "I think they can indeed be merged, `simp only` is preferred when we know what we want."

## `show_term` Is Overused; Use `rw` When Possible

`show_term` is frequently used where plain `rw` would be clearer and more idiomatic.

**Do:** Use `rw` directly when it suffices
**Don't:** `show_term` as a default proof step when `rw` gives the same result with less noise

**Reference (PR 7926, alexjbest):**
> "I think `show_term` is overused in this proof. You can probably just `rw` these."

## `obtain ⟨a, b⟩` with Anonymous Constructor

Use `obtain ⟨a, b⟩` with the anonymous constructor `\<a, b\>` syntax for destructuring exists/prod witnesses cleanly.

**Do:** `obtain ⟨a, b⟩ := hwitness` — uses anonymous constructor
**Don't:** `cases hwitness with a b` when `obtain` gives named bindings directly

**Reference (PR 7926, alexjbest):**
> "You could also `obtain ⟨a, b⟩` here and use the anonymous constructor."

## `rwa` Combines Rewrite + Assumption

`rwa` is preferred when a rewrite closes the goal by matching an assumption, combining `rw` and `exact`/`assumption`.

**Do:** `rwa [h, mul_comm] at hB` — closes in one step
**Don't:** `rw [h, mul_comm] at hB; exact hB` — two steps when one suffices

**Reference (PR 7926, alexjbest):**
> "You can `rwa` here to combine the `rw` and the assumption."

## `induction ... generalizing` in Lean 4

Lean 4's `induction ... generalizing` idiom allows generalizing additional variables during induction without wrapping in an anonymous function.

**Do:** `induction h : p generalizing n f` — generalizes `n f` while inducting on `h`
**Don't:** `fun n f => induction h : p` — wrapping in `fun` when Lean 4's `generalizing` suffices

**Reference (PR 7904, jcommelin):**
> "Lean 4's `induction h : p generalizing n f` can replace the `fun n f =>` pattern."

## `induction` Preferred Over `rfl` Cases

In tactic code, `induction` is preferred over manual `rfl` case splitting.

**Do:** `induction` with appropriate branches
**Don't:** Manual case splitting with `rfl` in tactic code

**Reference (PR 8102, YaelDillies):**
> "`induction` is now preferred"

## `#guard_msgs in` for Tactic Test Assertions

When testing that a command or tactic produces expected output (error messages, suggestions), `#guard_msgs in` gives clean, direct assertions without complex `MetaM` wrappers.

**Do:** `#guard_msgs in #check foo` or `#guard_msgs in grw [h₁] at h₂`
**Don't:** Complex `MetaM` wrappers for simple output assertions

**Why:** `#guard_msgs` validates the exact output, catching changes in error formatting before they reach CI.

**Reference (PR 8167, fpvandoorn):**
> "You can add these with the `#guard_msgs in` command (search for that in other test files)."

## `set_option lint.unused_variable false` for Test Files

When a test file triggers the unused variable linter in ways unrelated to the tactic under test (e.g., internal helper variables that don't appear in final proof terms), disable the linter at the top of the test file rather than patching individual definitions.

**Do:** `set_option lint.unused_variable false` near the top of the test file
**Don't:** Add `nolint unusedVariable` to every internal helper

**Reference (PR 8167, fpvandoorn):**
> "`set_option.linter.unused_variable false` (or something similar) near the top."

## `omega` for Natural Number Arithmetic in Tactic Proofs

For arithmetic on natural numbers, `omega` is the preferred tactic for handling the resulting goals.

**Do:** `omega` — closes goals involving `Nat`-valued arithmetic
**Don't:** Manual `add_tsub_cancel_left` rewrites when `omega` suffices

**Reference (PR 8102, kbuzzard):**
> `omega` suggested for nat arithmetic goals in tactic tests

## `DecidableEq` Instance Mismatch Causes Slowness

Instance mismatches in `DecidableEq` cause slowness in `refine` calls and similar elaboration steps. Adding explicit `[DecidableEq β]` arguments can resolve the issue.

**Do:** Add explicit `[DecidableEq β]` when the instance mismatch causes slow elaboration
**Don't:** Leave implicit `[DecidableEq]` when it causes unexplained slowness

**Reference (PR 8194, alreadydone):**
> "I diagnosed the slowness to be due to DecidableEq instance mismatch."
> "I think it's because `CauchySeq` actually only needs `Preorder` to work (for `atTop` to make sense), which is independent of the DecidableEq instance; it also explains why `refine` is slow, as Lean has to try multiple DecidableEq instances."

## `exact` Over `apply` for Goal Closure

When closing a goal with a term that directly matches the goal type, prefer `exact` over `apply`.

**Do:** `exact h` — directly closes when `h : goal`
**Don't:** `apply h` when `exact` would suffice — `exact` is sturdier

**Reference (PR 7919, sgouezel):**
> "Use `exact` when closing the goal, not `apply`."

## `rcases` Over `cases'` in Lean 4

For recursive destructuring, `rcases` is preferred over `cases'` in new Lean 4 code.

**Do:** `rcases h with ⟨a, b⟩` — recursive destructuring in one step
**Don't:** `cases' h` — older tactic, less powerful than `rcases`

**Reference (PR 7919, sgouezel):**
> "Use `rcases` over `cases'` for recursive destructuring."

## `peel` as Alternative to `forall₂_congr` for Nested Congruence Proofs

When a congruence proof involves nested structures that need stripping layer by layer, the `peel` tactic provides a structured alternative to `forall₂_congr`.

**Do:** `peel` to strip nested quantifiers and equalities before applying congruence lemmas
**Don't:** Write complex `forall₂_congr` chains when `peel` gives cleaner structure

**Reference (PR 7478, eric-wieser):**
> "`peel` is a newer tactic that's designed to replace `forall₂_congr`."

## Prove General Form First, Then Specialize — Don't Duplicate Proofs

When multiple specialized lemmas can be proved from a general lemma, prove the general form first and derive the specialized versions. This avoids duplicating proof work and ensures consistency.

**Do:** Prove `bitwise_eq_binaryRec` as the general theorem, then specialize to `bitwise_eq_binaryRec'`
**Don't:** Write separate proofs for each specialization when a general proof covers all cases

**Reference (PR 7451, Eric Wieser):**
> "It seems like the right approach here is to first define `bitwise_eq_binaryRec` as the general proof, and then specialize to `compare_nat_casts`."

## Prove the Full `_iff` Form First, Then Derive Directional Lemmas

When both directions of an `iff` are straightforward, prove the full `iff` form first and derive each direction as a corollary.

**Do:** Prove the `iff` lemma and derive both directional corollaries
**Don't:** Prove each direction separately when the `iff` version is provable in one step

**Reference (PR 7444, eric-wieser):**
> "I think the suggestion was to prove the `iff` version directly first."


## Use `Function.FactorsThrough` to Make Injectivity Assumptions Explicit

When a lemma assumes a function is injective, use `Function.FactorsThrough` to make this assumption explicit rather than using implicit `Injective` hypotheses that are hard to discharge.

**Do:** State the lemma so that `Function.FactorsThrough f A B` is an explicit hypothesis
**Don't:** Use an `Injective f` hypothesis that can't be conveniently satisfied in downstream use

**Rationale:** `Function.FactorsThrough` packages the injectivity condition with the target type information, making it easier to apply the lemma. PR 7547.

**Reference (PR 7547, eric-wieser):**
> "Would `Function.FactorsThrough` be a better fit for this?"

## `ext m <;> dsimp` for Structure Extensionality Proofs

When proving that two structures are equal by extensionality, `ext m <;> dsimp` is the standard pattern for structure extension proofs.

**Do:** `ext m <;> dsimp` — `ext` introduces the binding, `dsimp` normalizes the structure fields
**Don't:** `ext m` followed by separate normalization steps

**Reference (PR 7644, eric-wieser):**
> "Nitpick: we have `m₁ : M₂` in the second goal. `ext m <;> dsimp` Also: shouldn't we squeeze that `dsimp`?"
> "I don't think we usually bother squeezing `dsimp`s unless they are slow."

## `change` Over `suffices ... by exact` When the Goal Is Already Equivalent

When the goal already matches the desired shape and only needs to be expressed differently, `change` is cleaner than `suffices ... by exact`.

**Do:** `change (gaussianReal μ v).map e.symm = gaussianReal (μ + y) v`
**Don't:** `suffices (gaussianReal μ v).map e.symm = gaussianReal (μ + y) v by exact this`

**Reference (PR 7674, sgouezel):**
> "If the goal is the same, use `change` instead of `suffices ... by exact this`."

## `←` Rewrite Direction in `calc` Blocks

In `calc` blocks, the `←` arrow reverses the rewrite direction. Use it intentionally to simplify from complex to simple expressions.

**Do:** `simp only [← one_add_one_eq_two]` — reverse direction to end the chain with `2`
**Don't:** Write the forward direction when the reverse closes the chain more cleanly

**Reference (PR 7609, Vierkantor):**
> "I think replacing `∑ i in d.support` with `degree` would make sense, but only if we reverse the direction of this theorem."

## `show _ * _ = _ * _ from by simp [...]` for Demonstrating Commutativity

When a proof needs to show a multiplication is commutative, `show` with `from by simp` cleanly demonstrates the equality.

**Do:** `show _ * _ = _ * _ from by simp [map_inl_mul_inr_of_mem_evenOdd]`
**Don't:** Longer calc chains when simp closes the equality directly

**Reference (PR 7644, ocfnash):**
> "Suggested using `show _ * _ = _ * _ from by simp [...]` for demonstrating commutativity."

## `goal.introN` Over `intro1P` for Intro Tactics in Metaprograms

In tactic metaprograms, `goal.introN` is the preferred way to introduce binders.

**Do:** `goal.introN n` — introduces `n` binders
**Don't:** `intro1P` — this uses binder names from the wrong source

**Reference (PR 7685, kmill):**
> "I think we should use `goal.introN 1` here."

## `erw` Replaces `rw` After leanprover/lean4#2644

Lean 4 PR #2644 changed how definitional equality works in simp. Many `rw` calls became `erw` (explicit rewrite).

**Do:** `erw [coe_comp]` when `rw` no longer fires after lean4#2644
**Also:** Add comment: `-- This used to be \`rw\`, but we need \`erw\` after leanprover/lean4#2644`
**Don't:** Keep bare `rw` when the new Lean behavior requires `erw`

**Reference (PR 7606, mattrobball/eric-wieser):**
> "If I break out the terms that need `erw` then the following closes the goal alone."

## `@[nolint simpNF]` Is a No-Op on `def`s

The `nolint simpNF` attribute only works on theorems/lemmas, not on definitions.

**Do:** Don't add `@[nolint simpNF]` to `def` declarations — it has no effect
**Don't:** Expect `nolint` to suppress linter warnings on definitions

**Reference (PR 7634, eric-wieser):**
> "This one is weird too; `nolint simpNF` is surely a no-op on defs?"

## Standard `nolint simpNF` Comments for lean4#2644 `simpNF` Reports

When `simpNF` reports issues caused by the lean4#2644 change, use standard comment forms:

**For `simps`-generated lemmas:**
```lean
-- These lemmas have always been bad (#7657), but lean4#2644 made `simp` start noticing
@[simp, nolint simpNF]
theorem ...
```

**For non-`simps` lemmas:**
```lean
-- This lemma was always bad, but the linter only noticed after lean4#2644
@[simp, nolint simpNF]
theorem ...
```

**Reference (PR 7606, eric-wieser):**
> "For each of these `nolint simpNF`s, we should... add a `-- These lemmas have always been bad (#7657), but lean4#2644 made \`simp\` start noticing` referring to #7657."
> "#7657 can't be relevant here, this isn't `simps`! Are we sure this `nolint` is even needed?"

## Use Named Arguments in Explicit Rewrite and Application Calls

When an explicit rewrite or application has many arguments, use named arguments for readability and robustness.

**Do:** `ContinuousMultilinearMap.norm_mkPiAlgebraFin (Ei := fun _ ↦ A)` — named argument
**Don't:** `ContinuousMultilinearMap.norm_mkPiAlgebraFin _ _ _ _ (fun _ ↦ A)` — positional chaos

**Reference (PR 7677, sgouezel):**
> "Using named arguments is both more robust and more readable."

## `comp₂` API for Curried Composition

The `comp₂` API handles curried two-argument composition cleanly, avoiding the `@` version.

**Do:** `(analyticAt_mul (f z, g z)).comp₂ hf hg` — clean curried composition
**Don't:** `@(analyticAt_mul ...).comp₂ hf hg` — `@` version is less readable

**Reference (PR 7677, sgouezel):**
> "The `comp₂` API is designed exactly to avoid the mess of the `@` version."

## `nonrec` After `variable` Declarations

When `variable` is used to declare variables at the top of a section or file, `nonrec` may be needed on subsequent definitions to avoid errors.

**Do:** Add `nonrec` to a definition when `variable` declarations above cause recursion errors
**Background:** `variable` can affect how Lean resolves recursive definitions, and `nonrec` tells Lean the definition doesn't call itself recursively through the variable

**Reference (PR 7644, eric-wieser):**
> "Weirdly, after lifting things to `variable`, I now have to use `nonrec` here to avoid an error later on!"

## Use `simp says` Over Non-Terminal `simp at`

When a `simp at h` proof no longer terminates and needs replacement, use `simp? [..] says` to produce a verified replacement.

**Do:** `simp? [h₁, h₂, map_id] at h says simp only [h₁, h₂, map_id] at h`
**Also:** Enable verification with `set_option says.verify true` in the file, or test locally with `lake build -KCI Mathlib.X.Y.Z`
**Don't:** Keep non-terminal `simp at h` that burns heartbeats or silently uses the wrong lemmas

**Why:** `simp at h` that doesn't terminate or closes the goal by luck is fragile. `simp says` produces an explicit replacement that can be verified in CI.

**Reference (PR 7795, BoltonBailey, kim-em):**
> "Note that the zulip thread on this PR suggested we should be using `simp says` for this kind of thing."
> "You should be able to reproduce the additional testing that `says` does in CI using `lake build -KCI Mathlib.X.Y.Z`. Or put `set_option says.verify true` in the failing files."

**Tradeoff noted by YaelDillies (PR 7795):**
> "On one hand, you make the proofs less likely to break due to the addition of a lemma in the simp set. On the other hand, proofs now refer explicitly to more lemmas that are susceptible to change in ways that a fancy tactic call wouldn't have noticed."

## Make Internal Tactic Limits User-Settable Options

When a tactic has an internal limit that may need adjustment (e.g., to handle large inputs), expose it as a user-settable option rather than changing the default.

**Do:** `set_option rewrites.count 300` — make the limit user-settable
**Also:** Consider a reasonable default (e.g., 300 instead of 20) when the original default is too restrictive for real-world inputs
**Don't:** Hard-code higher limits in the implementation when the limit is legitimately user-tunable

**Why:** Different use cases need different limits. Exposing the option lets users adjust without patching the library.

**Reference (PR 7741, alexjbest):**
> "What about adding this as a user settable option? `set_option rewrites.count` (the default of 300 could be good)"

**Also:** The `rw?` tactic default of `20` rewrites was increased to `200` in PR 7741 after reviewers found `20` insufficient for real-world polynomial algebra.

## `→` (Map/Mapsto Arrow) Is Preferred in New Code; `=>` Is Legacy

In new mathlib code, the arrow `→` (`↦`, mapsto) is the preferred notation for anonymous functions and map arguments. The `=>` notation (used in Lean 3 style) is now legacy.

**Do:** Use `fun x ↦ x + 1` and `match n with | 0 ↦ base | _ + 1 ↦ step` in new code
**Don't:** Use `fun x => x + 1` or `match n with | 0 => base | _ + 1 => step` in new code

**Note:** This was settled by community consensus after a discussion in PR 7708. Existing code using `=>` should not be changed purely for style.

**Reference (PR 7708, b-mehta, eric-wieser, YaelDillies):**
> "I think `=>` is preferred over `↦`?"
> "Unfortunately we pushed super hard to have two colors available to paint our bikesheds in, and now it's pretty random which color is used."
> "It seems all new code uses `↦` and only mathported code uses `=>`."

## Resolve Instance Diamonds Before Merging

Instance diamonds (conflicting typeclass instances for the same type) should be resolved before a PR is merged, not left as known issues.

**Do:** Audit for instance diamonds before submitting; if a diamond is discovered during review, resolve it in the same PR or a preceding PR
**Don't:** Merge PRs with known instance diamonds — they cause unpredictable TC resolution behavior downstream

**Why:** Instance diamonds lead to non-deterministic typeclass resolution and can break downstream proofs unpredictably.

**Reference (PR 7728, eric-wieser):**
> "Sorry for coming in so late with this observation, but there's an instance diamond I'm worried about: ... we have two conflicting actions which agree only in the special case..."

## Do Not Define Non-Canonical Embeddings Using `Classical.choose`

When a structure (e.g., a quotient type) lacks a canonical embedding into another type, do not define one using `Classical.choose`. This creates a misleading API and non-canonical choice behavior.

**Do:** Define bundled homomorphisms or explicit lift functions rather than a standalone `Classical.choose`-based map
**Don't:** `def sl : PSL → SL := Classical.choose a.exists_rep` — this implies a canonical choice that doesn't exist

**Why:** `Classical.choose` hides a choice that is not canonical. Users may unknowingly rely on the choice being deterministic, leading to subtle bugs.

**Reference (PR 7791, eric-wieser):**
> "That `sl` looks like a bad idea to me."

## `·` Dot for Single-Variable Intro in Lambda Chains

When using `intro` in a focused lambda chain, use the `·` bullet (Unicode middle dot, U+00B7) for single-variable introductions.

**Do:** `· intro h`
**Don't:** `{ intro h }` or `intro h` (plain) in focused lambda branches

**Background:** Lean 4 style uses `·` as the intro bullet inside `· ...` focus blocks. The middle dot `·` (NOT the bullet `•` U+2022) is the correct Unicode character.

**Reference (PR 7806, github-actions style linter):** "Constructor in `intro` should use `·` not `.`"

## `refine` Over `show` for Constructing Terms with Holes

When constructing a term with metavariables, prefer `refine` over `show` for the initial construction step.

**Do:** `refine { toFun := ..., map_add' := ... }`
**Don't:** `show ... from ...` for initial term construction

**Reference (PR 7855, riccardobrasca):** "Use `refine` instead of `show` for constructions"

## `case` Over `cases'` for Structured Case Analysis

Lean 4 prefers `case` for structured case analysis over `cases'` or `rcases` in new code.

**Do:** Use `case` for named case analysis branches
**Don't:** `cases' h` or `rcases` when `case` suffices

**Reference (PR 7855, riccardobrasca):** "Use `case` instead of `cases'` in new code"

## `aesop` Over Complex Term Construction in Tactic Mode

When a proof can be handled by `aesop`, prefer using `aesop` over building complex term proofs by hand in tactic mode. Complex term construction produces opaque definitional terms that are harder to read and reason about.

**Do:** Use `aesop` for structured, readable automation
**Don't:** Complex term construction in tactic mode when `aesop` would produce a cleaner proof

**Reference (PR 7826, ocfnash):** "Using `aesop` instead of building the term in tactic mode"

## Do Not Unfold Instance Declarations in Tactic Proofs

Let typeclass synthesis handle instance resolution. Avoid unfolding or destructing instance declarations (e.g., `instHSMul`, `instAddCommMonoid`) in tactic proofs.

**Do:** Let TC resolve instances; use the instance directly
**Don't:** `dsimp` or explicit `unfold` of instance declarations in proofs

**Reference (PR 7826, ocfnash):** "Don't unfold `instHSMul`; let TC handle it"

## `bif` for Bool-Returning Conditionals

When a conditional expression returns `Bool`, use `bif` instead of `if`.

**Do:** `bif c then ... else ...` for Bool-valued conditionals
**Avoid:** `if c then ... else ...` when the result type is `Bool`

**Reference (PR 7809, ADedecker):** "Use `bif` instead of `if` when the result is a `Bool`"

## `simp only [...]` with Explicit Lemma List Over Scattered Individual Simp Lemmas

When multiple specific lemmas are needed to close a goal, prefer `simp only [lemma1, lemma2, ...]` with an explicit list rather than scattering individual `@[simp]` lemmas.

**Do:** `simp only [mul_comm, add_assoc, sub_left_inj]`
**Avoid:** Adding many individual `@[simp]` lemmas when a targeted `simp only` with explicit list is cleaner

**Reference (PR 7894, fpvandoorn):** "Use `simp only [...]` with explicit lemma list rather than individual simp lemmas"

## `@[simp]` Only When `simp` Can Prove It Alone

Only add `@[simp]` to lemmas where `simp` alone (without additional proof steps) can close the goal. Adding `@[simp]` to lemmas that need extra non-simp steps to close the goal risks breaking downstream tests.

**Do:** Add `@[simp]` only when `simp` closes the goal on its own
**Avoid:** `@[simp]` on lemmas that require additional non-simp steps to close the goal — this causes test failures when `simp` in other files uses these lemmas

**Reference (PR 7894, eric-wieser):** "Only add `@[simp]` if `simp` can prove the result on its own"

## `simpa rw [← lemma]` Combining Rewrite and Simplify

When a rewrite in a specific direction is needed as part of a `simpa` chain, use the `rw` variant inside `simpa`.

**Do:** `simpa rw [← Ideal.ker_equiv]` — combines simplification and targeted rewriting
**Avoid:** Separate `simp` and `rw` calls when `simpa rw` combines them

**Reference (PR 7815, eric-wieser):** "This might be a place for `simpa rw [← Ideal.ker_equiv]`, combining `simp` and `rw`"

---

## Non-Terminal `simp` → `simp only [...]` or `simp?`

Non-terminal `simp` (that doesn't close the goal) should always use `simp only [...]` with explicit lemma list, or be replaced by `simp?` to see what would fire.

**Do:** `simp only [mul_comm, add_assoc] at hy`
**Avoid:** `simp` without `only` and without closing the goal — this risks non-deterministic behavior as simp lemmas change

**Reason:** Without `only`, `simp` tries all `@[simp]` lemmas. When the goal isn't closed, this can be slow and fragile. Using `simp?` shows the minimal set needed.

**Reference (PR 8005, fgdorais):** "We should refrain from using 'nonterminal simp'. If we have to do some `rw` after a plain `simp`, we should use the output of `simp?`."

## `aesop_cat` for Category Theory Proofs

In category theory, prefer `aesop_cat` for closing proposition goals. Reserve explicit `simp`/`rw` for when `aesop_cat` doesn't suffice.

**Do:** `by aesop_cat`
**Avoid:** `obviously`, `tidy`, or extensive manual `simp`/`rw` chains in category theory

**Reference (multiple PRs, joelriou):** `aesop_cat` is the standard category theory automation in mathlib4.

## `show _ from by simp` Over `exact_mod_cast` When Definitional

When the goal is definitional equality after a cast, `exact_mod_cast Iff.rfl` can replace explicit `rw`/`norm_cast` chains.

**Do:** `exact_mod_cast Iff.rfl` (for cast-heavy goals where Iff.rfl closes the goal)
**Avoid:** Multi-step `rw [h, h']; norm_cast` chains when definitional

**Reference (PR 8119, eric-wieser):** `exact_mod_cast Iff.rfl might work well here`

## `simpNF` — Bad Simp Lemma When Universal Matching

When `simpNF` reports a lemma matches too broadly, the lemma should NOT be tagged `@[simp]`. The issue is the LHS matches literally every subexpression.

**Example:** A lemma like `OfNat.ofNat _ = 0` with `no_index` on its LHS "matches literally every expression" (fpvandoorn).

**Do:** When `simpNF` fires on a lemma, investigate whether the LHS is too general
**Avoid:** Forcing `@[simp]` on a lemma that `simpNF` flags as too broad — it will cause performance issues

**Reference (PR 8006, fpvandoorn):** "This seems like a bad simplification rule, since this simplification rule tries to match against every subexpression"

## `@[simps (cfg := { simpAP osy })]` — Controlling Simp Attribute Priority

When `simps`-generated lemmas compete with each other or with existing simp lemmas, control firing order with `simpAP` in the `simps` config. Higher `simpAP` = fires earlier.

**Do:** `@[simps (cfg := { simpAP osy })]` — use this when `simps`-generated lemmas need specific ordering
**Context:** `simpAP` = simp attribute priority; controls the order simp tries lemmas

**Reference (PR 8007, eric-wieser)**

## `find!` Over `find?.getD` for Known-Present Keys

When using a `NameMap` or similar keyed structure and the key is known to be present, use `find!` rather than `find? |>.getD`.

**Do:** `hm.find! x` — concise and signals known existence
**Avoid:** `hm.find? x |>.getD` — verbose; the `getD` masks the fact that the key is known to exist

**Reference (PR 8346, jsm28):**
> Using `find!` for known-present keys in `NameMap`

## `by_cases h :` — Accessible Names Must Be Explicit

Accessible names in `by_cases` must now be declared explicitly using the `h :` syntax. The implicit inaccessible-name behavior was removed (PR 8522) because it was confusing and inconsistent.

**Do:**
```lean
by_cases h : p
· -- h : p
· -- h : ¬p
```
**Avoid:** Relying on implicit inaccessible names in `by_cases` — they no longer work. If you need a named hypothesis, use `case h :` syntax instead.

**Why:** The implicit inaccessible-name behavior in `by_cases` was removed. Named hypotheses are now explicitly required.

**Reference (PR 8533, alexjbest, kmill):**
> "In the #8522, we removed the ability to use inaccessible names in by_cases, as it was decided they were confusing. ... You can use `case` instead to keep the name."

## `obtain ⟨a, b⟩` with Anonymous Angle Brackets

Use `obtain ⟨a, b⟩` with anonymous angle brackets `⟨...⟩` for destructuring exists witnesses or product types. This is cleaner than separate `cases`/`rcases` calls.

**Do:** `obtain ⟨a, b⟩ := hwitness` — anonymous angle brackets give direct named bindings
**Avoid:** `cases hwitness with a b` or `rcases hwitness with ⟨a, b⟩` when `obtain` with anonymous brackets suffices

**Why:** `obtain ⟨a, b⟩` directly binds the destructured components as named variables, producing more robust and readable proofs.

**Reference (PR 8568, Vierkantor):** "You could also use `obtain ⟨a, b⟩` here and use the anonymous constructor."
**Reference (PR 7926, alexjbest):** "You could also `obtain ⟨a, b⟩` here and use the anonymous constructor."

## Batch 92 Signals: Golf vs Generalization

Proof golfing is accepted when it improves readability, but reviewers explicitly check whether it destroys useful generalization paths.

**Do:** Keep golf changes local and reversible; preserve statement shapes that are likely to generalize.
**Don't:** Over-compress proofs if that blocks likely future generalizations.

**Reference (PR 9205):** explicit reviewer discussion on readability gains vs generalization cost.

## Batch 92 Signals: Prefer Targeted Normalization Rewrites

For tiny commutativity/style cleanups, prefer narrow rewrites such as `simpa only [mul_comm]` over broader simplification steps.

**Do:** Use focused rewrite+`simpa only` style when the intended normalization is single-purpose.
**Don't:** Introduce broader tactic search when a one-lemma normalization closes the goal.

**Reference (PR 9209, PR 9219):** thread suggestions for narrowly targeted rewrite normal form.

## New Automation Tactics Need Scope-Accurate Names and Dedicated Tests

Automation tactics built from `aesop`/simp search should have names that match their real scope and ship with focused behavioral tests.

**Do:** narrow broad tactic names to scope-accurate names and add dedicated `test/` examples that exercise mixed cases.
**Don't:** merge ambiguous tactic names or new automation without dedicated tests.

**Reference (PR 9310, FLDutchmann/Vierkantor):** tactic naming was narrowed to `arith_mult` and landed with explicit test coverage.


## Avoid Locking Proofs to Raw `ring_nf` Output

When `ring_nf` generates large normalized expressions, avoid committing that raw shape as the long-term proof script if a smaller explicit rewrite captures intent.

**Do:** use targeted rewrites like `rw [show a * b = b * a by ring]` to state the intended commutation step.
**Don't:** rely on bulky `ring_nf`-driven equalities whose exact normalized form may change and trigger maintenance churn.

**Rationale:** explicit local rewrites are more stable across simplifier/normalizer evolution and are easier for reviewers to audit.

**Reference (PR 9313, alexjbest):** review explicitly requested replacing fragile `ring_nf` output with spelled-out rewrite equalities.

## Prefer Explicit `induction` Tactics Over Recursive Proof Definitions in Long Proofs

For long inductive arguments, reviewers prefer an explicit `induction` tactic block over hand-written recursive proof definitions.

**Do:** use `induction ... with` (or `using ...`) and keep each case explicit in the proof script.
**Don't:** encode long proof recursion in local recursive definitions when direct induction would be clearer.

**Rationale:** explicit induction blocks are easier to audit, refactor, and maintain.

**Reference (PR 10186, urkud):**
> "Generally, we try to use explicit `induction` tactic instead of using recursion in long proofs."

## Preserve `rw`-Useful Equalities in Mechanical Cleanup Sweeps

Bulk "remove unnecessary `rw`" edits should preserve rewrites that remain important for future `rw` robustness.

**Do:** keep projection/eta/normalization rewrites when they are still meaningful for `rw`, even if the current goal closes by definitional equality.
**Do:** document exception classes when automation is used (for example "projection reductions kept", "purely definitional rewrites removed").
**Don't:** delete every `rw` step solely because the present proof still compiles.

**Reference (PR 10704, Vierkantor):**
> "if the two sides happen to be definitionally equal according to `rfl`, we don't always have that `rw` sees this too."

## Stress-Test New `[gcongr]` Lemmas with Nested Composition

Global `[gcongr]` tags can have non-local search-cost effects.

**Do:** test nested-composition examples (for example `f1 (f2 (f3 x)) ≤ ...`) and check heartbeat growth before keeping a new `[gcongr]` tag.
**Don't:** keep global `[gcongr]` lemmas that cause disproportionate search blowups; narrow or drop the attribute instead.

**Reference (PR 10721, YaelDillies):**
> "Can you try an example ... and see whether heartbeats grow linearly or exponentially in the number of functions?"

## `ring1` over `ring` for Fail-Fast Tactic Behavior

When using ring-solving tactics, prefer `ring1` over `ring` when you want immediate failure feedback rather than waiting for `ring_nf` normalization.

**Do:** `ring1` — fails fast on non-ring goals
**Don't:** `ring` — waits for `ring_nf` normalization that often fails anyway

**Rationale:** `ring1` gives faster feedback and is preferred when you know the goal is a ring equality. Reviewers sometimes ask why `ring1` is chosen over `ring`.

**Reference (PR 9433, kbuzzard+Multramate):**
> "I only have terminal `ring`s, so I prefer to get notified when it fails, rather than waiting a long time for `ring_nf` to normalise and ultimately fail to close the goal."

## `Expr.betaRev` over `Expr.app` for Beta-Reduction in Meta Code

In meta/tactic code, when applying a function to arguments where the function may be a lambda, use `Expr.betaRev` for proper beta-reduction.

**Do:** `Expr.betaRev f #[a]` for applying `f : Q(α → β)` to `a : Q(α)`
**Don't:** `Expr.app f a` — this skips beta-reduction

**Reference (PR 9446, digama0):**
> "let fa : Q($β) := Expr.betaRev f #[a]" (reviewer suggestion).

## `@[simp]` Deferral for Multi-PR Evolving APIs

When a PR is part of a multi-PR series and the final simp normal form is not yet clear, authors may deliberately defer adding `@[simp]` attributes until the full API stabilizes in a later PR.

**Rationale:** Adding `@[simp]` prematurely risks simpNF linter errors when the API changes. Reviewers accept deferral when justified.

**Reference (PR 9418, jcommelin):**
> "I deliberately avoided adding the tags at this stage. There will be at least two more PRs ... I have not decided what should be the simp normal form."

## `simp_rw` over `simp` for Readability in Rewrite-Heavy Proofs

When a proof requires multiple rewrites, `simp_rw` produces more readable diffs than chaining `simp`.

**Do:** `simp_rw [h1, h2, ← h3]` — all rewrites in one step
**Don't:** `simp [h1] at h; rw [h2]; simp [h3]` — scattered rewrites

**Reference (PR 9469, j-loreaux):**

## `by_cases` over `cases` for Clean Goal Splitting

Prefer `by_cases` over `cases` for cleaner goal splitting with minimal hypothesis duplication.

**Do:** `by_cases h : P` — clean two-goal split
**Don't:** `cases h` — may duplicate hypotheses unnecessarily

**Reference (PR 9477, jcommelin):**

## `open` with `attribute [-reduction]` over Inline Repetition

For file-wide attribute settings like disabling `FunProp` reduction, prefer `attribute [-reduction] FunProp` in the file header via `open` rather than repeating the attribute inline.

**Do:** `attribute [-reduction] FunProp` in file header
**Don't:** repeating inline `attribute [-reduction]` at each declaration site

**Reference (PR 9405, eric-wieser):**

## `singlePass := true` in `simp_rw` for Lean 4.3124 Compatibility

Post-lean4#3124, `simp_rw` can infinite-loop. Use `simp_rw (config := {singlePass := true})` to fix.

**Reference (PR 9500):**

## `positivity` over Manual Nonnegativity Reasoning

Replace explicit `mul_nonneg`, `div_nonneg`, `norm_nonneg`, `pow_nonneg` with `{by positivity}` throughout analysis/measure theory.

**Reference (PRs 9547-9549):**

## `all_goals positivity` with `field_simp`

Batch-discharge multiple side conditions using `all_goals positivity` with `field_simp`.

**Reference (PRs 9548-9549):**

## `contrapose!` + `rcases` over `by_contra` Chains

Replace verbose `by_contra` + `rwa [not_tendsto...] at h` chains with `contrapose! hxy` + `rcases`.

**Reference (PR 9523):**

## Capture Hypotheses for `gcongr`

When a bound is needed by a later `gcongr` call, extract it explicitly: `have := ha.1.le -- needed to discharge a side goal`.

**Reference (PR 9549):**

## `deriveBool` Replaces Manual `haveI'` in Norm Num Extensions

In norm_num extensions, using `deriveBool` rather than manually constructing `haveI'` instances.

**Reference (PR 9532, dwrensha):**
> "are these `haveI'` lines serving any purpose?" — signals preference for removing unnecessary code

## `dsimp` before `ext` for Performance

Placing `dsimp` before `ext` reduces unification work significantly — can yield 58-95% instruction reduction.

**Do:** `dsimp` first, then `ext`
**Don't:** `ext` without preceding `dsimp` in performance-critical proofs

**Reference (PRs 9636, 9637, mattrobball+grunweg):**
> "Can you leave a comment somewhere that the extra dsimp is for performance?"

## Avoid Spawning Goals from Rewrite

Prefer rewrites that don't create new unsolved goals. If a rewrite requires a missing hypothesis, restructure rather than spawn goals.

**Do:** `rw [← ρ.sum_eq_one hx₀, finsum_eq_sum]` — no new goals
**Don't:** `rw [lemma]` when it creates an unsolved subgoal

**Reference (PR 9635, ocfnash):**
> "Spawning a new goal from a rewrite with a missing hypothesis should be avoided"

## `erw` Avoidance

Prefer explicit `have : ... := rfl` over `erw` for clarity.

**Reference (PR 9635, ocfnash):**
> "I slightly prefer avoiding the `erw`"

## `congr! 1` in Calc Blocks

In `calc` blocks, `congr! 1` (aggressive) is preferred over plain `congr` when normal `congr` doesn't fully simplify.

**Reference (PR 9665, adamtopczewski+jcommelin):**

## `zero_pow (Fact.out...).ne_zero` over `pos`

For `zero_pow` on ℕ-to-ℤ coercions, prefer `ne_zero` over `pos` — cleaner and more direct.

**Reference (PR 9611):**

## Structural Induction Principle over Manual Case Analysis

Use the structural induction principle (e.g., `CliffordAlgebra.induction`) rather than manual case analysis.

**Reference (PR 9718, eric-wieser):**
> "You should be able to use `induction y using CliffordAlgebra.induction` here"

## `induction` over `induction'`

Prefer `induction` over `induction'` in proof scripts.

**Reference (PR 9780):**

## `aesop` over `tauto` for Graph Adjacency Proofs

`aesop` handles graph-theoretic logical goals that `tauto` misses.

**Reference (PR 9736, Parcly-Taxel):**
> "`aesop` works here" (graph adjacency)

## `obtain` + `eq_or_ne` for Readable Proof Golf

Use `obtain` with `eq_or_ne` for readable proof golf rather than verbose case analysis.

**Reference (PR 9734, YaelDillies):**
> "Use `obtain` along with `rfl` and `eq_or_ne` for shorter proofs which are still readable"

## `fun_prop (disch:=trace_state;sorry)` Debugging Strategy

When `fun_prop` fails, use `disch:=trace_state;sorry` to see which subgoals need explicit arguments.

**Reference (PR 9734, lecopivo):**
> "A useful strategy is `fun_prop (disch:=trace_state;sorry)` to see what was sorried"

## Eta Expansion > Lets for Performance

Eta expansion (not `let` bindings) is the real performance issue. Using inherited structure fields (`toCommRing`) preferred over manual field repetition.

**Reference (PR 9855, eric-wieser):**
> "Eta expansion > lets" — the performance concern is eta expansion, not `let` itself

## `closure_induction` Dual via MulOpposite

`closure_induction_right` proved via `closure_induction_left (s := MulOpposite.unop ⁻¹' s)` — proof reuse by opposing the generating set.

**Reference (PR 9861, adomani+eric-wieser):**

## Calc-Style Proof for Long Rw Chains

`calc` blocks preferred over long rewrite chains for readability.

**Reference (PR 9851):**

## `Icc 0 1` Without Explicit Type Annotation

`Icc 0 1` (Lean infers ℝ) preferred over `Icc (0 : ℝ) 1`.

**Reference (PR 9873, Parcly-Taxel):**

## Scoped Instance Deactivation with `attribute [-instance]`

Using `namespace Finite` + `attribute [-instance] Fin.instMulFin` scoped to avoid global instance interference.

**Reference (PR 9879, joelriou+chrisflav):**

## `Subtype.mk <| by` Idiom for Readable `toFun`

Writing action `toFun` as `Subtype.mk (Y.ρ g y.val) <| by intro hx; ...` instead of nested `Exists` destructuring.

**Reference (PR 9879, joelriou):**

## `cases h with` + Dot Notation over `case X =>` Style

Prefer `cases h with` combined with dot notation over legacy `case X =>` style.

**Reference (PR 9902):**

## `rintro` over `obtain`/`cases` Chains

Prefer `rintro` over `obtain`/`cases` chains for destructuring.

**Reference (PR 9992, jcommelin):**

## `obtain ⟨u, rfl⟩` Immediate Rewrite Pattern

Use `obtain ⟨u, rfl⟩` to immediately rewrite the obtained equality.

**Reference (PR 9962):**

## `simp only` over Bare `simp`

Prefer `simp only [...]` over bare `simp` for explicitness.

**Reference (PR 9945, eric-wieser):**

## `have ... := ...` Style over `apply_rules`

`have ... := ...` style preferred over `apply_rules`.

**Reference (PR 9933):**

## Empty-State UX Messaging

When no edits are required, explicit "No edits required." messages.

**Reference (PR 9996, digama0):**

## `@` as Code Smell

Explicit canonical names should be preferred over `@` to force implicit explicitness.

**Reference (PR 10057, kbuzzard):**
> "`@` is usually regarded as a code smell"

## `iterate N tactic` for Repeated Identical Tactic Calls

Use `iterate N tactic` for repeated identical tactic calls (e.g., `iterate 4 continuity`).

**Reference (PR 10057, kbuzzard):**

## `unfold` is a Code Smell

Prefer simp-able lemmas over `unfold` for definitional cleanup.

**Reference (PR 10057, kbuzzard):**
> "unfold is usually regarded as a code smell as well"

## `refine'` over `calc` for Golf

Prefer `refine'` over `calc` for proof golf — `calc` blocks are rarely used in mathlib.

**Reference (PR 10076, semrl):**
> "Instead of `calc`, you could use `refine'`"

## `let` for Data, `have` for Proofs

Explicit discipline: `let` for definitional data, `have` for proof construction.

**Reference (PR 10057, kbuzzard):**

## Structure Field Completion Without Intros

When filling in structure fields, place variables left of `:=` rather than using `intro` blocks.

**Reference (PR 10057, kbuzzard):**
> "you don't need `intro`s when filling in structure fields: you can just put the variables left of the `:=`"

## Use `congr_arg₂` + `sum_congr rfl` over Fragile `rw` Chains

**Reference (PR 10158):**

## Prefer `simp` When It Can Solve — Remove Manual Proofs

**Reference (PR 10154):**

## Remove Unnecessary Code Rather Than Leaving Commented

**Reference (PR 10154):**

## `OrderDual` Dual Trick

Use `OrderDual` to write dual propositions efficiently.

**Reference (PR 10280, sgouezel):**

## `calc` Blocks Need More Than `simp only [pow_add]`

In calc blocks, `simp only [pow_add]` alone is insufficient — need full lemma chains.

**Reference (PR 10268, sgouezel):**

## No Sorry Lemmas in Merged PRs

No sorry lemmas should remain in merged PRs.

**Reference (PR 10379, eric-wieser):**

## No Single-Char Typo PRs

Single-character typo PRs are disliked by maintainers.

**Reference (PR 10386, jcommelin):**
> "I am not excited about single character typo PRs"

## Avoid Heavy Tactics for Trivial Goals

Avoid heavy tactics (`nlinarith`, `field_simp`) for trivial goals — prefer library norms.

**Reference (PR 10377, loefflerd):**

## 1-Liner Proofs After Reviewer Flags Longer Proof

After reviewer flags a longer-than-necessary proof, golf to 1-liner.

**Reference (PR 10345):**

## `nofun` for `¬...Nil` Lemmas

Use `not_nil_cons ... := nofun` as compact proof for `¬...Nil` lemmas.

**Reference (PR 10329, kmill):**

## Prefer Explicit `g` Goal Param over `← getMainGoal`

In Lean 4, prefer explicit `g` goal param over `← getMainGoal`.

**Reference (PR 10393):**

## `contrapose!` over Manual Contrapositive

Use `contrapose!` instead of manual contrapositive chains.

**Reference (PR 10419, jcommelin):**

## `borelize G; rfl` Pattern

For proving equality of definitions that need Borel structure, use `borelize G; rfl` idiom.

**Reference (PR 10436, sgouezel):**

## `have := expr` over `have : term := expr`

When RHS is direct, prefer `have := expr` over `have : term := expr`.

**Reference (PR 10484):**

## `decide` in Attribute Positions

Use `decide` in attribute positions rather than `by decide`.

**Reference (PR 10484):**
