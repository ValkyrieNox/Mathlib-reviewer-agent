# Line Breaking

## Break at `:` First

When wrapping theorem declarations or definitions, break at the `:` before breaking anywhere else in the type signature.

**Do:**
```lean
theorem hasLeftInverse_of_injective
    {α β : Type*} [NonEmpty α] [NonEmpty β] (f : α → β) (hf : Injective f) :
    ∃ g : β → α, LeftInverse g f := ...
```
**Don't:** Break argument binders first when a colon break expresses the shape more clearly.

## Continuation Indentation: 4 for Signatures, 2 for Bodies

Use a consistent continuation offset in declarations and proofs.

**Do:** Indent wrapped type signatures by 4 spaces and proof body lines by 2 spaces.
**Don't:** Mix continuation widths inside one declaration.

## Lean 4 Definition Bodies Use Indented Layout

Lean 4 style enforces indented layouts in definition bodies, not just declaration signatures.

## Trailing `:` Over Leading `:`

In theorem declarations, prefer trailing `:` (the Lean 4 standard) over leading `:`.

## Keep Lines Within 100 Characters

All lines must stay within the 100-character width limit. This is enforced by linter even in porting PRs.

## Don't Force a Newline After `:` If It Already Fits

If a declaration fits within the width limit, keep the return type on the same line.
If wrapping is needed, break at the `:` rather than in the middle of argument binders.

## Structure Literals: Single-Line or One-Field-Per-Line

When formatting structure literals, use one consistent layout strategy.

**Do:** Keep all fields on one line for short literals, or put every field on its own line for multiline literals.
**Don't:** Mix styles within one literal (some fields inline, others line-broken).

## Prefer `<|` Over `$` in New Application Rewrites

Keep application style aligned with current Lean 4 mathlib conventions in new edits.

**Do:** Use `<|` for right-associated application chains in new and touched lines.
**Don't:** Rewrite existing `<|` chains to `$` during port cleanup.

## Avoid Hanging `by` in Tuple and Constructor Arguments

**Do:** Break before `by` so each tuple or constructor argument stays visually attached to its parent term.
**Don't:** Start a later tuple or constructor argument with a hanging `by` that obscures argument boundaries.

## Avoid Gratuitous Vertical Expansion

Port cleanups should not add extra blank-line blocks when the proof is already readable.

**Do:** Keep short proofs compact when each step is clear and line width stays compliant.
**Don't:** Add newline-heavy formatting that makes one-line or two-line proofs longer without improving clarity.

## Keep Section-Level Indentation Flat

Local sections organize declarations but do not change declaration indentation policy.

**Do:** Keep declarations inside `section` blocks aligned with the file baseline, with standard continuation indentation only where wrapping requires it.
**Don't:** Add extra declaration indentation simply because code appears inside a `section`.

## Keep Wrapped Binders Attached to Their Expression

Line breaks should preserve visual grouping in long applications and theorem statements.

**Do:** Place wrapped binders and key arguments so each continuation line still reads as one expression.
**Don't:** Split binders onto detached lines that make argument association unclear.

## Batch 92 Signals: Docstring Wrapping at Semantic Boundaries

Docstring fixes are reviewed for phrasing layout, not just wording correctness.

**Do:** Split long docstrings at logical phrase boundaries and keep line width compliant.
**Don't:** Keep single long lines when the sentence has natural semantic split points.

**Reference (PR 9211, urkud):** explicit request to align line breaks with logical phrase structure.

## Style Linter Auto-Fixes Are Advisory, Not Canonical Layout Rules

Lint output is useful but not a full style oracle for indentation and layout.

**Do:** follow the style guide for final indentation (for example, theorem proof bodies start with exactly two spaces), even if a linter suggestion differs.
**Don't:** treat auto-fix output from lint bots as the final source of truth for declaration/proof layout.

**Reference (PR 10834, loefflerd):**
> "the style linter ... suggestions for how to correct the errors it finds are extremely unreliable."
> "the first line of the proof of any theorem should always have an indent of exactly 2 spaces."
