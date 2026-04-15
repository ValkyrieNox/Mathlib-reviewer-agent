# Namespace Organization

## Name Lemmas to Enable Dot Notation

When adding lemmas about a structure, name them so that dot notation works naturally. This means the lemma name should follow the pattern `Structure.method_lemma`.

**Do:** `IsLocalDiffeomorphAt.contMDiffAt`, `IsLocalDiffeomorphOn.isLocalHomeomorphOn` — enables dot notation via the method/structure name
**Don't:** Names that don't follow the dot-notation pattern, forcing callers to use the full lemma name

**Why:** Dot notation is the primary way mathematicians interact with structure APIs. Lemma names should be chosen to enable it.

**Reference (PR 8736, sgouezel):**
> "This lemma should be named `IsLocalDiffeomorphAt.contMDiffAt`, to enable dot notation."

## Structured Objects Get Their Own Namespace

Mathematical structures (e.g., `CNF`, `Polynomial`) get a namespace. Accessors become dot-notation methods. This modularizes the library.

**Do:** `CNF.coeff`, `Polynomial.eval`
**Don't:** `cnfCoeff`, `polynomialEval`

## Avoid Same-Name Top-Level Utilities with Different Types

Helpers with the same name but different types must be disambiguated with a suffix.

**Do:** `f'`, `f₁`, `f₂`
**Don't:** Two functions named `f` with different types

## Hide Representation Details Across Namespace Boundaries

If users work with abstract objects, the API surface must not expose indexing or storage internals.

**Do:** Expose abstract interface
**Don't:** Leak `self.size` or internal array indices into the API

## Coordinate Placement for Related APIs

When multiple PRs add related functions, coordinate to place them in the same file or adjacent files.

## `Mathlib.Lean` vs `Mathlib.Util` vs `Mathlib.Tactic.Core`

Place declarations by intended audience:
- `Mathlib.Lean` — core-like internals
- `Mathlib.Util` — general metaprogramming helpers
- `Mathlib.Tactic.Core` — shared tactic infrastructure

## Isolate Niche Extensions from Core Definition Modules

**Do:** Put optional or rarely used extension instances in dedicated adjacent modules and import them through aggregators.
**Don't:** Load niche extension APIs into the base definition module when most users do not need them.

## Non-Tactic Helpers Belong Outside `Tactic/`

Implementation details that are not tactic-specific must not live in `Tactic/` namespaces.

**Exception:** Add a justifying comment if a non-tactic helper must stay in a `Tactic/` file.

## `Basic.lean` Not `Main.lean`

Main module files are named `Basic.lean`, not `Main.lean`.

## Modules Must Have Capitalized Names

Module names use capitalized identifiers (e.g., `Mathlib.Lean.CoreM`).

## Namespace Must Match the Canonical Owner

When APIs are about an existing canonical type, keep declarations in that type's namespace.

**Do:** Put `DList` APIs for `Std.DList` under `namespace Std` as `Std.DList.*`.
**Don't:** Introduce parallel top-level namespaces that shadow or fragment an existing canonical API.

## Keep `open` and Local Notation Scoped and After Module Docs

Short-lived syntax context should not leak globally or precede file documentation.

**Do:** Put module docstrings first, then use `open ... in` or a local `section` for openings needed by only a few declarations.
**Don't:** Place broad file-scope openings or local-notation setup before module docs when a narrow scope is sufficient.

## Avoid Redundant Locale Openings in Lean 4

Namespace openings should not duplicate locale state that Lean 4 already provides.

**Do:** Use namespace openings that already expose the needed locale notation.
**Don't:** Keep legacy `open_locale` lines when the corresponding namespace opening already enables that locale behavior.

## Use Scoped Namespace Openings to Remove Repeated Prefixes

When many declarations repeatedly use the same namespace prefix, open that namespace in a local scope.

**Do:** Use section-scoped `open` for heavily repeated prefixes.
**Don't:** Repeat the same long namespace prefix across many adjacent lines when scoped opening is sufficient.

## Bundled Category Modules Follow `Cat` Family Names

When adding bundled category modules in `CategoryTheory/Category`, follow the local naming family.

