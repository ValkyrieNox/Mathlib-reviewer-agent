# Naming Conventions

> Source: [Lean Community Naming Conventions](https://leanprover-community.github.io/contribute/naming.html)

## File Names

- UpperCamelCase: `AlgebraicGeometry/Scheme.lean`
- LowerCamelCase for files containing `def` or `theorem`: `GroupAction/Subobject.lean`
- Rare exceptions permitted

## Capitalization

| Category | Convention | Example |
|----------|------------|---------|
| Props (predicates, Type*) | `snake_case` | `Set.Subsingleton` |
| Types / Sort | UpperCamelCase | `Set.Union`, `QuotientGroup` |
| Functions returning Props | `snake_case` | `Set.Infinite` |
| Functions returning Types | UpperCamelCase | `QuotientGroup.lift` |

## Lemma Naming Rules

### 1. Naming Variables
Names should describe what the lemma states, not how it is proved.

- Include key variable names from the statement
- Use the same variable ordering as the statement

### 2. Drop Implicits in Names
Don't include implicit variables (`α`, `β`, `γ`) in lemma names.

### 3. Use Descriptive Verbs
Prefer action verbs: `exists`, `forall`, `map`, `lift`, `induce`

### 4. Order of Variables
Put the most important variable first. For a lemma `∀ i, ∃ j, P i j`:
→ `exists_j_of_forall_i` not `forall_i_exists_j`

### 5. Variable Names
Use distinct variable names for distinct variables:
→ `mem_map` not `mem_map_of_mem`

### 6. Dots for Namespaces
Use dots to indicate namespace hierarchy:
→ `Group.inverse_injective` not `inverse_injective_group`

### 7. Symmetric Lemmas
Use consistent patterns for symmetric lemmas:
→ `iff_and`, `and_comm`, `and_assoc`

## Spelling

- **American English** only
- **No unicode math symbols** in lemma names (λ, ∀, →, ×, etc.)
- Mathematical symbols accepted: `∃`, `⊓`, `∘`, `ₓ`, `⊤`, `⊥`, `↥`, etc.

## Symbol Naming by Category

### Logic
```
implies    : P → Q
and_rel   : P ∧ Q
or_rel    : P ∨ Q
not       : ¬P
forall    : ∀ x, P x
exists    : ∃ x, P x
eq        : a = b
ne        : a ≠ b
iff       : P ↔ Q
true      : ⊤
false     : ⊥
```
For bundled relation types: name the relation directly, e.g., `LE.le`, `LT.lt`, `GE.ge`

### Set
```
mem       : a ∈ s
subset    : s ⊆ t
ssubset   : s ⊂ t
union     : s ∪ t
inter     : s ∩ t
disjoint  : Disjoint s t
injective : Injective f
surjective : Surjective f
bijective : Bijective f
```
For image/preimage: `image`, `preimage`, `range`, `restrict`

### Algebra
```
mul       : a * b
add       : a + b
neg       : -a
inv       : a⁻¹
smul      : r • x
dot       : v • w
```
Group/ring/field: use standard notation (`mul`, `add`, `neg`, `inv`)

### Lattices
```
inf       : a ⊓ b
sup       : a ⊔ b
top       : ⊤
bot       : ⊥
```
For order structures: `le`, `lt`, `ge`, `gt`

## Dots in Names

- Use dot notation for names under a namespace: `Group.mul_assoc`
- Auto-generated names from `@[ext]` use dots
- When extending structures: `Foo.bar`, `Foo.baz`

## Variable Conventions

| Symbol | Meaning |
|--------|---------|
| `u, v, w` | Universe levels |
| `α, β, γ` | Generic types |
| `a, b, c` | Elements / propositions |
| `x, y, z` | Elements of a generic type |
| `h, h₁` | Hypotheses |
| `p, q, r` | Predicates and relations |
| `s, t` | Lists / sets |
| `m, n, k` | Natural numbers |
| `G, H` | Groups |
| `R` | Rings |
| `K, 𝕜` | Fields |
| `E, V` | Vector spaces |
| `μ, ν` | Measures |
| `f, g, h` | Functions |

## Theorem Name Patterns

### Structural Lemmas
```
ext           — extensionality
def           — definitional equality
val           — projection
mk            — constructor
map           — functorial map
map_comp      — composition
map_id        — identity
```
### Equality Lemmas
```
eq_comm       — symmetric equality
eq_of_eq     — transitive equality
ne_of_eq     — from equality derive inequality
```
### Relation Lemmas
```
le_of_lt      — from < derive ≤
lt_of_le     — from ≤ derive <
```
