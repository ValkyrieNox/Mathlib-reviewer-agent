# Long Proof Documentation

## Comment Proofs Over ~50 Lines

For proofs exceeding ~50–70 lines, add comments describing the **mathematical strategy** — not the tactic steps.

**Comment what to include:**
- Why is this approach taken?
- What is the key insight?
- What does each major proof block accomplish?

**Do not:** Comment every tactic step. Comment at the level of mathematical reasoning.

## Large Files Need Style Exception, Compression, or Split

Files exceeding ~1500 lines require either style-exception, compression (group lemmas tightly in 3-line groups), or split into follow-up PRs.

**Do:** Add to style-exceptions, compress related lemmas into tight groups, or split
**Don't:** Leave files >1500 lines with no action

**Reference (PR 9436, alreadydone):**
> "Seems we need to add Jacobian.lean to style-exceptions (or compress it, or split it up)."

## Compress Related Lemmas into Tight Groups

Group related lemmas without blank lines between them (3 consecutive lines is a common pattern).

**Reference (PR 9436, alreadydone):**
> "I think you can compress these to three consecutive lines."

## `@[simp]` Inline with Declaration Is Idiomatic

Placing `@[simp]` on the same line as `def`/`lemma` is common and idiomatic.

**Do:** `@[simp] theorem foo := ...`
**Don't:** Separate `@[simp]` onto its own line as a non-standard variant

**Reference (PR 9436, alreadydone):**
> "`@[simp]` on the same line as def/lemma is even more common than removing blank lines."

## Add Docstring Inline Directly at Declaration

Rather than adding a docstring separately, add it inline at the declaration site.

**Do:** `/-- docstring --/ def foo := ...`
**Don't:** Separate docstring addition from definition

**Reference (PR 9436, alreadydone):**
> "Can't you add the docstring here directly?"

## `set_option maxHeartbeats N in` for Expensive Proofs

Explicit heartbeat limits before computationally expensive proofs prevent timeouts during porting.

**Reference (PRs 9644, 9654):**
> `set_option maxHeartbeats 400000 in` for computationally heavy proofs

## `set_option simprocs false in simp`

For bypassing simproc loops that cause infinite simp recursion (lean4#3124 workaround).

**Reference (PRs 9642, 9644, 9649):**

## `all_goals decreasing_with` Idiom

`decreasing_by all_goals ...` is idiomatic for applying WF tactics across all goals.

**Reference (PRs 9642, 9649):**

## `letI` Inside Theorem Statements

Moving local instance declarations from `local instance ... in theorem` into inline `letI` within theorem statements for better error hygiene.

**Reference (PR 9654):**

## Avoid Over-Indented Proof Bodies

Proof bodies should not be over-indented; main proof starts at column 0.

**Reference (PR 9734, YaelDillies):**
> "No point indenting the main part of a proof"

## Too Many Goals: Inline or Use Bullet Points

When a proof block has many goals (5+), inline what can be inlined and use bullet points for the rest.

**Reference (PR 9734, dupuisf):**
> "At this point in the proof, there are 5 goals: many can be inlined, rest should use bullet points"

## `2⁻¹` over `1/2` in Theorem Statements

Prefer `x⁻¹` over `1/x` in theorem statements — mathlib has almost eliminated `1/x`.

**Reference (PR 9734, YaelDillies):**
> "Use `2⁻¹`" (not `1/2`)

## Lean 4 `norm_smul` Explicit First-Arg Requirement

Lean 4 requires explicit first argument for `norm_smul` when type can't be inferred.

**Reference (PR 9700, 9703):**
> `norm_smul c (iteratedFDeriv ...)` — explicit first arg required

## `ℝ≥0` over `ENNReal` for Non-Negative Real Constants

Use `ℝ≥0` over `ENNReal` for non-negative real constants in volume computations.

**Reference (PR 10029):**

## `dsimp only` for Definitional Cleanup Signals Intent

Using `dsimp only` makes intent clear when merely tidying definitional equality.

**Reference (PR 10057, kbuzzard):**

## Proof Layout: Conclusion on Own Line When Spanning Multiple Lines

When a theorem conclusion breaks across multiple lines, the `:= proof` should start on a new line.

**Reference (PR 10238, eric-wieser):**
> "if the conclusion is broken across multiple lines, then the proof should get its own line"