**Do:** Use names such as `RelCat`, `KleisliCat`, and `QuivCat` when the surrounding modules use the same suffix pattern.
**Don't:** Introduce one-off bundled category module names that break the local family naming convention.

## Use `protected` for Namespace Method Theorems

**Do:** Declare method-style theorems as `protected` when they are part of a namespace method surface.
**Don't:** Leave method-style theorems unprotected and then patch accessibility with ad hoc renames.

## Preserve Symmetry Across Parallel API Families

When one side of a paired API family is refactored, keep the sibling family aligned.

**Do:** Refactor both parallel families in the same PR, or document a concrete follow-up plan when only one side can change immediately.
**Don't:** Merge one-sided structural refactors that leave parallel families with diverging interfaces.

## Prefer Set-Structured Domain Parameters

When a theorem domain is naturally a subset with closure properties, represent it as a `Set` plus membership hypotheses.

**Do:** Use a parameter like `s : Set α` with assumptions such as closure under divisibility when statements quantify over membership.
**Don't:** Encode the same domain only as a bare predicate argument when this hides set operations and reuse patterns.

## Avoid Variant Proliferation Without Proven Need

Small theorem variants multiply API cost quickly.

**Do:** Add a new variant only when it removes recurring boilerplate in real downstream uses.
**Don't:** Keep adding near-duplicate theorem variants when existing general forms already cover the use case.

## Give `ENat` Quantities Named Finite/Infinite Predicates

For `ENat`-valued invariants, raw checks like `x ≠ ⊤` and `x < ⊤` are easy to mix up and reduce readability.

**Do:** Introduce named predicates (for example `FinitelyColorable`-style APIs) and route core lemmas through them.
**Do:** Keep dot-notation-friendly theorem names on the canonical predicate (`Colorable.chromaticNumber_le`-style).
**Don't:** Expose most of the public API as ad hoc `ENat` top-comparison lemmas without a named semantic layer.

**Reference (PR 8883, YaelDillies):**
> "I don't like the ambiguity of whether you're supposed to use != top or < top ... API would be nicer if we had a `FinitelyColorable` predicate."

## Do Not Make Structure Projections into `CoeSort`

Structure projections are not automatically `CoeSort` instances. Do not add `CoeSort` instances for structure field projections without explicit design review.

**Do:** Leave structure projections as-is; use explicit coercion theorems if a coercion is needed
**Don't:** Add `CoeSort` instances for structure fields by default

**Reason:** Structure projections have different elaboration semantics than `CoeSort`. jcommelin on PR 2718: "Note that structure projections are not made into `CoeSort`s."

## `norm_cast` Lemmas Require Explicit Coercion on RHS

`norm_cast` lemma statements must have the explicit coercion appear on the right-hand side. The lemma moves the explicit coercion form to the canonical form.

**Do:** State `norm_cast` lemmas with the explicit coercion on the RHS, e.g., `(↑x : α) = x` style
**Don't:** Put the explicit coercion on the LHS in a way that does not guide `norm_cast` direction

**Reason:** `norm_cast` drives toward the canonical (non-coercion) form. jcommelin on PR 2718: "For `norm_cast` lemmas, the explicit coercion must appear on the RHS."

## `canLift` Takes a `Prop` as Third Argument

The `canLift` typeclass takes a `Prop` as its third argument (the `pred`), not a `Sort`.

**Do:** Use `canLift α γ p : Sort _` where `p : γ → Prop`
**Don't:** Use `canLift α γ p : Prop` where `p : γ → Sort _`

**Reason:** The predicate argument to `canLift` is `Prop`-valued, not `Sort`-valued. jcommelin on PR 2718.

## Prefer `where` Syntax Over `local attribute [reducible]`

For local notation or abbreviation declarations, prefer `where` syntax over `local attribute [reducible]`.

**Do:** Use `where` syntax for local notation definitions
**Don't:** Use `local attribute [reducible]` for local notation declarations

**Reason:** `where` is cleaner and more idiomatic in Lean 4. eric-wieser on PR 2718: "`where` syntax is preferred over `local attribute [reducible]`."

## Use `#find_home` for Utility Placement

**Do:** Run `#find_home` or equivalent import-graph checks before adding reusable declarations and place them in the highest canonical owning module.
**Don't:** Keep reusable utility declarations in whichever feature file you are currently editing when an earlier owner module exists.

