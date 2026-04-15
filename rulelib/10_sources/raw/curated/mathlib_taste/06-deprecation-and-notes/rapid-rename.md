# Deprecation Strategy

## Use `scripts/add_deprecations.sh` — Not Hand-Written Aliases

Always use the automated script. Do not write deprecation aliases by hand.

## Rapid Rename Windows — Only Alias Original to Final

When renames happen in quick succession, only create a deprecation alias from the **original name** to the **final name**. Do not create aliases between every intermediate name.

## Namespace Moves — Only First Alias Needed

During namespace moves, use the script output to determine which aliases are actually needed. A full mesh alias between overlapping renames is unnecessary.

## Deprecated Token Families Must Migrate to Canonical Replacements

When a token family is deprecated, move new declarations to the canonical replacement family and keep compatibility via deprecations.

**Do:** Rename theorem surfaces to replacement tokens such as `get` and keep deprecation aliases for old names when compatibility is needed.
**Don't:** Keep introducing new declarations under deprecated token families such as `nthLe`.

## `@[deprecated]` Must Point to a Replacement

Deprecation metadata should provide migration direction immediately.

**Do:** Include a concrete replacement declaration in each deprecation annotation.
**Don't:** Add deprecation annotations that omit what users should migrate to.

## Keep Port-Compatibility Lemmas as Deprecated Bridges

Ports should preserve compatibility surfaces while downstream rewrites migrate.

**Do:** Keep compatibility lemmas and mark them `@[deprecated]` with a replacement when downstream rewrite tools still depend on them.
**Don't:** Delete legacy bridge lemmas during a port only to silence deprecation warnings.

## Keep Transitional Aliases for User-Facing Command Renames

Command renames should preserve user workflows for one migration window.

**Do:** Keep deprecated compatibility aliases with clear migration warnings when renaming interactive commands.
**Don't:** Remove old command spellings in the same PR that introduces the new command names.

## Direct Rename Over Deprecation for Pre-Merge Naming Corrections

Pre-merge naming nits caught in review should be corrected directly, without creating deprecation aliases.

**Do:** Apply direct renames when review catches naming before the declaration has stable downstream usage.
**Don't:** Introduce deprecation churn for ephemeral pre-merge naming adjustments.

## Confirm with Prior Authors Before Deprecating Their User-Facing Lemmas

Deprecation of recently introduced lemmas should include explicit coordination with the original contributor when feasible.

**Do:** Ask prior authors/maintainers if they are OK with deprecating or removing their added lemmas.
**Don't:** Deprecate user-facing lemmas unilaterally when ownership context is clear from git/PR history.

**Reference (PR 10554, urkud):**
> "@RemyDegenne you added these lemmas. Are you OK with me deprecating them?"

### Prefer Deprecate-or-Generalize Transitions Over Silent Deletion

When old lemmas are still user-facing and replacements are not one-line obvious, reviewers prefer migration-friendly transitions.

**Do:** keep temporary deprecated aliases or generalized replacements with explicit migration direction.
**Don't:** hard-delete user-facing lemmas without deprecation/generalization rationale.

**Reference (PR 10566, YaelDillies):**
> "I think our current policy would lean towards deprecating them"

## Prime Notation (`'`) for Variants vs Explicit Names for Different Functions

Adding `'` to a name indicates a variant of the same function, not a completely different function.

**Do:** `negAddY` for the negation variant of `addY`
**Don't:** `addY'` for a fundamentally different function — this confuses readers

**Rationale:** Prime notation signals "same operation, slightly different parameters" not "completely different function."

**Reference (PR 9433, kbuzzard):**
> "usually adding a ' indicates a variant, not a completely different function."

## Bad Variable Names for Specific Structures

Some variable names are poor conventions for specific mathematical structures.

**Do:** Use `W'` for Weierstrass curve over a ring, `W` for field
**Don't:** Use `V` for Weierstrass curve (over a ring) — `V` is a poor choice

**Reference (PR 9436, alreadydone):**
> "`V` is a horrible variable for a Weierstrass curve (over a ring)."

## Instance Naming: Anonymous Instances Need Explicit Names

Anonymous instances should be given explicit names like `Type.instThing` or `Namespace.instThingStructure`.

**Do:** `instance EuclideanSpace.instChartedSpaceSphere`
**Don't:** Anonymous instance without explicit name

**Reference (PR 9429, eric-wieser):**

## `to_additive` Description Multiline Formatting

`to_additive` doc comments handle unindented newlines correctly.

**Reference (PR 9490, Vierkantor):**

## `alias` Declarations for Dot Notation Forward Direction

Use `alias` to enable forward direction dot notation on theorems.

**Reference (PR 9499):**
