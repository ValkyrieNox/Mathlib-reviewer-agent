# Notation vs Definitions

## Prefer Definitions Over Notation

Notations are for common, well-established mathematical notation only. When a concept might need elaboration, pattern matching, or access to underlying data, use a definition.

**Do:** Define a named function
**Don't:** Create notation for a concept that has only one intended instance

Notations obscure computational content, interfere with the elaborator, and cannot be inspected or partially applied.

## Operator-Like Syntax Uses Operator Declarations

When syntax is a true unary or binary operator, declare it with `prefix` or `infix` forms.

**Do:** Use `prefix:max` / `infix` declarations for operator-style syntax.
**Don't:** Encode operator-style syntax as generic `notation` when operator declarations fit.

## No Thin Wrapper Definitions

A definition that is just a simple composition of existing APIs is not automatically worth adding.

**Do:** Inline `f.mergeWith (fun _ => (.+.)) g` at use sites if it only appears once or twice
**Don't:** Add `HashMap.add` as a standalone definition unless it has broad reuse

Definitions have a cost: documentation requirements, compile time, and cognitive load on users.

## New Behavior Branches Need Usage Justification

If a tactic path adds complexity but may not be used in practice, provide evidence of actual usage before merging it as surface behavior.

## Preserve Implicit-Argument Contracts During Signature Refactors

Refactoring proof arguments must not accidentally change how non-proof arguments are inferred.

**Do:** Keep data-argument explicitness stable when changing proof binders.
**Don't:** Make non-proof arguments implicit as a side effect of signature cleanup.

## Documentation and Parser Must Agree

If documentation shows notation with delimiters, enforce them in the parser — or explicitly document the looser behavior.

## Name Local Notations When Conflicts Are Possible

Scoped/local notation declarations should have explicit names when they can collide across files.

**Do:** Assign explicit names to local notation declarations in ported files with known parser conflicts.
**Don't:** Keep anonymous local notation declarations that can produce environment-name collisions.

## Keep Backend Notation Out of User-Facing Surface

Expose the standard surface form, not the internal macro backend.

**Do:** Use `∀ᵉ` syntax only as a backend for other macros, expose `∀` to users

## Do Not Overload Core Constructor Notation on Unrelated Types

Core constructor notation should keep its native pattern-matching behavior.

**Do:** Use dedicated constructors or notation that preserves predictable matching behavior for custom types.
**Don't:** Rebind core constructor notation such as `::` for unrelated datatypes when it breaks pattern matching.

## Scope Unavoidable Overloaded Constructor Notation

If historical compatibility requires overloaded constructor-like notation, keep it scoped.

**Do:** Put overloaded constructor notation behind a dedicated scope and require explicit scope opening.
**Don't:** Expose overloaded constructor notation globally.

## Match Established Precedence and Shape for Analogous Notation

New notation that mirrors an existing family should copy the established parser shape and precedence.

**Do:** Reuse proven notation patterns and precedence levels from the analogous core family.
**Don't:** Introduce ad hoc precedence levels or macro shapes for notations that already have a canonical model.

## Thread Precedence Through Parser and Macro Expansions

When notation supports optional precedence, carry that annotation through every syntax and macro branch.

**Do:** Propagate precedence markers from parser syntax into generated macro arguments and scoped variants.
**Don't:** Parse precedence in one branch and drop it in another branch of the same notation command.

## Keep Optional Pretty-Printer Notation Behind Explicit Scope

Alternative notation styles should be opt-in.

**Do:** Expose optional pretty-printing forms behind `open scoped ...`.
**Don't:** Force global pretty-printer changes for optional notation surfaces.

## Define Reusable Notation as Scoped Notation in the Owning Module

Reusable notation should be defined once at its API owner and imported by scope.

**Do:** Define reusable notation as `scoped[...] notation ...` in the owning module and use it via `open scoped ...`.
**Don't:** Re-declare equivalent `local notation` snippets across downstream files.

## Keep Porting Shorthand Notation Local and Hygiene-Safe

**Do:** Use `local notation3` inside the exact section that needs temporary shorthand notation, and write parenthesized forms such as `(F).map` when dot parsing is ambiguous.
**Don't:** Disable hygiene and add section-spanning `scoped notation` workarounds for temporary shorthand names.

