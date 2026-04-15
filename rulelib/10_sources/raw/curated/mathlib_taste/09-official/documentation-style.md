# Documentation Style

> Source: [Lean Community Documentation Style](https://leanprover-community.github.io/contribute/doc.html)

## Header Comment

Each file starts with:
1. Copyright header
2. Import list (one per line)
3. Module docstring

```
/-
Copyright (c) Year Author. All rights reserved.
Released under Apache 2.0 license as described in the file LICENSE.
Authors: Author Name
-/
module

public import Mathlib.Logic.Defs
import Mathlib.Algebra.Group.Defs

/-!
# Title

Brief summary of contents.

## Main definitions
- `foo`: description
- `bar`: description

## Notation
- `||` : description

## References
See [AuthorYear] for details.
-/
```

### Module Doc Section Order

1. Title (`# Title`)
2. Summary (required)
3. Main definitions (optional)
4. Main statements (optional)
5. Notation (omit if none)
6. Implementation notes (optional)
7. References (optional)
8. Tags (optional — for text search)

### Header Format

- ATX-style headers (`#`, `##`)
- Delimiters `/-!` and `-/` on own lines
- Indent continuation lines by 2 spaces (markdown rule)

## Doc Strings

Every **definition and major theorem** must have a doc string.

**Format**: `/--` and `--/` with either newlines or single space between markers and text.

```lean
/-- Description of what `foo` does. -/
def foo := ...

/-- If `q ≠ 0`, the `p`-adic norm of `q` is `p ^ (-padicValRat p q)`.
If `q = 0`, the `p`-adic norm of `q` is `0`. -/
def padicNorm (p : ℕ) (q : ℚ) : ℚ := ...
```

### Rules

- Complete sentences end with **period**
- Imperative descriptions ("Apply ...") do **not** end with period
- Reference named theorems in **bold**: ``Use `@[mul_left_inv]`.``
- Math terms in correct case: `subgroup` not `SubGroup`
- Can lie slightly about implementation to convey mathematical meaning

### Multi-line Doc Strings

Subsequent lines **not** indented:
```lean
/-- `padicValRat` defines the valuation of a rational `q` to be
the valuation of `q.num` minus the valuation of `q.den`.
If `q = 0` or `p = 1`, then `padicValRat p q` defaults to `0`. -/
def padicValRat := ...
```

## Tactic Documentation

Tactics require docstrings matching Lean documentation style.

**Format**:
- Start with full sentence having tactic as subject
- List all options and forms as bullet points
- "Examples:" section with code blocks

## LaTeX and Markdown

| Use | Syntax |
|-----|--------|
| Lean identifiers | Backticks: `` `foo` `` |
| Math | `` `$...$` `` or `\(...\)` |
| Bold | `**text**` |
| Italic | `*text*` |
| Code | Backticks: `` `code` `` |

### LaTeX in Doc Strings

```lean
/-- For any two sets $s$ and $t$, we have $s \cup t = t \cup s$. -/
theorem union_comm (s t : Set α) : s ∪ t = t ∪ s := ...
```

## Citing Other Works

Add bibliography entries to `docs/references.bib`:
```bibtex
@article{AuthorYear,
  author    = {Author Name},
  title     = {Title of Work},
  journal   = {Journal Name},
  year      = {YYYY}
}
```

Reference in doc strings: `` See [[AuthorYear]] ``

## Linting

Run specific linters:

```lean
#lint only docBlame           -- doc strings only
#lint only docBlame docBlameThm -- doc strings and theorems
#lint                        -- all default linters
#lint docBlameThm            -- all default + theorems
```

| Linter | Checks |
|--------|--------|
| `docBlame` | Definitions without doc strings |
| `docBlameThm` | Theorems and lemmas without doc strings |
| `tacticDocs` | Tactics without doc strings |

## Citing in Doc Strings

Reference named theorems in bold:
```lean
/-- This is similar to `@[mul_left_inv]`. -/
```

Reference papers with citation keys:
```lean
/-- See [Author2020, Theorem 2.1] for the original proof. -/
```

## Best Practices

- Write doc strings that convey **mathematical meaning**, not implementation
- Place `TODO` comments for incomplete documentation
- Use `@-` to avoid hyperlinking in generated docs
- Separate sentences within a doc string with spaces (not newlines)