## Prefer Canonical Module Family Names

**Do:** Use established module family names such as `Basic` and `Limits` for new infrastructure files in an existing hierarchy.
**Don't:** Introduce one-off file names when declarations belong in a canonical family module.

## Keep Computational `Defs` and Proof `Lemmas` Split

**Do:** Keep computational definitions in `Defs` modules and move theorem-heavy API to adjacent `Lemmas` modules.
**Don't:** Grow `Defs` files with non-definitional theorem layers that belong in `Lemmas`.

## Export Main Results Outside Implementation Namespaces

**Do:** Keep proof-engineering helpers inside local implementation namespaces and place externally reused theorems and instances in the canonical public namespace.
**Don't:** Leave main reusable results trapped inside temporary proof namespaces that require `_root_` escape naming.

## Avoid Over-Engineering in Refactors

When refactoring, don't add complexity that wasn't there. Delete unused code rather than moving it.

## Avoid Heavy Imports in Thin API Files

When a file is a thin wrapper or API surface, avoid adding imports that pull in large subtrees (like `SetTheory` or large algebra hierarchies). If a result needs a heavy import, the result may belong elsewhere.

**Do:** `import Mathlib.Data.Matrix.Rank` — but if the result needs `IsROrC`, consider whether the result belongs in the `IsROrC` hierarchy instead
**Don't:** Add `import Mathlib.SetTheory.*` to files that don't need the full set theory hierarchy

**Reference (PR 6239, j-loreaux):**
> "This is too heavy an import for this file. If you need it, it means the results don't belong here."

## When Import Weight Spikes, Split New Results into a `Lemmas` File

If adding theorems to a foundational `Basic` file triggers major import fan-out, move the new results into an adjacent `Lemmas` module and keep a migration TODO explicit.

**Do:** create a dedicated `.../Lemmas` file for dependency-heavy additions and leave a TODO about future `Basic`-file splitting.
**Don't:** keep growing an already-heavy `Basic` module with lemmas that drag in large new imports.

**Reference (PR 10487, j-loreaux):**
> "This pulls in a *lot* of new dependencies ... Please start a new file `Analysis.Normed.Group.Lemmas` ... and add a TODO ... to split part of `Analysis.Normed.Group.Basic` off into this file."

**Do:** "This seems reasonable to me" — accept minimal refactors
**Don't:** "This is probably over-engineered" — adding complexity for theoretical future use

**Reference (PR 4127):** "I think this approach is probably over-engineered. The `Symm` assumption is not really necessary." — suggested simplification.

## Don't Stack Porting PRs on Outdated Mathport

When porting files that depend on mathlib4 changes, rebase on the latest mathport output.

**Rationale:** Stacked PRs on old mathport miss name fixes and `open`/`open scoped` corrections from newer mathport versions.

**Reference (PR 4341):** Multiple stacked port PRs reviewed on outdated mathport output; explicit guidance to rebase.

## When Bundling/Unbundling, Explain Data Independence

When choosing between bundled and unbundled structures, explain why the bundled version was chosen.

**Do:** "this way it's clear that data does not depend on C" — data independence argument
**Don't:** Just present the bundled form without explaining the design choice

**Reference (PR 4239):** "Yes, this way it's clear that data does not depend on C" — bundling rationale.

## Explicit Universes for Structures to Avoid Bad Universe Levels

When structures involve quotients or nested types, explicit universe annotations may be needed.

**Do:** Make universe variables explicit when needed to avoid bad universe levels in derived definitions
**Don't:** Let `quotCotangent` get bad universe levels from implicit universe parameters

**Reference (PR 4451):** "universe need to be explicit to avoid bad universe levels in `quotCotangent`"

## Match Lemma Wording Between Mathlib3 and Mathlib4

When the same lemma is ported, keep the wording consistent.

**Do:** "A continuous injective map" vs "An injective continuous map" — match between versions
**Don't:** Change lemma wording during port if it doesn't need changing

**Reference (PR 4455):** "Can you make the two lemmas match"

## `Classical!` Over `Classical` to Avoid Unwanted `DecidableEq`

Use `classical!` instead of `classical` when the goal doesn't need `DecidableEq` instances.

