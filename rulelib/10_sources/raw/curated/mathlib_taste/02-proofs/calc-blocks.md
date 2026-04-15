# `calc` Blocks

## Use `·` Bullet Notation for Multi-Goal Proofs

When one proof step creates multiple goals, use `·` (dot bullet) notation to delimit each branch.

**Do:**
```lean
suffices : P
· show Q from h₁
· show R from h₂
```
**Don't:** Use `all_goals` or semicolon chains without explicit bullet delimiters

**Rule:** After `suffices`, only the first goal gets extra indentation; subsequent goals are at base indentation level. PR 6051.

## Backward Reasoning — End with Simplest Expression

When using `calc` to prove an inequality, end the chain with the **simplest expression**. This makes the lemma easier to name and mirrors natural proof reasoning.

```lean
calc (G □ H).edist x y ≤ w_app.length
    _ = wG.length + wH.length
    _ = G.edist x.1 y.1 + H.edist x.2 y.2  -- end with simplest
```

## No Blank Lines in Proof Bodies Without Comments

Mathlib discourages blank lines inside proof bodies. If visual separation is needed, add a comment explaining the split.

**Do:** Add a comment describing the purpose of the split
**Don't:** Leave blank lines without explanatory comments

## Batch `simp only` Calls into One

When multiple `simp only [...]` calls appear in sequence, merge them into a single call.

**Do:** `simp only [lemma1, lemma2, lemma3, map_add, map_sub, smul_eq_mul]`
**Don't:** Multiple separate `simp only` calls that could be merged

**Reason:** A single `simp only` call is more robust to future definition changes and easier to read. PR 6052.

## Use `?_` to Defer Local `calc` Obligations

When a `calc` chain needs deferred side goals, mark those goals directly in the chain.

**Do:** Put `?_` on the exact `calc` step that should leave a postponed goal.
**Don't:** Emulate deferred Lean 3 brace blocks or keep an oversized `calc` step with hidden side-goal work.

## Avoid Hanging `by` as Tuple/Structure Constructor Arguments

When a `by` block appears as an argument inside a tuple or anonymous structure constructor, it can be misleading about which group it belongs to.

**Do:** Keep `by` on its own line or use a named intermediate when the surrounding tuple/struct starts on the previous line.
**Don't:** Use hanging `by` as a tuple argument where the previous sibling ends earlier on the same line and the `by` block starts elsewhere — this makes parent-group identification hard.

**Example fix:**
```lean
-- Bad (misleading indentation):
⟨fun h => Nat.eq_zero_of_le_zero <| le_of_lt_succ <| by rw [h]; decide,
  by rintro rfl; simp⟩

-- Better:
⟨fun h => 
    Nat.eq_zero_of_le_zero <| le_of_lt_succ <| by rw [h]; decide,
  by rintro rfl; simp⟩
```

