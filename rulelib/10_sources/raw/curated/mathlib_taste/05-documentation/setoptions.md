# `set_option` Documentation

## Comment Non-Default Options

When enabling non-default `set_option` values, document the reasoning in a comment. Future maintainers need to understand why the option was modified.

**The comment must include:**
- What the option controls
- Why the non-default value was chosen
- What the consequence of the default would be (e.g., 7-10 percent slowdown)

**Example:**
```lean
-- 7-10% slowdown is unacceptable for this compute-heavy file
set_option synthInstance.cachettl 512
```

## Prefer Local Scope: `set_option ... in`

When an option change is needed for one declaration or one local block, scope it locally.

**Do:** `set_option linter.deprecated false in theorem ...`
**Don't:** Toggle an option off and then manually toggle it back on later.

## Do Not Guess the Previous Option Value

Manual turn-it-back-on edits assume you know the old value. Use lexical scoping instead, so restoration is automatic.

## Promote Repeated Option Workarounds to One File-Level Setting

When many declarations in one file need the same temporary option value, centralize it.

**Do:** Set the option once at file scope with one local rationale and cleanup path.
**Don't:** Repeat the same `set_option ... in` workaround across many declarations in the same file.

## Deprecated-Linter Exceptions Must Be Narrow

Compatibility shims may require temporary deprecated-linter exceptions, but they must stay tightly scoped.

**Do:** Limit deprecated-linter disablements to the smallest declaration or section.
**Don't:** Disable deprecated linting for an entire file as a convenience shortcut.

## Global Linter Policy Changes Need In-Tree Rationale

When changing lint behavior in scripts or shared tooling, keep rationale in source, not only in review chat.

**Do:** Add a short source comment explaining why the linter is disabled or filtered, with cleanup criteria when known.
**Don't:** Rely on Zulip or PR-thread context alone for global lint-policy changes.

## Workaround Options Need Upstream Tracking

Compiler and elaborator workarounds should be reversible once upstream fixes land.

**Do:** Add a nearby TODO comment with upstream issue context when introducing workaround options or syntax escapes.
**Don't:** Leave workaround-only option changes without a tracked removal path.

## Scope `synthInstance.etaExperiment` to the Smallest Site

Eta-experiment options are temporary compatibility tools and should stay narrowly contained.

**Do:** Apply `set_option synthInstance.etaExperiment true in` only around the declarations that need it, with a nearby removal note.
**Don't:** Enable `synthInstance.etaExperiment` broadly across a file as a default porting strategy.

## Scope `synthInstance.checkSynthOrder` Locally and Document Why

Search-order workarounds should be local and justified.

**Do:** Use `set_option synthInstance.checkSynthOrder false in` at the smallest declaration block and add a nearby note describing the local instance interaction.
**Don't:** Disable synth-order checks broadly or without explaining why local instance synthesis breaks.

## Do Not Treat `etaExperiment` as a Lint Fix

A declaration that passes with eta-experiment enabled can still fail linting in the default environment.

**Do:** Re-check lint and simplification behavior with default options before removing `@[nolint ...]` or changing `@[simp]` attributes.
**Don't:** Drop established lint suppressions or simp interfaces only because an eta-experiment run succeeds locally.

## Use `pp.all` for Debugging and Record the Result

Deep elaboration mismatches are easier to diagnose with fully explicit pretty-printing.

**Do:** Temporarily enable `set_option pp.all true` during diagnosis and summarize unresolved findings in a nearby `Porting note:`.
**Don't:** Leave unresolved elaboration diagnostics only in PR discussion without a source-level breadcrumb.

## Relaxed Linter Rules Must Include Immediate Cleanup

When a linter rule is relaxed in shared tooling, apply easy local cleanup in the same PR.

**Do:** Fix straightforward style violations that the old rule flagged while landing the rule adjustment.
**Don't:** Expand linter exceptions and leave obvious low-cost cleanup for later.

## Scope `linter.uppercaseLean3` Exceptions to One Site

Uppercase Lean 3 naming compatibility should be a narrow local exception.

**Do:** Use `set_option linter.uppercaseLean3 false in` at the exact declaration or `#align` that needs it.
**Don't:** Disable `linter.uppercaseLean3` across a full file or broad section for a single compatibility case.

## Calibrate `maxHeartbeats` with `count_heartbeats`

**Do:** Measure declarations with `count_heartbeats in` and derive `maxHeartbeats` limits from that output.
**Don't:** Set heartbeat limits by guesswork or by one-off local intuition.

## Round Heartbeat Limits Up to Stable Buckets

**Do:** Round `maxHeartbeats` to a coarse stable bucket so small elaboration drift does not trigger repeated edits.
**Don't:** Tune each declaration to the smallest exact passing number after minor changes.

## Justify `maxHeartbeats` Increases Locally