**Rationale:** `classical` pulls in all `DecidableEq` instances eagerly; `classical!` avoids this.

**Reference (PR 4420):** "The solution is to replace `classical` in these lemmas with `classical!`"

## Use `FunLike.coe` as Simp Normal Form

When porting from `CoeFun` to `FunLike`, the simp normal form is `FunLike.coe`.

**Do:** Use `FunLike.coe` in simp lemmas; don't keep `toFun_eq` as normal form
**Don't:** Add `toFun_eq` as simp lemmas when `FunLike.coe` is the canonical form

**Reference (PR 4432):** "The `simp` normal form for a quadratic form is `FunLike.coe`, not `toFun`."


## `pp_with_univ` for Universe Lift Operations

When defining a universe lift operation (like `Cardinal.lift`, `Ordinal.lift`), add the `pp_with_univ` attribute so that universe parameters are displayed explicitly in error messages and docs.

**Do:** `@[pp_with_univ] def lift (c : Cardinal.{v}) : Cardinal.{max v u} := ...`
**Don't:** Omit `pp_with_univ` on universe lift definitions — users need to see universe levels in error messages

**Reference (PR 6683, kmill):**
> "`pp_with_univ` makes it much easier to understand what's happening when using this lemma."

## Group Related Instance Declarations in `namespace Hom`

When adding multiple related instances (e.g., `Add`, `Sub`, `Neg`, `Zero`, `AddCommGroup`) for a morphism type in category theory, group them in a `namespace Hom` block.

**Do:**
```lean
namespace Hom
instance : Zero (P ⟶ Q) := ⟨mk 0 (by intros; simp only [...])⟩
instance : Add (P ⟶ Q) := ⟨fun f g => mk (f.hom + g.hom) (by intros; simp only [...])⟩
-- ... more related instances
end Hom
```
**Don't:** Scatter related instances at the top level without a containing namespace

**Reference (PR 6837, TwoFX):**
> Multiple review suggestions shaped the instance structure, ultimately organized as a `namespace Hom` block.

## Explicit Named Universe Parameters Over `Type*`

When a declaration involves multiple universes, name them explicitly rather than using `Type*`.

**Do:** `{u v : Level}` or `variable {α : Type u} {β : Type v}` with named universes
**Don't:** `Type*` when multiple universes are involved and their relationships matter

**Reference (PR 6896, eric-wieser):**
> "What universe is this in? Is this the same universe as `C`, or a different universe? I think it would be best to name the universes in this file rather than using `Type*`."

## Use `\sup` Notation for Semilattice Union; Protect Named Aliases

When a type has a natural semilattice structure, consider making it a `Sup` (or `Inf`) instance with `\sup` notation. If keeping a named alias like `union`, mark it `protected`.

**Do:** `instance : Sup (Coverage C) where sup x y := { covering := ... }` with `\sup` notation
**Don't:** A bare `union` function without `protected` when `\sup` is the primary notation

**Reference (PR 6878, jcommelin):**
> "If you choose to keep `union`, please make it a `protected def`."

## `SpecificGroups` Is for Concrete Constructions, Not General Theory

`SpecificGroups` and similar "specific" directories are for concrete named group constructions (e.g., `DihedralGroup`, `QuaternionGroup`), not for general algebraic constructions.

**Do:** Put quotient groups, products, coproducts, and semidirect products in `GroupTheory` proper
**Don't:** Add general constructions like `Monoid.CoprodI` to `SpecificGroups`

**Reference (PR 6828, jcommelin):**
> "I think `SpecificGroups` is meant for constructions/definitions of well-known 'specific' (typically finite) groups. Constructions like quotient groups, products, coproducts... belong in the `GroupTheory` directory, not `SpecificGroups`."

## Split Large `Basic.lean` Files When They Become Unwieldy

When a `Basic.lean` file grows too large (especially in topics with many independent results), split it into 3-4 topic-specific files.

**Do:** Break a large `Basic.lean` into `Radon.lean`, `Helly.lean`, `Carathéodory.lean` when these are independent topics in convex geometry
**Don't:** Keep adding to a `Basic.lean` file when it has grown beyond a reasonable size (50+ lemmas)

**Why:** Large `Basic.lean` files become unmaintainable and make it hard to find specific lemmas. Topic-specific files improve discoverability and reduce the blast radius of changes.

