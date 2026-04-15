# Meta Code Conventions

## Unsafe Functions Need Docstrings Explaining Why They're Unsafe

Functions that assert data validity without proving it are marked `unsafe`. The docstring must explain what the caller must guarantee.

**Do:** Document the precondition that the caller must satisfy before calling the unsafe function.
**Don't:** Mark functions `unsafe` without explaining the invariant the caller must preserve.

(PR 3404)

## Use `withUnpickle` to Avoid Use-After-Free Bugs

Calling `.1` (projection) directly on `unpickle` results risks use-after-free bugs in the Lean 4 memory model.

**Do:** Use `withUnpickle` which manages the lifetime of the unpickled data safely.
**Don't:** Call `.1` on raw `unpickle` results.

(PR 3404: "Do NOT access unpickle results via `.1` — this risks use-after-free bugs")

## `isDefEq` Does Not Typecheck

`isDefEq` compares expressions for definitional equality without typechecking them. When comparing `toExpr` or `toTypeExpr` results, add explicit typechecks.

**Do:** Add explicit typechecks before using `isDefEq` on `toExpr` / `toTypeExpr` values.
**Don't:** Assume `isDefEq` verifies types — it only checks definitional equality of the term structures.

(PR 3430)

## Parser `.missing` Nodes Require Defensive Coding

When parsing or traversing syntax, `.missing` nodes indicate parse failures. Metaprograms must handle these defensively or they will silently break invariants.

**Do:** Check for `.missing` nodes and either error or skip them explicitly.
**Don't:** Assume all syntax nodes are well-formed without checking for `.missing`.

(PR 3427)

## `note` Returns `(term, newGoal)` in Tactic Code

When using `note` inside tactic code, it returns a pair where the second element is the new goal.

**Do:** Destructure as `let ⟨p, goal'⟩ := Note ... in ...` and use `goal'` for subsequent tactics.
**Don't:** Ignore the goal part or assume `note` returns only the term.

(PR 3516)

## `elabTermWithHoles` Returns `(type, newGoal)`

When using `elabTermWithHoles`, the return value is a pair: the synthesized type and the remaining goal.

**Do:** Destructure as `(type, newGoal)` and pass `newGoal` to subsequent tactic steps.
**Don't:** Treat the return as a single value or discard the new goal.

(PR 3516)

## `mkAppM` Checks for Unassignable Metavariables

`mkAppM` checks that the result does not contain unassignable metavariables — it does not check for all metavariables.

**Do:** Be aware that `mkAppM` may succeed even when the result contains assignable metavariables introduced during constant instantiation.
**Don't:** Rely on `mkAppM` to reject all metavariable scenarios.

(PR 3610)

## `withNewMCtxDepth` Makes Most Metavariables Unassignable

After `withNewMCtxDepth`, most existing metavariables become unassignable. Only metavariables created during constant instantiation remain assignable.

**Do:** Understand this invariant when debugging metavariable assignment failures inside `withNewMCtxDepth` blocks.
**Don't:** Assume all metavariables from the outer context remain assignable inside the block.

(PR 3610)

## Lambda Abstraction in `norm_num` Proofs Hinders Subterm Sharing

When implementing `norm_num` rewrite rules, lambda-abstracting subterms prevents pointer sharing for identical subterms, which is important for efficiency.

**Do:** Avoid unnecessary lambda abstraction in `norm_num` proof terms when subterms are repeated.
**Don't:** Abstract subterms into lambdas when the same subterm appears multiple times and sharing would help.

(PR 3892: "Lambda in `norm_num` body: This makes it impossible for the pointer sharing for subterms to work")

## Use `natLit!` for Quoted Natural Literals with Known Type

When elaborating a quoted natural number literal with a known type, prefer `natLit!` over `natLit?` — `natLit!` produces a compile-time error on malformed input, while `natLit?` returns an option.

