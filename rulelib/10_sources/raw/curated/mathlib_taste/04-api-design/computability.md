# Computability Hygiene

## Add `noncomputable` to Computationally Complex Definitions

Definitions that are mathematically important but computationally complex (e.g., involving complex algorithmic constructions) should be marked `noncomputable` to prevent code generation failures.

**Do:** `noncomputable def complexConstruction ...` — explicit noncomputability marker
**Don't:** Omit `noncomputable` on a definition that requires complex computation

**Reference (PR 7955, eric-wieser):**
> "Add `noncomputable` to definitions that are complex to compute."

## Mark Noncomputable Definitions with `noncomputable`

All definitions that are intentionally noncomputable must be marked `noncomputable`.

**Do:** `noncomputable def SVD.finRankEquivEigsConjTransposeMulSelf ...`
**Don't:** Leave a noncomputable definition unmarked, relying on Lean to infer it

**Reason:** Explicit `noncomputable` prevents accidental code generation failures and signals intent clearly. PR 6042.

## Don't Propagate `noncomputable` Unnecessarily

When a structure instance becomes `noncomputable` due to a transitive dependency, restructure to keep it computable.

**Do:** Investigate and restructure instance dependencies to maintain computability
**Don't:** Accept `noncomputable` propagation without investigating the cause

Keep instance dependencies direct — `Finset.monoid` should not transitively depend on `Set.semigroup`.

## Prefer Structured Computable Recursion Over Unsafe Fallbacks

If recursion can be expressed with supported well-founded tools, keep the definition computable.

**Do:** Use `termination_by` or `WellFounded.fix`-style recursion and remove temporary `implemented_by` bridges.
**Don't:** Keep `unsafe` recursion shims or inherited `noncomputable` markers once a computable definition is available.

## Upstream Shared Recursion Support

When many downstream declarations need the same recursion support, move the solution upward.

**Do:** Land shared recursion support in `Std` or core, then delete mathlib-local compatibility duplicates.
**Don't:** Maintain long-lived duplicate recursion workarounds across multiple mathlib modules.

## Benchmark Before Changing Instance Reducibility

Before changing an instance to `reducible` or modifying instance structure, benchmark first. Anecdotal frustration is not sufficient justification.

## Remove APIs with Misleading Performance Characteristics

If an API shape suggests memoization or efficiency the implementation does not provide, remove or redesign it before merge.

**Do:** Remove misleading `replaceRecM` if it doesn't actually memoize
**Don't:** Keep APIs whose names imply performance properties the implementation does not provide

## Avoid Unnecessary `@[inline]` Attributes

Most `@[inline]` annotations are unnecessary. Use `@[specialize]` on key entry points instead.

**Do:** `@[specialize]` on `heapSort`
**Don't:** Blanket `@[inline]` across a file

## Scope Required `noncomputable` Locally and Document Why

When current Lean limitations force noncomputable definitions, keep the blast radius small and leave explicit context.

**Do:** Mark only affected declarations or instances as `noncomputable` and add a nearby `Porting note:` with the blocker cause.
**Don't:** Mark whole files as `noncomputable` by default or leave required noncomputable changes undocumented.

## Restrict Codegen-Driven `noncomputable` to the Smallest Region

Equation compiler and recursor codegen limits should not broaden noncomputable scope.

**Do:** Isolate affected declarations in local `noncomputable section` blocks and record the blocker briefly.
**Don't:** Propagate `noncomputable` to unrelated declarations because one recursor path fails code generation.

## Add Computable Shortcut Instances When Search Picks Noncomputable Paths

If typeclass search prefers a stronger but noncomputable route, add a canonical computable shortcut instance near the owning type.

**Do:** Provide computable base instances such as `CommMonoid` from an existing computable `CommSemiring` when that prevents noncomputable fallback.
**Don't:** Accept noncomputable downstream declarations when a local computable instance can steer search to the intended path.

## Prefer Computable Enumeration over Noncomputable Injective Encodings

Finiteness instances should stay computable when explicit enumeration is available.

**Do:** Build `Fintype` instances via finite enumeration and validity filters when practical.
**Don't:** Default to noncomputable injective encodings when a computable enumeration path exists.

## Initialize Repository-Dependent State at Runtime

**Do:** Load repository-dependent values such as root hashes inside explicit IO entry points and store them in runtime state records.
**Don't:** Use top-level `initialize` for filesystem-dependent IO values that can become stale across work-tree changes.

## Mark Entire Files `noncomputable` Over Individual Definitions When Possible

When a file contains many noncomputable definitions (especially due to a transitive dependency), prefer marking the entire file `noncomputable` rather than marking individual definitions.

**Do:** Place `noncomputable` at file scope (or in a single `section`) covering all affected definitions
**Don't:** Scatter `noncomputable` across many individual definitions in the same file

**Why:** A single file-level `noncomputable` is easier to remove later when upstream is fixed, and avoids repeated `noncomputable` markers cluttering the codebase.

**Reference (PR 7281, sgouezel):**
> "I would make the whole file `noncomputable` rather than the individual definitions... It's a bit ugly to have `noncomputable` everywhere, and making the whole file `noncomputable` would make it easier to remove in the future."

## Avoid Piecemeal Computability Flips in Shared API Families

When changing computability status in a shared family (`Finsupp`, `DFinsupp`, etc.), keep the design coherent across sibling operations.

**Do:** Decide whether the family should become broadly computable (or stay noncomputable) and document the migration plan.
**Do:** If a one-off change is unavoidable, explain why that member is exceptional and what follow-up is planned.
**Don't:** Make a random subset computable without considering consistency across related operations and wrappers.

**Rationale:** Inconsistent computability surfaces create API confusion and make downstream automation harder.

**Reference (PR 8979, urkud):**
> "Making random subset of them computable again is a bad design choice: we should either decide that we make as many as possible computable, or leave all of them noncomputable..."