**Reference (PR 7294, jcommelin):**
> "I would suggest splitting `Basic.lean` into 3 or 4 files... a large `Basic.lean` is not great."

## Use `namespace` Blocks for Derived Definitions, Not Just `where`

When a structure or typeclass has axioms and also derived definitions built on those axioms, use `namespace` blocks to group the derived definitions together, keeping axioms accessible in the root namespace.

**Do:** Put derived definitions in a `namespace IncidenceGeometry` block so they use dot notation `IncidenceGeometry.point_of_linesInter`
**Don't:** Mix all definitions (axioms and derived) in a bare `where` block without a namespace

**Rationale:** A `namespace` block organizes definitions by concept and enables dot-notation access, which is more idiomatic in mathlib than a monolithic `where` block.

**Reference (PR 7300, eric-wieser):**
> "I think you probably want `namespace IncidenceGeometry` ... it means that the axioms end up in the same namespace as the derived definitions."

## Use `:=` Not `where` for Structure Fields in Lean 4

Lean 4 structure definitions prefer `:=` syntax with explicit field declarations over `where` syntax. Parentheses around fields are required.

**Do:** `def MyStruct (α : Type*) where field1 : α := ...`
**Don't:** `def MyStruct (α : Type*) field1 : α := ...` (missing parentheses around the field)

**Reference (PR 7300, alreadydone):**
> "Another lean4ism is using `where` instead of `:=` and not using parentheses around the fields. Not sure if it's enforced style."

## `namespace` Over `open` for Defining Local Notation

When defining local notation within a module, prefer `namespace ... end` blocks over `open` statements for scoping. `namespace` provides better containment with explicit boundaries.

**Do:** `namespace CFG` with `def transforms ...` then `end CFG`
**Don't:** `open CFG` for defining notation — `namespace` + explicit `end` is more contained

**Reference (PR 7926, alexjbest):**
> "Using `namespace CFG` rather than `open CFG` for defining local notation."

## Notation Syntax Declarations Need Docstrings on the `syntax`

When declaring notation syntax, the docstring should be on the `syntax` declaration itself since that's what users see on hover.

**Do:** Put docstring on `syntax foo ... : term` so it appears in tooltip
**Don't:** Put docstring on the `def` that processes the syntax — users see the `syntax`, not the `def`

**Reference (PR 7957, eric-wieser):**
> "The docstring should be on the `syntax` declaration itself since that's what users see on hover."

## Rename Commands to Match Their Behavior

When a command's behavior changes (e.g., a notation declaration becomes more expressive), rename the command to match the new behavior rather than keeping the old name.

**Do:** Rename `my_command` to `my_command_expanded` when its behavior expands
**Don't:** Keep old command name that misleads users about what the command does

**Reference (PR 7957, eric-wieser):**
> "Rename the command to match its behavior rather than keeping the old name."

## Use `protected` on Namespace Method Theorems

When a theorem inside a namespace is primarily accessed via dot notation and shares its name with a potential projection, mark it `protected` so it doesn't appear as a bare projection in `#print`.

**Do:** `protected theorem SomeClass.myTheorem := ...`
**Don't:** Plain `theorem SomeClass.myTheorem := ...` when it's a namespace method

**Reference (PR 7314, eric-wieser):**
> "perhaps `protected lemma _root_.LipschitzWith.locally` to enable dot notation as `LipschitzWith.id.locally` below."

## Require a Concrete Use Case Before Copying Defeq-Adjacent Convenience Lemmas

When a new lemma is only a short rewrite chain away from existing API through defeq-adjacent constructs, add it only if it removes real downstream friction.

**Do:** Add convenience lemmas when you can show repeated proof friction that `simp` and short `rw` chains do not address robustly.
**Don't:** Copy broad families of lemmas across equivalent `Set`/`Finset` or `iSup`/`sup` spellings by default just because they can be stated.

**Rationale:** Uncontrolled copy-over grows API surface quickly and makes discoverability/noise worse.

**Reference (PR 8995, j-loreaux):**
> "`simp` proves all of these ... can you describe the use case?"

## Avoid One-Off Pseudo-Namespaces