## Keep Notation Tokens Layout-Neutral

Notation tokens should describe syntax, not visual padding.

**Do:** Keep notation token strings delimiter-focused and let formatter and pretty-printer handle whitespace.
**Don't:** Add leading or trailing whitespace inside notation token strings to force layout.

## Fix Shared Notation Infrastructure Before Per-Notation Workarounds

**Do:** Fix shared notation command behavior when many notations depend on it.
**Don't:** Replace each notation with verbose per-notation workaround code that duplicates infrastructure.

## Document Reproducible Regressions Before Global Notation Disambiguation

Global notation disambiguation changes must be tied to concrete failures.

**Do:** Record a reproducible timeout or elaboration-failure site before introducing notation disambiguation workarounds.
**Don't:** Change notation globally without a concrete failing example.

## Prefer Typeclass-Dispatched Overloads Over Forked Symbol Families

When one notation should work across multiple container families, dispatch through typeclasses.

**Do:** Use one overloaded notation with a dedicated dispatch class when semantics align.
**Don't:** Fork near-identical notation symbols only to avoid elaboration ambiguity.

## Use Scoped `syntax` Plus `macro_rules` for Delimiter-Sensitive Notation

**Do:** Use scoped `syntax` and `macro_rules` for delimiter-sensitive notation forms.
**Don't:** Keep fragile plain `notation` declarations when parser edge cases break expected bracket or index syntax.

## Use Macro-Based Notation When Pretty Printing Fails

Some notation declarations cannot round-trip through the pretty printer when dot notation or binder variables are involved.

**Do:** Switch to scoped syntax or local macro-based notation forms when plain notation cannot pretty-print correctly.
**Don't:** Keep plain notation declarations that break pretty-print round trips for supported user syntax.

## Do Not Reuse Established Symbols for Non-Equivalent Objects

**Do:** Pick notation that matches established mathematical semantics for the object being defined and use a disambiguating form when semantics differ.
**Do not:** Reuse a standard symbol family for a different construction when users would infer a stronger or different meaning from the notation.

## Delimit Nested Tactic Syntax Explicitly

**Do:** Use explicit parser delimiters such as `colGt tacticSeq` or bracketed tactic blocks for tactic combinators that accept a trailing tactic sequence.
**Don't:** Rely on ambiguous indentation parsing that can accidentally consume following tactics.

## Pair Parser-Boundary Changes with Regression Tests

**Do:** Add parser tests that cover trailing-tactic and indentation edge cases whenever notation or tactic syntax boundaries change.
**Don't:** Merge syntax-boundary edits without executable tests for non-indented and chained tactic cases.

## `fun _ ↦` Over `λx, ...` for Constant Anonymous Functions

Lean 4 style prefers `fun _ ↦ ...` over `λx, ...` for anonymous constant functions in both code and docstrings.

**Do:** `fun _ ↦ 1`, `fun _ ↦ S`
**Don't:** `λx, 1`, `λx => S` — the `λ` form is Lean 3 style

**Reference (PR 6640, eric-wieser):**
> "The constant function should be written `fun _ ↦ 1` rather than `λx, 1`."

## `a * b⁻¹` vs `a / b` in Names: Match the Algebraic Context

Use `a * b⁻¹` in lemma names and notation for groups; use `a / b` for fields. The notation choice should match the algebraic context where the operation is most natural.

**Do:** Group context uses `*` and `⁻¹`; field context uses `/`
**Don't:** Use `/` notation in group-only contexts where `*` and `⁻¹` are more natural

**Reference (PR 6640, eric-wieser):**
> "For groups, `a * b⁻¹` is more natural; for fields, `a / b` is appropriate."

## Document New Notation in Module Header Docstrings

When a file introduces new notation (especially notation for algebraic roots or similar concepts), document what notation is introduced in the module docstring so users know what to expect.

**Do:** Add a line in the module docstring like `Notation: `p.[A]-roots` is the set of `A`-roots of a polynomial.`
**Don't:** Introduce notation without any documentation in the file header

**Reference (PR 6740, alexjbest):**
> "It might be nice to add to the module docstring a note about what notation is being introduced."

## Use `notation3` with Multiple `scoped` Declarations

The `notation3` command now supports multiple `scoped` declarations. Use this for more expressive notation that opens multiple scopes.