Heartbeat bumps are temporary performance workarounds and must be tracked for removal.

**Do:** Add a nearby `Porting note:` that states why `maxHeartbeats` is needed and links an upstream issue or blocker.
**Don't:** Raise `maxHeartbeats` without a local diagnosis and a clear removal path.

## Prefer Local Deinstancing Before Heartbeat Increases

Typeclass timeouts should be solved by reducing conflicting search space before raising resource limits.

**Do:** Disable or section off problematic local instances first when synthesis loops appear.
**Don't:** Use large `maxHeartbeats` increases as the first response to synthesis slowdowns.

## Keep `maxHeartbeats` Budgets Stable

Heartbeat limits should leave small headroom so unrelated elaboration drift does not cause repeated churn.

**Do:** Pick a stable `maxHeartbeats` budget with headroom and record why that bound was chosen.
**Don't:** Tune `maxHeartbeats` to the absolute minimum value that passes one local build.

## Remove Temporary `maxHeartbeats` Overrides Before Merge

Heartbeat overrides are temporary scaffolding and should not remain once the proof compiles without them.

**Do:** Re-test after proof cleanup and delete local `maxHeartbeats` overrides that are no longer required.
**Don't:** Keep stale `maxHeartbeats` bumps in merged code after the underlying bottleneck is resolved.

## Match Unused-Variable Suppression to the Correct Linter

Lean core and mathlib lint passes use different suppression mechanisms.

**Do:** Use `set_option linter.unusedVariables false in` for core immediate warnings and `@[nolint unusedVariables]` for mathlib lint checks.
**Don't:** Use one suppression mechanism and expect it to silence both unused-variable linters.

## `etaExperiment` Notes Must Name the Upstream Blocker

Eta-experiment workarounds should stay searchable and removable.

**Do:** Include the upstream issue id in the nearby `Porting note:` for each `set_option synthInstance.etaExperiment true in` workaround.
**Don't:** Leave eta-experiment notes without a concrete blocker id and cleanup target.

## Heartbeat Guards Must Handle Unlimited Mode

Heartbeat-based throttling helpers must support the unlimited-heartbeat setting.

**Do:** Treat `maxHeartbeats = 0` as unlimited and skip percent-based early-stop logic in that case.
**Don't:** Assume heartbeat budgets are always positive in throttling code.

## Stabilize Golden Message Tests with Explicit Unicode Settings

**Do:** Use `set_option pp.unicode.fun true in` in `#guard_msgs` tests that assert lambda pretty-printing.
**Don't:** Rely on environment defaults for pretty-printer unicode rendering in golden-message tests.

## `pp.unicode` Settings Affect CI Test Behavior

When submitting meta-level PRs (especially those changing printer behavior), be aware that CI may run with non-default `pp.unicode` settings. This can cause test failures that are not reproducible locally with default settings.

**Do:** Check CI settings when a test passes locally but fails in CI; verify whether `pp.unicode` or similar settings are the cause
**Don't:** Assume local test results are definitive when the PR touches printer/unicode behavior

**Reference (PR 7211, kmill):**
> "CI runs lean with `--pp.unicode false`, so this test is failing only on CI."

## `set_option maxHeartbeats 250000 in` — Local Performance Safety Net

When a complex noncomputable proof (especially in tensor products, algebra categories, or complex `haveI` chains) risks heartbeat timeouts, add `set_option maxHeartbeats 250000 in` locally rather than raising limits globally. This is a targeted safety net for specific declarations, not a general default.

**Pattern:**
```lean
set_option maxHeartbeats 250000 in
theorem forget₂_map_associator_inv (X Y Z : AlgebraCat.{u} R) :
    (forget₂ (AlgebraCat R) (ModuleCat R)).map (α_ X Y Z).inv = ...
```

**Rule:** Use the standard `250000` bucket (or derived from `count_heartbeats` measurement), scope it locally with `in`, and ensure it covers only the declarations that need it. If the same file needs this repeatedly, apply once at file scope.

**Sources:** PR 8519 (AlgebraCat/Monoidal.lean), PR 8536 (IsTensorProduct.lean)

## `set_option quotPrecheck false in` — Local Notation Parser Workaround

When Lean's notation parser (`quotPrecheck`) rejects valid notation due to parser limitations, use `set_option quotPrecheck false in` as a local workaround scoped to the notation declaration.

**Pattern:**
```lean
set_option quotPrecheck false in
/-- Notation for the filter of punctured neighborhoods of a point. -/
scoped[Topology] notation "𝓝[≠] " x:100 => letI z := x; nhdsWithin z ({z}ᶜ)
```

**Rule:** Only use as a local (scoped) option, not globally. Document why it was needed. The issue is typically that the parser can't see through the notation structure to validate it correctly — the notation itself is still type-correct.

**Reference (PR 8056, kmill):** Workaround for `𝓝[≠]` notation in topology.