Do not create namespace-like name prefixes for a single declaration when there is no stable corresponding API namespace.

**Do:** Use canonical owner namespaces or descriptive `_of_...` names (for example, `span_eq_top_of_isLocalizedModule`).
**Don't:** Keep one-off names such as `SpanEqTop.someLemma` when `SpanEqTop` is not an actual maintained namespace surface.

**Rationale:** One-off pseudo-namespaces reduce discoverability and mislead users about available dot-notation APIs.

**Reference (PR 9210, alreadydone + xroblot + Vierkantor):** naming discussion around `SpanEqTop.localization_localization` vs `_of_span_eq_top` style.

## Place Lemmas by Mathematical Ingredients, Not Name Similarity Alone

Lemma placement should follow proof ingredients (e.g., gcd/number-theory dependencies), not only surface similarity to nearby algebraic APIs.

**Do:** place lemmas in the module whose imports and prerequisites match the proof content.
**Don't:** move lemmas into a syntactically similar file when their real dependencies make them conceptually belong elsewhere.

**Reference (PR 9505, erdOne/YaelDillies):** discussion centered on whether gcd-heavy power lemmas belong in `Data/Int/GCD` vs `Algebra/GroupWithZero/Power`.

## If `#find_home` Is Inconclusive, Defer Specialized New Modules

Sometimes placement exploration does not identify a clear canonical owner for a highly specialized helper family.

**Do:** keep only immediately needed lemmas in the current PR and defer speculative specialized module creation to a focused follow-up PR.
**Don't:** create niche side modules in a broad feature PR just because they may be useful later.

**Reference (PR 10728, MichaelStollBayreuth + riccardobrasca):**
> "`#find_home(!)` does not produce anything useful ..."
> "Yes, let's defer those, you can even open a separate PR with only those results."

## Use `to_additive existing` for Pre-Existing Additive Declarations in Ports

When an additive counterpart already exists in the codebase, ports should link to it explicitly.

**Do:** `to_additive existing existingName` rather than plain `to_additive`
**Don't:** Rely on plain `to_additive` when the target already exists

**Reference (PR 9400, eric-wieser):**

## `@[pp_dot]` Can Create Pretty-Printing Ambiguities

The `@[pp_dot]` attribute can cause pretty-printing ambiguities, especially with `Homeomorph.toEquiv.symm`.

**Do:** Test `@[pp_dot]` for ambiguity with `.symm` projections before keeping
**Don't:** Add `@[pp_dot]` globally without checking for `Homeomorph.toEquiv.symm` ambiguity

**Reference (PR 9430, winstonyin):**
> "I undid the addition of `@[pp_dot]` since it creates ambiguities in pretty printing in cases like `e.toEquiv.symm`."

## Namespace Scoping Controls Instance Firing

Scoped instances fire only when their namespace is open.

**Do:** Move instance into scoped namespace to control firing
**Don't:** Leave global instances that may fire unexpectedly

**Reference (PR 9432, Multramate):**
> "I moved it into a `WeierstrassCurve.Jacobian` namespace and made it scoped. Now it seems to fire only when `WeierstrassCurve.Jacobian` is opened."

## `abbrev` over `notation` for RW-Compatible Aliases

When creating aliases for rw compatibility, prefer `abbrev` over `notation`.

**Do:** `abbrev foo := bar` — works with `rw`
**Don't:** `notation ... := ...` — does not work with `rw`

**Reference (PR 9477, jcommelin):**
> "`abbrev` is strictly more powerful than `notation` ... the notation one won't work with `rw`."

## Universe Variable Hoisting for Adjacent Args

When multiple universe variables appear in adjacent arguments, hoisting them to a single `[u]` can simplify signatures.

**Reference (PR 9474, eric-wieser):**

## `∀` Reserved for Propositions; `Π` for Dependent Types

In type signatures, `∀` should be reserved for propositions, `Π` (or explicit function type `(i : ι) → s i`) for dependent types.

**Do:** `Π i, s i` for dependent function types
**Don't:** `∀ i, s i` when the result is a Type (not a Prop)

**Reference (PR 9445, riccardobrasca):**
> "I really think `∀` should be reserved for propositions."

## ENNReal `⊤` → `∞` Unicode Normalization

