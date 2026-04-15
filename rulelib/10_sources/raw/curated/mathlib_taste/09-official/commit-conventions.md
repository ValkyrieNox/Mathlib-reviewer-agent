# Commit Conventions

> Source: [Lean Community Commit Conventions](https://leanprover-community.github.io/contribute/commit.html)

## Pull Request Title Format

```
<type>(<optional-scope>): <subject>
```

**Examples**:
```
feat(Algebra/Group): add commutator lemmas
fix(Data/Nat): fix off-by-one in factorial
docs(Topology): improve module docstrings
```

## Type Tags

| Tag | Use for |
|-----|---------|
| `feat` | New features |
| `fix` | Bug fixes |
| `docs` | Documentation changes |
| `style` | Formatting, missing semicolons, whitespace |
| `refactor` | Code restructuring (no semantic change) |
| `test` | Adding or modifying tests |
| `chore` | Maintenance (build, tooling) |
| `perf` | Performance improvements |
| `ci` | GitHub workflows, automation |

## Scope

`optional-scope` is the module or directory name. Omit `Mathlib/` prefix.

**Good scopes**: `Data/Nat/Basic`, `Algebra/Group/Defs`, `Topology/Constructions`

## Subject Rules

- Use **imperative present tense**: "add", "fix", "remove"
- Do **not** capitalize first letter
- Do **not** end with a period

## Body Rules

- Use imperative present tense
- Explain **motivation** and contrast with previous behavior
- Explain **why**, not just **what**

## Footer Rules

### Breaking Changes

```
Breaking changes: describe the change, justification, and migration notes
```

### Referencing Issues

```
Closes #123
Closes #456, #789
```

## Examples

### Feature (no scope needed)

```
feat: have library search use the whole range for replacement
```

### Bug fix

```
fix(Data/Nat/Basic): correct factorial definition for n = 0

The previous definition returned 1 for all inputs.
Now correctly returns 1 only for n = 0, and n! = n * (n-1)! for n > 0.
```

### Breaking Change

```
refactor(Algebra/Group): remove deprecated `Group.comm_group`

Breaking changes: `Group.comm_group` has been removed.
Migration: use `CommGroup` instead.
Closes #1234
```

## Commit Message Format (Full)

```
type(scope?): subject

body

footer
```

```
feat(Data/List): add reverse_append lemma

Prove that `reverse (xs ++ ys) = reverse ys ++ reverse xs`.
This is useful for list manipulation and will simplify several proofs.

Closes #567
```

## PR Description Conventions

Same format as commit messages applies to PR descriptions.

## Dependencies

If PR depends on others, list in footer:
```
- [ ] depends on: #XXXX
```

## Co-Authors

```
Co-authored-by: Author Name <email@example.com>
```