(PR 3825: digama0's extensive review of `bye-bye, solo bys`)

## Keep `by` on Its Own Line with Proper Block Indentation

When the proof body for a line is a `by` block, keep `by` on its own line and indent the block contents.

**Do:**
```lean
have : x ∈ K :=
  by
  rw [hf, hg]
  exact hx
```
**Don't:** Put `by` at the end of the declaration line, especially when the next line is a semicolon-chained continuation.

(PR 3787, PR 3825)

## Use `·` Bullets for Separate Subgoals on Different Lines

When splitting goals, put each on its own line with `·` bullet rather than using semicolon chains.

**Do:**
```lean
· exact Or.inl h₁
· exact Or.inr h₂
```
**Don't:** `exact Or.inl h₁; exact Or.inr h₂` (harder to parse when goals change)

(PR 3787, PR 3825)

## Don't Remove `rw ...;` When It Is the Actual Fix

If a line is `rw ...; ...` and the removal causes a regression, don't remove it just because it "looks cosmetic." A `rw;` on its own line may be doing essential propositional work.

**Do:** Investigate what the `rw;` line actually does before removing it.
**Don't:** Remove `rw;` cleanup lines just because they look redundant.

(PR 3825: digama0's comment "Don't remove this unless you are fixing the issue")

## Struct Field Indentation: All Fields at Same Level in `⟨{...}⟩`

When struct fields span multiple lines inside an anonymous constructor `⟨{...}⟩`, all fields should be at the same indentation level (after the opening `{`). This matches the pattern used throughout mathlib.

**Do:**
```lean
out' :=
⟨{ set := spanningSets μ
    set_mem := fun _ ↦ trivial
    finite := by
      intro i
      simp only [...]
      exact ENNReal.mul_lt_top ENNReal.coe_ne_top (measure_spanningSets_lt_top μ i).ne
    spanning := iUnion_spanningSets μ }⟩
```

**Don't:** Vary the indentation between fields — some indented more than others.

**Rationale:** All struct fields inside `⟨{...}⟩` should align at the same visual level. The opening `{` is placed after `⟨{ ` (note the trailing space), and each field name starts at the same column as the first field. PR 6137.

## `⟨{` + `}` for Anonymous Struct Constructor on Multiple Lines

When constructing an anonymous struct with multiple fields across lines, use `⟨{ ... }⟩` syntax with all fields at the same indentation level. The opening `⟨{` is followed by a space, and the closing `}⟩` closes the constructor.

**Do:** `⟨{ field₁ := val₁ ... fieldₙ := valₙ }⟩`
**Don't:** Indent fields inconsistently or omit the braces.

**Reference (PR 6137):** GitHub's suggestion rendering of `⟨{ set := ... }⟩` requires monospace alignment to be readable.

## Inline Proofs Are Preferred for Short `calc` Steps

For short proofs within `calc` blocks, inline proofs (directly after `:=`) are often cleaner than `?_` hole deferral.

**Do:**
```lean
calc a ≤ b := h₁
    _ = c := h₂
```
**Don't:** Use `?_` holes for every step when the proof is short and direct.

**Reference (PR 6307, kim-em):**
> "For short calc block steps, inline proofs are often preferable to the `?eqn` style."

## Move Proofs into `calc` Blocks to Reduce Lemma Duplication

When a proof lemma exists below a `calc` block and the block can express the same reasoning, consider moving the reasoning into the `calc` and deleting the separate lemma.

**Do:** Inline short lemma reasoning into the `calc` block directly.
**Don't:** Keep separate proof lemmas that are essentially identical to what a `calc` block already expresses.

**Reference (PR 6308, kbuzzard):**
> "Consider moving this proof up and deleting the lemma below."

## Avoid `⟨⟨⟨{` Multi-Level Nesting in Structure Constructors

Deeply nested anonymous structure constructors like `⟨⟨⟨{ ...` are hard to read and should be avoided.

**Do:** Break deeply nested structure constructions into named intermediate `have` or `let` bindings.
**Don't:** Stack multiple anonymous constructors `⟨⟨⟨{` without breaking them into named components.

**Reference (PR 6320, eric-wieser):**
> "The `⟨⟨⟨{` pattern is awkward."

## Use `·` Bullet in `calc` Steps for Deferred Obligations

When a `calc` step defers its proof obligation with `?_`, use `·` bullet for the proof body.

**Do:**
```lean
calc a ≤ b := by
  · erw [h₁]
  · exact h₂
```
**Don't:** Omit bullet delimiters on deferred `calc` obligations when multiple goals remain.

**Reference (PR 6308, eric-wieser):**
> "TODO comments should use `·` as the placeholder when steps remain to be written."

## Use `simp only [...]` Instead of Bare `simp` When Simplification Is Non-Terminating

When `simp` would not terminate or would be slow on a given lemma, replace it with `simp only [...]` listing exactly the lemmas needed.

**Do:** `simp only [← hfg, mem_ker, map_sub, map_add, hgh _, sub_self]` — explicit lemmas prevent non-termination
**Don't:** `simp` without explicit lemmas when the full simplification path is unknown or expensive

**Reference (PR 6425, RemyDegenne):**
> "This looks like a non-terminal simp. Please replace it by a `simp only [...]`."

## Balance All `namespace` and `section` Blocks with Matching `end`

Every opened `namespace` or `section` block must be closed with a matching `end`. An opened-but-unclosed section is a bug.

**Do:** Open a `section`, use it, then immediately close with `end`. Check the file for balance before PR.
**Don't:** Leave a `section` or `namespace` open at end-of-file; don't open sections without closing them.

**Reference (PR 6425, RemyDegenne):**
> "Please close that namespace at the bottom of the file."
> "Also, here you open a section that you never close. Let's remove that line."

## Prefer Term Mode Over `by exact` for Short Structure Proofs

For short structure construction proofs, prefer direct term-mode constructions over `by exact`.

**Do:** `ext rfl` or `TensorProduct.comm R N M` — clean, direct term proofs
**Don't:** `by exact TensorProduct.comm R N M` — extra `exact` wrapper adds verbosity without clarity

**Exception:** When the proof has nontrivial structure requiring multiple tactics, `by exact` or a proof block is appropriate.

**Reference (PR 6447, riccardobrasca):**
> "The `exact` can be removed if the proof is just a term."

## Inline Short `calc` Chains Rather Than Extracting Intermediate Lemmas

When a `calc` chain is short and has no reuse value, prefer writing it inline as a proof block rather than extracting a separate named lemma.

**Do:** Write the short chain inline in the proof body
**Don't:** Create a named lemma for a 2-3 step `calc` that is used only once

**Reference (PR 6447, kbuzzard):**
> "Stupid golf suggestion; feel free to ignore. Same idea a few lines later probably also works." — a reviewer offering a golf suggestion that shortens a calc block in-place.

## Prefer `ext` with the `@[ext]` Attribute Over Explicit Extensionality Proofs

When writing extensionality lemmas for structures like `TensorProduct`, ensure the base extensionality lemma carries `@[ext]` so that `ext` alone suffices without explicit structural recursion.

**Do:** Add `attribute [ext] TensorProduct.ext` in the module and write `ext n q` in proofs
**Don't:** Write `TensorProduct.ext <| ext <| fun n q ↦ ...` every time — the `@[ext]` attribute makes this unnecessary

**Reference (PR 6447, eric-wieser):**
> "Better would be `attribute [ext] TensorProduct.ext` then you can just use `ext n q` here."

## Inline Short Proofs in `calc`; Use `by exact` Only When Needed

In `calc` blocks, short proof steps can be inlined without `exact` wrapper when they are definitional or one-liners.

**Do:** `calc a ≤ b := h₁; _ = c := h₂` — inline short proofs without `by exact`
**Don't:** `calc a ≤ b := by exact h₁; _ = c := by exact h₂` when the proof is a one-liner term

**Reference (PR 6583, sgouezel):**
> "No need for this, your calc block is up to defeq." — about removing `by exact` wrappers.

## `←` Rewrite Direction in `calc` Blocks

In `calc` blocks, the `←` arrow reverses the rewrite direction. Use `simp only [← one_add_one_eq_two]` to rewrite `2` back to `1 + 1`.

**Do:** `simp only [← one_add_one_eq_two]` — reverse direction to end the chain cleanly
**Don't:** Use forward rewrite when the reverse direction closes the chain

**Reference (PR 6583, sgouezel):**
> "There is a consensus that this is the preferred style."

## Use `SetLike.ext` Explicitly in Extensionality Proofs

When an extensionality proof uses `SetLike.ext` (from the `SetLike` structure hierarchy), write it explicitly rather than relying on implicit coercions.

**Do:** `SetLike.ext hfg` — explicit about which extensionality lemma is being used
**Don't:** `SetLike.ext fun _ _ ↦ ...` when the short form `SetLike.ext hfg` is available

**Reference (PR 6447, kbuzzard + eric-wieser):**
> "I think this is `SetLike.ext_iff.symm`."

## `have ... :=` over `have ... by` in Lean 4

Lean 4 prefers term-mode `have ... :=` over proof-block `have ... by` for simple equalities and structure constructions. The `from` keyword is used after the `:=` when a proof block follows.

**Do:** `have h : x = y := by rw [h₀]; rfl`
**Don't:** `have h : x = y by { rw [h₀]; rfl }`

The `:=` form is leaner and is the preferred Lean 4 style. The `from` keyword is used when a proof block follows the `:=`.

(PR 6964: ericrbg, sgouezel, digama0 on avoiding lean3 style `have/suffices`)

**Exception:** `have ... by` is acceptable when the proof contains complex tactic-level reasoning that benefits from explicit indentation and structure.

## `suffices ... by ...` for Compact Proofs

When a `suffices` goal is immediately proved by a single tactic, use the inline `suffices ... by ...` form rather than a separate `suffices h : ...` block.

**Do:** `suffices h : P by rw [h₀]`
**Don't:** 
```lean
suffices h : P
· show Q from h₁
· show R from h₂
```

For simple single-tactic cases, the inline `by ...` form is preferred:
```lean
suffices ∀ b, f a₀ ≤ b → ∃ a, b < f a by
  obtain ⟨a, ha⟩ := this m (hm' a₀)
  exact ha.not_le (hm' a)
```

(PR 6934, PR 6964)

## `from` Keyword for Lean 4 Proof Block Introductions

The `from` keyword replaces the bullet `·` after `:=` when introducing a proof block for `have`, `suffices`, or similar declarations in Lean 4.

**Do:** `have h : P := from by { rw [h₀]; exact h₁ }`
**Don't:** `have h : P := by { rw [h₀]; exact h₁ }` (Lean 3 style without `from`)

Note: `from` is optional in simple cases; its use is preferred when the proof block is complex enough that visual delimitation aids readability.

(PR 6964, digama0 on why the syntactic transformation is being done)

## Use `simp?` / `says` to Review Complex `simp` Calls

When a `simp` call is complex or non-obvious, use `simp?` (or `simp? [lemmas]`) to inspect the resulting simp set, then use `says` to commit the result cleanly.

**Do:** Run `simp? [h₁, h₂, ← h₃]` to see the resulting simp set; if correct, replace with the `says` form for documentation.
**Don't:** Leave a complex `simp` call without any review mechanism showing what it expanded to.

**Reference (PR 6447, riccardobrasca):**
> "`simp? [lTensor.inverse_of_rightInverse] says` — `simp` only says says it is a good example for the `says` tactic."


## Maintain Consistent `calc` Block Style Within a File

When a file uses `calc` blocks, maintain consistent style (e.g., all left-aligned or all indented) within the same file. Mixing styles within a file is confusing.

**Do:** Use the same `calc` block layout throughout a file
**Don't:** Mix left-aligned and indented `calc` blocks in the same file

**Rationale:** Consistent formatting makes `calc` blocks easier to read and maintain.

**Reference (PR 7576, eric-wieser):**
> "I think this should be fine, but note that the `calc` blocks in this file use left-aligned format, and you've added an indented one."

## Two-Space Indentation Inside Proof Blocks

Proof lines inside `by` blocks should use two spaces of indentation per nesting level, matching standard Lean 4 mathlib style.

**Do:** Two spaces per indentation level inside `by` blocks
**Don't:** Four spaces (non-standard in Lean 4 mathlib) or inconsistent indentation

**Rationale:** Lean 4 mathlib uses two spaces for indentation, not four. Consistent indentation aids readability.

**Reference (PR 8457, sgouezel):**
> "I took the liberty to change the indentation to be two spaces, as is mathlib's convention."

## Use `simp only [...]` to Suppress Non-Terminal Simp Lemmas

When a `simp` lemma fires at the wrong time (e.g., a non-terminal simp that would loop or simplify too aggressively), use `simp only [foo, bar]` to specify exactly which lemmas should fire.

**Do:** `simp only [h₁, h₂]` — explicit list prevents unwanted lemmas from firing
**Don't:** Plain `simp` — non-terminal or too-aggressive lemmas may fire unexpectedly

**Rationale:** `simp only` gives fine-grained control over which lemmas apply. This prevents non-terminal simp lemmas from causing loops or over-simplification.

**Reference (PR 7580, eric-wieser):**
> "Consider using `simp only [...]` to avoid this."
