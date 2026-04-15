# Code Style Guidelines

> Source: [Lean Community Code Style](https://leanprover-community.github.io/contribute/style.html)

## Variable Conventions

| Symbol | Meaning |
|--------|---------|
| `u, v, w` | Universe levels |
| `α, β, γ` | Generic types |
| `a, b, c` | Propositions |
| `x, y, z` | Elements of generic type |
| `h, h₁` | Hypotheses |
| `p, q, r` | Predicates and relations |
| `s, t` | Lists / sets |
| `m, n, k` | Natural numbers |
| `G, H` | Groups |
| `R` | Commutative ring |
| `K, 𝕜` | Field |
| `E, V` | Vector space |

Mathematical types use standard notation (G=group, R=ring, K=field, E=vector space).

## Line Length

**≤ 100 characters** (hard limit). Exceptions: URLs and imports.

## Header and Imports

```
/-
Copyright (c) 2024 Author Name. All rights reserved.
Released under Apache 2.0 license as described in the file LICENSE.
Authors: Author Name
-/
module

public import Mathlib.Logic.Defs

import Mathlib.Algebra.Group.Defs
import Mathlib.Data.Nat.Basic
```

- Module keyword on its own line after header
- Public imports first, skip a line, then other imports
- Alphabetical within each block
- `Authors:` (not `Author:`), no period at end, comma-space separated

## Module Docstrings

```
/-!
# Module Name

Brief summary of contents.

## Main definitions
- `foo`: description
- `bar`: description

## Notation
- `||` : the barrification operator

## References
See [AuthorYear] for details.
-/
```

## Theorem and Definition Formatting

**Indent**: 2 spaces additional indentation after theorem statement.

```lean
open Nat
theorem nat_case {P : Nat → Prop} (n : Nat) (H1 : P 0) (H2 : ∀ m, P (succ m)) : P n :=
  Nat.recOn n H1 (fun m IH ↦ H2 m)
```

**Operators**: spaces both sides of `:`, `:=`, and infix operators.

**Multi-line arguments**: indent additional 2 spaces per line.

```lean
theorem Nat.add_right_inj {n m k : Nat} : n + m = n + k → m = k :=
  Nat.recOn n
    (fun H : 0 + m = 0 + k ↦ calc
      m = 0 + m := Eq.symm (zero_add m)
      _ = 0 + k := H
      _ = k     := zero_add _)
    (fun (n : Nat) (IH : n + m = n + k → m = k) (H : succ n + m = succ n + k) ↦
      ...)
```

## Statement Style

**Always give explicit types** for all arguments and return types.

```lean
-- Good
def GoodStatement (n : ℕ) : Prop := ∃ k : ℕ, n + k = 3

-- Bad
def BadStatement (n) := ∃ k, n + k = 3
```

## Short Declarations

Can go on single line:
```lean
theorem succ_pos : ∀ n : Nat, 0 < succ n := zero_lt_succ
def square (x : Nat) : Nat := x * x
```

## `have` and `let`

**Short justification**: single line
```lean
example (n k : Nat) (h : n < k) : ... :=
  have h1 : n ≠ k := ne_of_lt h
  ...
```

**Long justification**: put on next line, indented
```lean
example (n k : Nat) (h : n < k) : ... :=
  have h1 : n ≠ k :=
    ne_of_lt h
  ...
```

**Tactic mode justification**: `by` on same line regardless of length
```lean
example (n k : Nat) (h : n < k) : ... :=
  have h1 : n ≠ k := by apply ne_of_lt; exact h
```

## Binders

Use space after binder. Write explicit types even if Lean can infer them.

```lean
example : ∀ (α : Type) (x : α), ∃ y : α, y = x := ...
```

## Anonymous Functions

- Use `·` for simple anonymous functions: `(· ^ 2)`
- Use `fun x => x * x` for named arguments
- Use `↦` (inserted as `\mapsto`) over `λ` in source code
- **Never use `λ`** — use `fun`

## Calculations (`calc`)

**Format**: left-aligned, underscore `_` left-justified for placeholders.

```lean
theorem reverse_reverse : ∀ (l : List α), reverse (reverse l) = l
  | []     => rfl
  | a :: l => calc
        reverse (reverse (a :: l))
    _ = reverse (reverse l ++ [a]) := by rw [reverse_cons]
    _ = reverse [a] ++ reverse (reverse l) := reverse_append _ _
    _ = reverse [a] ++ l := by rw [reverse_reverse l]
    _ = a :: l := rfl
```

## Tactic Mode

**`by` placement**: on line prior to tactic, not on its own line.

```lean
theorem foo {x y} (h : x = y) : y = x := by
  rw [h]
```

**Single-line tactic proofs**: `by tac1; tac2; tac3` acceptable.

**Per-line tactic proofs**: indent each tactic.

```lean
example {p q : Prop} (h₁ : p → q) (h₂ : q → p) : p ↔ q := by
  refine ⟨?imp, ?converse⟩
  case converse => exact h₂
  case imp => exact h₁
```

**`·` bullet** for side goals: not indented.
```lean
· exact Or.inl h₁
· exact Or.inr h₂
```

## `simp` Calls

**Do not squeeze** terminal `simp` calls (those closing the goal or followed only by `ring`, `field_simp`, `aesop`).

Reasons:
- Squeezed calls are longer and drown useful info
- Renamed lemmas break squeezed calls

## Transparency and API Design

| Level | Unfolds | Use |
|-------|---------|-----|
| `reducible` | Always | Fast transparent definitions |
| `semireducible` (default) | On demand | Default for `def` |
| `irreducible` | Never (without `unfold`) | Sealed APIs |

**Default**: `def` creates semireducible. Use `abbrev` for reducible.

**Avoid `noncomputable`** unless necessary. It does not propagate upward.

**Avoid `nonrec`** when a namespace conflict exists — prefer `_root_.` notation.

## Whitespace

- **No `;` in tactic sequences** except for short single-line proofs
- Use `<|` (not `$`) for piping: `foo a |>.bar b`
- No space before `(`, no space after opening `(`

## Empty Lines

**No empty lines inside declarations** — linter enforces this.

**Use comments** to separate logical blocks instead of blank lines.

## Normal Forms

Settle on one standard form (normal form) for equivalent statements:

- `s.Nonempty` over `∃ x, x ∈ s`
- `(a : Option α)` over `Some a`
- `hne : x ≠ ⊥` in assumptions (easier to check)
- `hlt : ⊥ < x` in conclusions (more powerful)

## Comments

| Delimiter | Use |
|----------|-----|
| `/-! -/` | Module section headers (auto-generated docs) |
| `/- -/` | Technical comments, TODOs, proof notes |
| `--` | Short inline comments |

## Deprecation

```lean
@[deprecated "use Y instead" (since := "YYYY-MM-DD")]
alias X := Y
```

**6 months**: deprecated declarations can be deleted after 6 months.

**`to_additive` deprecations**: tag both additive and multiplicative versions:
```lean
@[deprecated (since := "YYYY-MM-DD")] alias AddGroup_foo := AddGroup_bar
@[to_additive existing, deprecated (since := "YYYY-MM-DD")] alias Group_foo := Group_bar
```

## Performance

Comment `!bench` on a PR to trigger benchmarking.

Authors should benchmark significant changes: new classes, instances, simp lemmas, imports, or definitions.

## Error Messages

In linters and metaprogrammes, format printed data as:
```lean
m!"{foo} must have type {bar}"
```
or indented multi-line:
```
Could not find model with corners for domain
  src
nor codomain
  tgt
```