**Do:** `notation3 "foo" {scoped op1} {scoped op2} => ...`
**Don't:** Work around the old single-scoped limitation with ad hoc notation declarations

**Reference (PR 6793, eric-wieser):**
> "`notation3` now supports multiple `scoped` declarations."

## Use `Set.range Matrix.scalar` for Scalar Matrix Membership

When expressing that a matrix is a scalar matrix (a multiple of the identity), use `Set.range Matrix.scalar` to express the set of all scalar matrices. This is more readable and idiomatic than more verbose formulations.

**Do:** `M ∈ Set.range (Matrix.scalar n)` — clean, idiomatic way to express "M is a scalar matrix"
**Avoid:** Verbose formulations when `Set.range Matrix.scalar` captures the concept directly

**Reference (PR 7810, eric-wieser):** "Could use `Set.range Matrix.scalar` to express when a matrix is a scalar multiple of identity"

## `$` Deprecated; Use `<|` Instead

In new code, use `<|` (function application operator) rather than `$` (legacy forward application). `<|` has better precedence and is the current mathlib convention.

**Do:** `f <| x` — pipe application, means `f x`
**Don't:** `f $ x` — legacy, deprecated

**Reference (PR 8202, eric-wieser):** "note `$` is deprecated in favor of `<|` in mathlib"

## `abbrev` for Category Theory Notation Abbreviations

Use `abbrev` (not `def`) for notation abbreviation helpers in category theory. This signals that the definition is transparent and purely for notational convenience.

**Pattern:**
```lean
abbrev obj₂ (H : C ⥤ D ⥤ E) (A : C) (B : D) : E := (H.obj A).obj B
```

**Rule:** Use `abbrev` for notation helpers that are definitionally equal to longer expressions. Use `def` for things with actual computational content or where transparency isn't desired.

**Reference (PR 8118, joelriou):** "`abbrev` for functor notation abbreviations"

## `set_option quotPrecheck false in` Notation Workaround

When Lean 4's notation parser (`quotPrecheck`) rejects valid notation due to parser limitations, use `set_option quotPrecheck false in` as a local workaround.

**Pattern:**
```lean
set_option quotPrecheck false in
/-- Notation for the filter of punctured neighborhoods of a point. -/
scoped[Topology] notation "𝓝[≠] " x:100 => letI z := x; nhdsWithin z ({z}ᶜ)
```

**Rule:** Only use as a local workaround. Document why it was needed. The issue is typically that the parser can't see through the notation structure to validate it correctly.

**Reference (PR 8056, kmill):** The workaround for `𝓝[≠]` notation

## `abbrev` for Thin Type Aliases with Explicit Parameters

When a type alias takes an explicit parameter to make the context clear (like `Set.incl s` from `Subtype.val`), use `abbrev` rather than `def`. The `abbrev` form is definitionally transparent, aiding TC search.

**Do:**
```lean
abbrev incl (s : Set α) : s → α := Subtype.val
@[simp] theorem incl_apply (s : Set α) (x : s) : Set.incl s x = x := rfl
```
**Avoid:** `def incl (s : Set α) : s → α := Subtype.val` — `abbrev` is more transparent for TC

**Also:** Add a `@[simp]` lemma characterizing the definition, and a docstring noting it is defeq to `Subtype.val`.

**Reference (PR 8107, eric-wieser):**
> "`abbrev incl (s : Set α) : s → α := Subtype.val`"
> "Add `Set.incl` abbreviation for `Subtype.val`"

## `∀` Reserved for Propositions; `Π` for Dependent Types

In type signatures, `∀` should be reserved for propositions and `Π` for dependent function types.

**Do:** `Π i, s i` or `(i : ι) → s i` for dependent function types
**Don't:** `∀ i, s i` when the result is a Type (not a Prop)

**Reference (PR 9445, riccardobrasca):**
> "I really think `∀` should be reserved for propositions."

## `abbrev` over `notation` for RW-Compatible Aliases

When creating aliases, `abbrev` works with `rw` while `notation` does not.

**Do:** `abbrev foo := bar` — rw-compatible
**Don't:** `notation ... := ...` — rw-incompatible

**Reference (PR 9477, jcommelin):**
> "`abbrev` is strictly more powerful than `notation` ... the notation one won't work with `rw`."