Mathlib4 systematically uses `∞` (U+221E) instead of `⊤` (U+22A5) for the ENNReal top element.

**Reference (PRs 9511, 9541):**

## `@[deprecated] alias` for API Compatibility During Renames

When renaming lemmas, add `@[deprecated] alias oldName := newName` to maintain back-compatibility.

**Reference (PR 9551):**

## `_root_.abs` Namespace Disambiguation

Use `_root_.abs` when multiple abs-like notations are in scope.

**Reference (PR 9551):**
> `_root_.abs` for disambiguation when conflicting notations are imported

## Avoid Namespace-in-Section with Same Name

Wrapping a namespace inside a section with the same name is confusing — don't do it.

**Reference (PR 9633, j-loreaux):**
> "wrapping a namespace in a section with no extra bits in between, *especially* when they have the same name is just confusing"

## `variable` Block for Shared Theorem Arguments

When a group of theorems share the same arguments, use a `variable` block in the section to deduplicate.

**Reference (PRs 9635, 9628, ocfnash):**

## `abbrev` over `def` When No Theorems Attached

For transparent definitions with no separate theorems, prefer `abbrev` over `def` — it becomes definitionally equal and more transparent.

**Reference (PR 9718, eric-wieser):**
> "I'd be tempted to make this an `abbrev` rather than a `def`, especially since you include no theorems about it"

## `abbrev` = `@[reducible] def` + `@[inline]`; Cannot Be Recursive

Technical distinction: `abbrev` silently adds `@[inline]` and cannot be recursive; `@[reducible] def` has neither property.

**Reference (PR 9737, kim-em):**
> "`abbrev` adds `@[inline]`; you can't write `abbrev` on a recursive definition"

## Real-Valued Functions Belong in `Real` Namespace

Real-valued functions belong in `Real` namespace; NNReal-valued variants go in `NNReal` namespace.

**Reference (PR 9734, YaelDillies):**
> "we want `Real.qaryEntropy` and `Real.binEntropy` in the `Real` namespace" — future NNReal variants would be `NNReal.qaryEntropy`

## `section` Grouping for Related New API

Group related new API results in a named `section` block.

**Reference (PR 9718, eric-wieser):**
> "I think it would be reasonable to add `section map` around all of these new results"

## Move Related Results to Their Home Module

Related lemmas should live in their corresponding module file (e.g., TrivSqZeroExt results → TrivSqZeroExt.lean).

**Reference (PR 9718, eric-wieser):**
> "These two results should move to `TrivSqZeroExt.lean`"

## Protect Unbundled Instances

Unbundled instances should use `protected` visibility.

**Reference (PR 9747):**

## `def` not `abbrev` for Typeclass Aliases

When wrapping a typeclass instance (e.g., `Set.Countable`), prefer `def` over `abbrev` to prevent unexpected `[S.Countable]` appearing in binders. Consider `structure` with explicit field or `protected def`.

**Reference (PR 9826):**

## `↑` = Cast, Not `coe`

The up-arrow means `cast`, not `coe`. Removing a `@[coe]` attribute leaves orphaned `@[norm_cast]`.

**Reference (PR 9834):**

## `Iff.rfl` over Alpha-Rewriting

For membership lemmas in order structures, `x ∈ S.op ↔ x.unop ∈ S := Iff.rfl` is preferred over explicit rewrite.

**Reference (PR 9860, YaelDillies):**

## `map_rel_iff'` Inside `OrderIso` Definition

`OrderIso`-valued definitions should carry the `map_rel` lemma as a struct field rather than a separate theorem.

**Reference (PR 9860, YaelDillies):**
> Adding `map_rel_iff' := op_le_op_iff` inside the `OrderIso` definition struct

## Namespace-Accurate Placement

Definitions about a concept belong in its namespace, not in a related utility namespace.

**Reference (PR 9879, joelriou):**
> "`FintypeCat` namespace (not `PreGaloisCategory`)"

## Flat Over Nested Folder Structure

Prefer `Topology.MetricSpace.Thickening` over `Topology.MetricSpace.HausdorffDistance.Thickening`.

**Reference (PRs 9806, 9811, YaelDillies):**

## File-with-Single-Import = Wrong Module Boundary

A file with only one import signals wrong module boundaries — consider merging rather than further splitting.