**Do:** `natLit! "42"` when the type is known to be `Nat`.
**Don't:** `natLit?` when failure should be a hard error rather than an option.

(PR 3892)

## Quotient Type Structure Parameters Can Cause Type Mismatch

When constructing `R ⧸ I` or similar quotient types, the structure parameters (reducible arguments) can cause type mismatch errors in meta code.

**Do:** Be aware that quotient structure parameters may need explicit handling in meta-level term construction.
**Don't:** Assume quotient types elaborate the same way as in regular term mode.

(PR 3892)

## Meta Code Needs Proper Namespace Qualification

Meta declarations (functions, tactics, macros) need the same namespace hygiene as regular code.

**Do:** Qualify all meta declarations in their proper namespace.
**Don't:** Leave meta declarations un-namespaced or partially qualified.

(PR 3808)

## `change` with Placeholder `?_` Doesn't Work as Expected

`change` followed by `?_` does not produce the intended placeholder goal. Structure updates should be done differently.

**Do:** Use explicit structure update syntax or `set` rather than `change ... ?_` for placeholder goals.
**Don't:** Rely on `change ... ?_` to create metavariable goals.

(PR 3582)

## `to_additive existing` for Pre-Existing Additive Declarations

When the additive counterpart already exists in the file, use `to_additive existing ExistingName` rather than plain `to_additive`.

**Do:** `@[to_additive existing map_neg]` when `map_neg` already exists.
**Don't:** Plain `@[to_additive]` when the target already exists and would cause a duplicate-name error.

(PR 3449)

## `let goal ← getMainGoal` in MetaM, Not `let goal := ← getMainGoal`

In MetaM blocks, use `let goal ← getMainGoal` (with `←`) rather than `let goal := ← getMainGoal` (with `:=`). The latter form can bind the goal incorrectly.

**Do:** `let goal ← getMainGoal` for goal manipulation in MetaM
**Don't:** `let goal := ← getMainGoal` — the `:=` form can cause binding issues

**Reference (PR 6221, kmill):**
> "This switches to `let goal ← getMainGoal` notation in a few places instead of `let goal := ← getMainGoal`"

## Use `initialize registerTraceClass` Over Debug Flags

When implementing tactics, use the standard `initialize registerTraceClass` interface instead of debug flags.

**Do:**
```lean
initialize registerTraceClass `Tactic.compute_degree

syntax (name := computeDegree) "compute_degree" "!"? : tactic
```
**Don't:** Use `debug Bool := false` parameter for trace output — use the trace class system instead

**Reference (PR 6221, kmill):**
> "Let's not use a debug flag. Instead let's use the standard interface of a trace option."

## Instantiate Metavariables Before Using Them in `apply_fun` and Similar Tactics

When a metavariable appears in the goal type and `apply_fun` or `congr` fails, instantiate the metavariables first.

**Do:**
```lean
let (yesMV, noMV) := ← mvs.partitionM fun mv =>
    return hasExprMVar (← instantiateMVars (← mv.getDecl).type)
```
**Don't:** Use `mv.getDecl.type` without `instantiateMVars` when metavariables may be unassigned

**Reference (PR 6221, kmill):**
> "Need to make sure to instantiate metavariables" when using `partitionM` on goal metavariables.

## Wrap Tactic Function Bodies in `Id.run do` for Early Returns

When implementing multi-case tactic functions with early returns, wrap the body in `Id.run do` so that `return` exits early from the function rather than from the monad.

**Do:**
```lean
def twoHeadsArgs (e : Expr) : Name × Name × Name × List Bool := Id.run do
  let (eq_or_le, lhs, rhs) := match e.getAppFnArgs with ...
  return (name, lhs, rhs, sides)
```
**Don't:** Write multi-case functions without `Id.run do` when early returns are needed

**Reference (PR 6221, kmill):**
> "If you wrap it in `Id.run do`, then you can make use of early return to make it a bit easier to read."

## Use `noncomputable` to Stop Excess Compilation

When a definition would cause compilation time issues due to its interaction with the typeclass elaborator, mark it `noncomputable` with a comment linking to the upstream issue.

**Do:** `noncomputable def adjointAux : (E →L[𝕜] F) →L⋆[𝕜] F →L[𝕜] E` — with a comment referencing the Lean 4 issue
**Don't:** Leave a definition un-marked when it causes compilation timeouts or excess elaboration

Add a tracking issue link in the comment: `-- leanprover-community/mathlib4#7103` so future maintainers know why the `noncomputable` was added and when it can be removed.

(PR 6996, referencing leanprover-community/mathlib4#7103)

## `where` Syntax for Bundled Structure Fields with Docstrings

When a structure has many fields with docstrings, the `where` syntax can provide cleaner separation than a single `:=` block with all fields listed.

**Do:**
```lean
structure Factorisation {X Y : C} (f : X ⟶ Y) where
  /-- The midpoint of the factorisation. -/
  mid  : C
  /-- The morphism into the factorisation midpoint. -/
  ι   : X ⟶ mid
  /-- The morphism out of the factorisation midpoint. -/
  π   : mid ⟶ Y
  /-- The factorisation condition. -/
  ι_π : ι ≫ π = f := by aesop_cat
```

**Don't:** Use `where` without docstrings when the `:=` form with inline doc comments would be cleaner.

The `where` syntax is especially useful for structures with many fields where docstrings help explain each field's role.

(PR 6966, javra on `CategoryTheory.Factorisation`)

## `where` Sections for Organizing Related Instance Sections

When a file has multiple related `section` blocks (e.g., a theorem with multiple variable scopes), `where` blocks can provide better locality than top-level `variable` declarations.

**Do:** Use `variable ... in` or `section` blocks scoped to specific theorems when the same variables appear in many related lemmas.
**Don't:** Pollute the top-level namespace with `variable` declarations that only apply to a few lemmas.

For large refactors involving many structure instances (e.g., PR 6996 moving `center.instNonUnitalCommSemiring` into a `section NonUnitalNonAssocSemiring`), wrap the scope with a `section`/`end` pair and use `variable ... in` for scoped declarations.

(PR 6996, refactoring center instances into scoped sections)

## `rw?` Should Use Minimal Imports for Actionable Suggestions

When implementing rewrite suggestion tactics, keep the import set as small as possible. Too many imports causes `rw?` to produce too many suggestions, overwhelming the single useful one.

**Do:** Run `rw?` with the minimal import set needed to reproduce the goal
**Don't:** Run `rw?` with a heavy import environment (e.g., full `Mathlib`) when testing a specific rewrite suggestion

**Why:** Heavy imports add many competing lemmas and types, flooding the suggestion list with noise. A minimal import set produces a single clean suggestion.

**Reference (PR 7267, digama0):**
> "I think the issue might be that we're running with too many imports... The `rw?` tactic is getting too many results to suggest from."

## Use `attribute [refl] Eq.refl` for Focused `rw?` Suggestions

When you need a single `rw?` suggestion and the environment is noisy, add `attribute [refl] Eq.refl` locally. This limits suggestions to a single clean answer.

**Do:** `attribute [refl] Eq.refl` — when added locally, produces one focused suggestion
**Don't:** Rely on the global `rw?` suggestion when many competing lemmas are in scope

**Reference (PR 7267, digama0 + adomani):**
> "Maybe `attribute [refl] Eq.refl` would help — then there is only one suggestion."

## Add Test Cases for All Meta-Level Changes

When changing meta-level code (tactics, pp options, elaborator behavior), add explicit test cases demonstrating the new behavior.

**Do:** Add `example` declarations or `#guard_msgs` tests for meta changes (pp.beta, pp.unicode, new elaborator behavior, new tactic output)
**Don't:** Submit meta-level changes without concrete test cases showing before/after behavior

**Also:** Ask specifically about the head function or elaborator behavior in review when the diff is unclear:
> "Should there be a test case for this? Something like `example (x : Nat) : Nat := pp.beta (fun x => x + 1) x`?"

**Reference (PR 7205, PR 7207, Vierkantor):**
> "Should there be a test case for this?"
> "Is there a test for the reducible head function behavior?"

## Do Not Drop `Simp.Result` in Abstraction Layers

When implementing abstraction layers that consume and propagate simp results (e.g., `AtomM.addAtom`), never silently discard the `Simp.Result`. The simp result carries proof-relevant information (simplified expression, proof term) that may be needed downstream.

**Do:** Use `addAtomWithResult` when downstream code needs the simp result; use `addAtom` only when only the index is needed
**Don't:** Call `addAtom` when the simp simplification result is actually needed downstream

**Why:** `addAtom` internally runs `evalAtom` and gets a `Simp.Result`, but discards it. Downstream code (like `ring`'s `evalAtom`) may need the proof term from the simp result to properly handle the simplification. Discarding it forces re-computation or loses information.

**Reference (PR 7230, digama0):**
> "I don't think it's ever correct to use `addAtom` rather than `addAtomWithResult` here. The issue is that `addAtom` discards the `Simp.Result` from `evalAtom`, which is wrong because `evalAtom` may have simplified something. This is a problem in the existing code, not just in the proposed change."

**Also:** When refactoring such abstraction layers, add docstrings explaining when to use each variant:
```lean
/-- Use `AtomM.addAtomWithResult` if you need to keep track of a simplification
performed via `Atom.Context.evalAtom`. -/
def AtomM.addAtom (e : Expr) : AtomM Nat := return (← AtomM.addAtomWithResult e).1
```

## Linter Code Written in Python Is Fragile; Lean Is Preferred

Meta-level automation (linters, formatters) should be written in Lean when possible. Python scripts that parse Lean code are inherently fragile because they don't track Lean's elaboration state.

**Do:** Implement linters as Lean code (e.g., `@[simpNF]` attribute handlers in Lean) that can access the full elaboration state
**Don't:** Write Python scripts that try to parse or lint Lean code outside of Lean's own elaboration

**Rationale:** Python-based linting can't see Lean's elaboration context, so it misses cases that only the Lean elaborator would catch. Lean-native linting is more robust and maintainable.

**Reference (PR 7446, eric-wieser):**
> "Linters should be written in lean, not python... I think the fundamental problem is that this is a linter implemented in python, which can't see the lean elaboration context."

## Meta-Level Changes Require Corresponding Test Cases

When changing meta-level code (linters, tactics, formatters), add test cases to verify the change works correctly. A meta-level change without tests is a regression risk.

**Do:** Add tests to `test/` files that verify the linter/tactic behavior after the change
**Don't:** Merge meta-level changes without any test validation

**Reference (PR 7439, alexjbest):**
> "Can you add some tests to `test/linarith.lean` for these changes?"

## Place Utility Functions in `Mathlib/Lean/Meta/Basic.lean`

When defining meta-level helper functions or utilities that are used across multiple files, place them in the appropriate location in `Mathlib/Lean/Meta/` (e.g., `Basic.lean` for foundational utilities).

**Do:** `Mathlib/Lean/Meta/Basic.lean` for general meta utilities
**Don't:** Scatter meta utilities across random files without a natural home

**Rationale:** Centralizing meta utilities makes them discoverable and reusable. `Basic.lean` is the conventional home for foundational meta-level helpers.

**Reference (PR 7527, eric-wieser):**
> "Could we add it to `Mathlib/Lean/Meta/Basic.lean`?"

## Use `theorem` for Purely Propositional Declarations, `def` for Data

When a declaration is purely propositional (no data is computed), use `theorem` rather than `def`. This makes the declaration kind accurate and prevents misuse.

**Do:** `theorem forall_sum_pi {f : ι → Type*} [∀ i, AddCommMonoid (f i)] ...`
**Don't:** `def forall_sum_pi` when the declaration is purely propositional

**Rationale:** `theorem` signals that the declaration is purely propositional, while `def` suggests data is involved. Accurate declaration kinds prevent confusion.

**Reference (PR 7567, eric-wieser):**
> "These should be `theorem`s, not `def`s."

## Performance Improvements Require Benchmarking Before Merge

Performance-related changes (especially compilation speedups or heartbeat reductions) need benchmarking to verify they actually help and don't cause regressions elsewhere.

**Do:** Benchmark performance changes against the baseline before requesting merge
**Don't:** Merge performance "improvements" without measurement — a speedup in one place may cause slowdown elsewhere

**Rationale:** Performance effects can be non-local. Benchmarking ensures changes actually improve overall performance and don't just shift the cost.

**Reference (PR 7584, eric-wieser):**
> "We should probably benchmark this before merging... A speedup in one place might be a slowdown somewhere else."

## Space After `←` in Do-Blocks

In `do` blocks, use a space after the `←` arrow for readability.

**Do:** `x ← expr`
**Avoid:** `x←expr` without space

**Reference (PR 7890, thorimur):** "Use a space after `←` in do-blocks"

## Use Interpolated Strings in `throwError` Messages

When writing error messages in meta code, use interpolated strings (`s!"..."`) for readable, variable-containing error output.

**Do:** `throwError s!"Unexpected expression: {e}"`
**Avoid:** String concatenation or hard-coded error messages without interpolation

**Reference (PR 7890, thorimur):** "Use interpolated strings in `throwError` messages"

## Doc Comments for Example Purposes in Meta Code

When implementing meta-level helpers (tactics, parsers), add doc comments that describe the purpose of example code or illustrate intended usage.

**Do:** Add example doc comments explaining what a helper does
**Avoid:** Undocumented meta helpers without any example or purpose description

**Reference (PR 7890, thorimur):** "Add a doc comment for the example purpose"

## `#align` State Wrapped in `Thunk` for Lazy Evaluation

The environment state for `#align` is wrapped in `Thunk` because downstream projects rarely query it. Only when new `#align` statements are added does the lazy work execute.

**Rationale:** Wrapping in `Thunk` defers the alignment state computation. For most users (who never write `#align`), this avoids unnecessary work on every `import Mathlib`.

**Comment format:** `-- wrap state in `Thunk` as downstream projects rarely actually query it; it only gets queried when new `#align`s are added.`

**Reference (PR 8199, eric-wieser):**
> "Let's update this comment to `-- wrap state in `Thunk` as downstream projects rarely actually query it; it only gets queried when new `#align`s are added.`"

## `#align` Duplication Check Should Stay in CI

The `#align` duplication check should not be removed entirely — it catches mistakes such as blindly copying align statements or accidental find-and-replace that touches the LHS of an align.

**Do:** Keep the duplication check; consider making it a linter pass or gating it behind a `CI` variable
**Avoid:** Removing the duplication check altogether — it has caught real mistakes

**Reference (PR 8199, eric-wieser):**
> "It prevents people blindly copying align statements, or making an accidental find and replace that touches the LHS of an align. I've had it catch mistakes multiple times."

## `@[grw]` Attribute for Rewrite-Specialized Lemmas

The `@[grw]` attribute tags lemmas for the `grw` (generalized rewrite) tactic, which handles relation-specific rewrite steps (e.g., `<`, `≤`). Lemmas tagged `@[grw]` are entered into the discrimination tree used by `grw`.

**Do:** Tag relation-specific rewrite lemmas with `@[grw]` when implementing `grw`-style tactics
**Also:** Provide `@[grw]`-compatible lemmas with proper argument ordering — the tactic requires a specific argument order

**Reference (PR 8167, sebzim4500 + fpvandoorn):**
> "I believe there are some old review unresolved/unanswered comments, could you take another look at those?"
> "This sounds like something to be implemented with discrimination trees. I don't think there is any ready-to-use mechanism for making a `@[grw]` attribute that adds stuff into a discrimination tree, right?"

## `simp (config := { singlePass := true })` With Comment When Restoring

When a `simp` configuration option like `singlePass := true` is needed for correctness and was previously removed, restore it with a comment explaining the PR reference.

**Use:**
```lean
simp (config := { singlePass := true }) only [hausdorffDist_comm] -- needed for #9928
```
**Avoid:** Removing `singlePass` configuration without understanding why it was needed; or removing it without noting the regression

**Why:** The `singlePass` option prevents certain non-termination or incorrect simplification paths. When it was removed during refactoring and causes a regression, it should be restored with a PR reference comment.

**Reference (PR 8386, mattrobball):**
> "Haha. I merged this one without benching. It used to be `simp (config := { singlePass := true }) only [hausdorffDist_comm]` From #9928. Maybe restoring with a comment to fix?"

## `def fix?` for Partial Definitions That Might Fail

When defining a function that represents a partial algorithm (i.e., it may fail to find a result), use `def fix?` as the naming convention rather than just `def fix`.

**Do:** `def fix? (x : α) : Option β` — clearly signals partiality
**Don't:** `def fix (x : α) : Option β` — suggests totality

**Rationale:** The `?` suffix follows the convention for partiality in functional programming (like `find?` vs `find`). It makes the partial nature of the function immediately visible in the name.

**Reference (PR 8433, fpvandoorn):**
> "Could we rename `def fix?`?"

## Qq-ify Should Be Comprehensive Across a Module

When Qq-ifying a module, extend it to follow-up functions as well.

**Do:** Qq-ify `synthesizeUsingTactic'` alongside `synthesizeUsingTactic`
**Don't:** Qq-ify one function but leave related functions unchanged

**Reference (PR 9421, dwrensha):**
> "Maybe not for this PR, but consider Qq-ifing `synthesizeUsingTactic'` too."

## Compile-Time vs Runtime Instance Search Distinction in Qq Variants

Qq variants can differ in when instance search happens: compile-time vs runtime.

**Reference (PR 9421, eric-wieser):**
> "this version does the instance search (from the local `Field α`) at compile time rather than each time the tactic is run."

## `suppress_compilation` Attribute for Development

Use `suppress_compilation` attribute to suppress compilation warnings during development of complex proofs.

**Reference (PR 9556):**

## `termination_by` Explicit Param

Prefer `termination_by x => x` over `termination_by _ => x` — explicit naming is expected style.

**Reference (PRs 9648, 9640):**
> Reviewers consistently prefer explicit over underscore in `termination_by`

## `funextN` / `funext1` MetaM Helpers

New MetaM helpers for applying `funext` N times or once, respectively, introduced for the `mk_eq` attribute.

**Reference (PR 9659):**
> `mvarId.funextN` for multi-variable funext, `mvarId.funext1` for single-variable

## `mk_eq` Attribute

New attribute generating equality lemmas `foo_eq : @foo = fun ... ↦ _` (vs `mkIff` which generates iff lemmas).

**Reference (PR 9659):**
> Generalization of the `mkIff` attribute pattern

## `withSynthesize` for Meta/Elaborator Tactics

Use `withSynthesize | withMainContext` pattern for elaborators that need to synthesize universe metavariables before pretty-printing.

**Reference (PR 9650):**

## Preprocessor Bail-Out Guard

Use `if e.hasLooseBVars then return s else` with "should be rewritten" comment as a preprocessor bail-out guard.

**Reference (PR 10343):**

## `mono_ac` Naming Convention

Use `mono_ac` as naming convention for monotonicity with algebraic manipulations.

**Reference (PR 19408, urkud):**

## `#noalign` for Intentional Omissions

Use `#noalign` for intentional omissions in forward-porting.

**Reference (PR 19408, eric-wieser):**