**Reference (PR 9815, YaelDillies):**
> "single import screams to me that you should merge"

## File Path Must Reflect Mathematical Content

Module path should reflect mathematical content, not generic names like "Order/Lattice" — prefer `MeasureTheory/Group/Lattice` over `MeasureTheory/Order/Lattice`.

**Reference (PR 9902, RemyDegenne):**
> "The file path `MeasureTheory/Order/Lattice` doesn't sit right with me... I'd put this in `MeasureTheory/Group/Lattice`"

## Porting Notes Should Be Cleaned Up

Porting notes like `clear x y`, `have : Nonempty := ...` should be cleaned up after porting.

**Reference (PR 9908):**

## No `def`s Against Morphism-Class Elements

Structure fields should not reference elements of morphism classes directly.

**Reference (PR 10075, j-loreaux):**
> "Per discussions on the morphism hierarchy, we don't want to allow `def`s to take elements of a morphism class as an argument" (PR closed)

## `variable {x} in` Anonymous Implicit Block

Use `variable {x} in` anonymous implicit blocks rather than top-level `variable (x : M)`.

**Reference (PR 10080):**

## `_At` Suffix for Pointwise Versions

Use `_At` suffix for pointwise versions of properties.

**Reference (PR 10019):**

## `iterateFrobenius` Complete API

Complete `iterateFrobenius` API requires add/mul/1/0 each as a separate simp lemma.

**Reference (PR 10016):**

## Use `#find_home!` for Lemma Placement

**Reference (PR 10146):**

## More General Versions Preferred When Available

**Reference (PR 10146):**

## Place Lemmas Near Their Definitions

**Reference (PR 10146):**

## Dot-Notation Namespace Abbreviation

Use `abbrev TypeName.AliasName` to create dot-notation namespaces from existing types.

**Reference (PR 10238, eric-wieser):**
> "introduce `abbrev LinearMap.BilinForm`, and use that in place of the existing `BilinForm`"

## `assertInstancesCommute` for Non-Canonical Norms

When defining non-canonical norm instances, use `assertInstancesCommute` to verify instance coherence.

**Reference (PR 10276, eric-wieser):**

## Define `Equivalence`-Flavored Iso First for Better Simp Lemmas

When creating isomorphisms, define the `Equivalence`-flavored iso first for better simp lemma generation.

**Reference (PR 10278, joelriou):**

## Keep Particular Cases Near General Cases

When splitting files, keep closely related particular cases near their general counterparts.

**Reference (PR 10207, sgouezel):**

## `Basic.lean` Naming for Main Definition Files

Files with primary definitions should follow `Module/Basic.lean` naming convention.

**Reference (PR 10207, sgouezel):**

## Split-Only PRs Should Not Contain Proof/Style Changes

File-split PRs should only move code — no proof or style changes.

**Reference (PR 10272, Ruben-VandeVelde):**

## `fun_prop` Collector File Placement

`fun_prop` lemmas should be placed in collector files, not in the definition files.

**Reference (PR 10364, urkud):**

## Bridging Lemmas: Module Placement Design Smell

When a lemma bridges two modules and neither can import the other, it's a design smell for module organization.

**Reference (PR 10303):**

## Compound Instance Names: Exact Assumption Wording Matters

Compound instance names are acceptable but exact assumption wording matters for predictability.

**Reference (PR 10376, sgouezel):**

## Uniform Asymptotics Docstring Template

Uniform-on-set lemmas should follow the standard mathlib docstring template for uniform asymptotics.

**Reference (PR 10345):**

## `@[fun_prop]` at Definition Sites

`@[fun_prop]` attributes should be placed at definition sites (`ContinuousAt`/`ContinuousOn` definitions), not just at operation theorems.

**Reference (PR 10488):**

## Delete Dead Shim Files

Dead shim files should be deleted after distributing `@[fun_prop]`, not deprecated.

**Reference (PR 10488):**

## Universe Variable Ordering for Ergonomic Explicit Instantiation

Order universe variables to allow clean `.{variable}` syntax when explicitly instantiating.

**Reference (PR 10418, joelriou):**
> "Changing the order of the universes would allow you to write `.{t}` instead of `.{_, _, _, t, _}`"
