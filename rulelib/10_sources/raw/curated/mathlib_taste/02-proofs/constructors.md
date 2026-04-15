# Constructors and `rfl` Signals

## Use `aesop` as Structure Instance Field Values

When structure fields can be proven automatically by `aesop`, provide `aesop` as the field value rather than writing out explicit proofs.

**Do:**
```lean
class Matrix.IsCoxeter (M : Matrix B B ℕ) : Prop where
  symmetric : M.IsSymm := by aesop
  diagonal : ∀ i : B, M i i = 1 := by aesop
  off_diagonal : ∀ i j : B, i ≠ j → 2 ≤ M i j := by aesop
```

**Rationale:** `aesop` can automatically derive simple proof obligations, keeping structure definitions concise without losing readability.

**Reference (PR 8223, joelriou):**
> "Doing so, if the definitions are set up correctly, we do not need to provide any proof as lean will automatically try `aesop`."

## Use `where` Block for Multi-Arg Structure Constructors

When constructing a structure with multiple fields, prefer the `where` block syntax over anonymous `⟨...⟩` constructor syntax.

**Do:**
```lean
lemma bijective_rootsOfUnityAddChar : Bijective (ZMod.rootsOfUnityAddChar n) where
  left _ _ := by simp [ZMod.rootsOfUnityAddChar, ZMod.injective_toCircle.eq_iff]
  right := ...
```

**Don't:** `where` → anonymous `:= ⟨...⟩` when there are multiple fields

The `where` syntax names fields (`left`, `right`) making the proof self-documenting.

## `rfl` Mid-Proof Signals a Missing `simp` Lemma

When `rfl` appears as a **mid-proof step** (not the final step), treat it as a signal that a `simp` lemma is missing.

**Do:** Replace the mid-proof `rfl` with a call to a new simp lemma, then delete the `rfl`
**Why:** This shortens downstream proofs and grows the API

## Keep `use` Syntax Ergonomic

`use` should accept witness lists without extra brackets. Do not add syntax that requires explicit tuple construction.

**Do:** `use a, b` (committing to the ergonomic syntax)
**Don't:** Break the bracket-free ergonomics of `use`

## `where` Over `have` for Auxiliary Definitions

When introducing an auxiliary definition within a proof, prefer `where` syntax over `have` for the auxiliary definition.

**Do:** Use `where` block for auxiliary definitions
**Don't:** Use `have : type := ...` when `where` is cleaner and more idiomatic

**Reference (PR 6318, eric-wieser):**
> "Using `where` is definitely nicer" for auxiliary definitions.

**Rationale:** `where` keeps the auxiliary definition visually adjacent to the main definition and names fields/properties explicitly, making the proof more self-documenting.

## Add `@[symm]` on Symmetric Relation Theorems

When a relation theorem exists with symmetric form (e.g., `IsFormalAdjoint`, `Disjoint`, `InvOn`, `Monovary`), adding `@[symm]` makes it usable in proof search.

**Do:** Add `@[symm]` to theorems like `IsFormalAdjoint.symm`, `Disjoint.symm`, `InvOn.symm`, `Monovary.symm`
**Don't:** Add `@[symm]` to theorems that don't state a genuine symmetric relation

**Reference (PR 6708, eric-wieser):**
> "Added `@[symm]` to the symmetric theorems."

## Add `@[refl]` and `@[trans]` on Reflexive/Transitive Relation Theorems

When a relation is reflexive or transitive, add the corresponding attribute so proof search can use it automatically.

**Do:** Add `@[refl]` on reflexive relation theorems and `@[trans]` on transitive ones
**Don't:** Add these attributes on lemmas that merely happen to be symmetric

**Reference (PR 6708):**
> "Also add a couple of refl and trans attributes."

## Use `.` Placeholder in Instance Proofs

When writing a structure instance proof, use dot notation (`.`) for fields when the expected type is clear from context, avoiding the need to name variables explicitly.

**Do:**
```lean
instance : SomeClass M where
  field1 := by exact h1
  field2 := .
```
**Don't:** Name variables that can be inferred or are only used once when `.` suffices

**Reference (PR 6752, eric-wieser):**
> "Using `:=` instead of `where` ... is nicer since you don't repeat `M`."
> "The `.` is a useful trick to know for instance proofs."

## Use `variable {B}` When Type Is Inferrable from Context

When a type parameter can be inferred automatically in a definition, use implicit `{B}` rather than explicit `(B)`.

**Do:** `variable {B : Type*}` in definitions where the type is inferred from context
**Don't:** `variable (B : Type*)` when the type must be specified explicitly

**Rationale:** Implicit variables reduce verbosity and signal to readers that the type need not be specified explicitly.

**Reference (PR 8223, joelriou):**
> "The type `B` can be inferred automatically in the definition of `IsCoxeter`."

## Use `variable` at Top of Section to Simplify Later Proofs

Placing `variable` declarations at the top of a section can simplify subsequent proof statements by avoiding repetition of common variables.

**Do:** Use `variable {R : Type*}` at the top of a section when all or most theorems in the section share the same variable
**Rationale:** Reduces boilerplate in individual theorem statements; Lean infers the variable from context

**Reference (PR 7644, ocfnash):**
> "I prefer... we have `m₁ : M₂` in the second goal." — after using `variable` declarations at the top

## `nonrec` May Be Needed After `variable` Declarations

When `variable` is used to declare variables at the top of a section, subsequent definitions may need `nonrec` to avoid errors caused by the variable affecting how Lean resolves recursive calls.

**Do:** Add `nonrec` to a definition when `variable` declarations above cause recursion errors
**Background:** `variable` declarations introduce implicit binders that can affect how Lean's kernel resolves definitions. When the variable creates an unexpected recursion pattern, `nonrec` tells Lean the definition body doesn't reference itself through the variable.

**Reference (PR 7644, eric-wieser):**
> "Weirdly, after lifting things to `variable`, I now have to use `nonrec` here to avoid an error later on!"

## `with` Syntax Is Acceptable for Structure Instance Combination

When combining structure instances (e.g., `CompleteLattice` + `PartialOrder`), the `with` syntax is acceptable when needed to avoid duplicating field definitions.

**Do:** `instance : CompleteLattice (LieSubmodule R L M) := { coeSubmodule_injective.completeLattice toSubmodule ... with toPartialOrder := SetLike.instPartialOrder }`
**Rationale:** Avoids repeating all the `CompleteLattice` fields when only the `PartialOrder` instance needs to be specified differently

**Reference (PR 7608, eric-wieser):**
> "I think using `with` here is fine; you've already addressed the main concern with `with` by using `toPartialOrder := SetLike.instPartialOrder` instead of putting `SetLike.instPartialOrder` in the `with` too."

## `ofHorn` and `mk` Constructor Pattern in Category Theory

Category theory structures using generators-and-relations style (e.g., limits) should use `ofHorn` for the horn specification and `mk` for the constructor.

**Pattern:**
```lean
-- Horn condition specification
def ofHorn {J : Type*} [Category J] (K : J ⥤ C) (h : ∀ j, K.obj j ⟶ c) : Horn := ...

-- Constructor
@[simps!]
def mk {J : Type*} [Category J] (K : J ⥤ C) (f : ∀ j, K.obj j ⟶ c) (w : ...) : ...
```

**Rule:** `ofHorn` specifies what data defines the horn; `mk` constructs the full limit cone. Add docstrings to constructors explicitly noting what they construct. Use `@[simps!]` on `mk` (not `@[simps]`) to preserve definitional equality.

**Reference (PR 8013, joelriou):** `ofHorn` and `mk` constructor pattern for reflexive (co)equalizers

## `protected` on Definitions Coinciding with Structure Projections

When a `def` inside a namespace shares a name with a structure projection, make it `protected` to prevent shadowing in `#print` output.

**Do:** `protected def Matroid.ofBase`
**Avoid:** Unprotected `def Matroid.ofBase` which shadows the structure projection

**Reference (PR 8071, kmill):** "One minor drive-by suggestion: this could be a `protected def`."

## Anonymous `⟨⟩` Constructor for Canonical Structures

When constructing a canonical structure (like `IntermediateField`, `Subalgebra`) where all fields are inferable from the given data, prefer the anonymous constructor `⟨ ... ⟩` over explicit field notation.

**Do:** `⟨S, h⟩` — Lean infers all structure fields from `S` and `h`
**Avoid:** Spelling out all fields explicitly when they're all determined by the given data

**Rationale:** The anonymous constructor reduces verbosity and makes structure construction more maintainable. When the fields are truly canonical (all determined by the given data), spelling them out is unnecessary.

**Reference (PR 8117, alreadydone):** "I think no one would object if you use the anonymous constructor ⟨ ⟩ here :)"

## `@[reassoc, simp]` Over `@[reassoc (attr := simp)]`

When a composition lemma should be both `reassoc`-able and a `simp` lemma, the standard form is `@[reassoc, simp]` (two separate attributes), not `@[reassoc (attr := simp)]`.

**Do:** `@[reassoc, simp] lemma naturality₂ ...`
**Avoid:** `@[reassoc (attr := simp)]` — the linter may complain about the combined form

**Rationale:** The separate attributes are more readable and the standard form in mathlib4.

**Reference (PR 8118, Shamrock-Frost):**
> "Using `@[reassoc, simp]` over `@[reassoc (attr := simp)]` is intentional, the linter complains about the latter"

**Also:** `@[simp, reassoc]` is equivalent — use whichever matches the surrounding code.

## `Iso.refl _` Over `Iso.refl ?_`

When constructing a reflexion isomorphism, prefer `Iso.refl _` with implicit underscore over an explicit metavariable placeholder.

**Do:** `Iso.refl _` — the underscore resolves to the expected type
**Avoid:** `Iso.refl ?_` — explicit placeholder is unnecessary

**Rationale:** Implicit `_` is cleaner and suffices when the expected type is known.

**Reference (PR 8137, joelriou):**
> "it is advisable to use `Iso.refl _` if this is possible"

## `:= by` Over `by exact` in Structure Instances

Lean 4 mathlib style prefers `:= by` with subgoals for structure instance definitions over `by exact` with a single proof expression.

**Use:**
```lean
instance : Monoid (M ∗ N) where
  one := by exact one
  mul x y := by exact (mul x y)
```
or using focusing dots for subgoals.

**Avoid:** `instance : Monoid (M ∗ N) := by exact proof_expr` — the `exact` keyword is unnecessary when subgoals can express the same proof

**Reference (PR 8397, grunweg):**
> "IIUC, mathlib4 style is to do `have : (val : Rˣ → R) ∘ (fun x : Rˣ => x⁻¹) = Ring.inverse ∘ val := by ...` (i.e. use `:= by` and not a subgoal)"

## Use `desc`, `fac`, `uniq` API for IsColimit Instead of Manual Construction

When constructing a colimit (or regular epi) structure via `IsColimit`, prefer the `desc`, `fac`, `uniq` API from `Cofork`/`IsColimit` over manually constructing the structure fields.

**Do:** Use `Cofork.IsColimit.desc isColimit _ (h _ _ w)` and `Cofork.IsColimit.π_desc'` etc.
**Don't:** Manually fill in the `desc`, `fac`, `uniq` fields with ad-hoc constructions

**Rationale:** The `IsColimit` API (`desc`, `fac`, `uniq`) is the standard interface for working with colimit cocones. Using it makes the proof more idiomatic and leverages existing simp lemmas.

**Reference (PR 8426, joelriou):**
> "I think we should use `desc`, `fac`, `uniq` from the `Cofork` structure, and not the ad-hoc construction."

## Use Focusing Dots for Subgoals

When a structure instance or proof has multiple subgoals, use focusing dots (`·`) for each subgoal.

**Use:** `· exact h₁` / `· exact h₂` — focusing dots mark each subgoal clearly
**Avoid:** Multiple subgoals without focusing dots — hard to read in long proofs

**Reference (PR 8397, grunweg):**
> "Please also use a focusing dot for the second subgoal, per the style guide."

## `have` Over `let` for One-Line Proof Bodies

When introducing a local proof expression inline, prefer `have` over `let`.

**Use:** `have h := proof` — for proof bodies
**Avoid:** `let h := proof` — `let` is for value definitions; `have` is for proof terms

**Rationale:** `have` is the idiomatic way to introduce a proof expression in Lean 4. `let` is for value-level definitions that may be computationally relevant.

**Reference (PR 8397, grunweg):**
> Related to the `:= by` over `by exact` pattern in structure instances

## `rintro ⟨_⟩ ⟨_⟩` as Alternative to `obtain`

For simple destructuring, `rintro` with anonymous constructor pattern can be cleaner than `obtain`.

**Do:** `rintro ⟨_⟩ ⟨_⟩` for two-level anonymous destruction
**Don't:** `obtain ⟨_⟩ ⟨_⟩` — `rintro` is preferred for clean destructuring

**Reference (PR 9436, alreadydone):**
> "`rintro ⟨_⟩ ⟨_⟩`" (reviewer suggestion).

## Use `simpa` Not Non-Terminal `simp`

When a `simp` call is immediately followed by another tactic, prefer `simpa using`.

**Do:** `simpa [h1, h2] using h3` — terminal simp
**Don't:** `simp [h1] at h; tactic; exact h3` — non-terminal simp

**Reference (PR 9490, Vierkantor):**

## `linarith` Preference for Equality Proofs

For equality proofs, `linarith` avoids definitional equality issues.

**Do:** `linarith` for arithmetic equality proofs
**Don't:** `rw`/`simp` when `linarith` can close the goal faster

**Reference (PR 9490, Vierkantor):**
> "`linarith` avoids the tricky definitional equality."

## `OrderDual` Proof Golf

`OrderDual` can be used for proof golf by leveraging dual structures.

**Reference (PR 9472, jcommelin, ADedecker):**

## `omega` over `linarith` for Performance + Style

Prefer `omega` over `linarith` for arithmetic goals — faster and cleaner.

**Reference (PR 9589, alexjbest):**

## `pullbackIsoPullback` Explicit Isomorphism Pattern

When a structure has both explicit construction and abstract limit, add explicit isomorphism lemmas between them.

**Do:** `pullbackIsoPullback` + lemmas `pullback_fst_eq`, `pullback_snd_eq`
**Don't:** Leave implicit coercion between explicit and abstract constructions

**Reference (PRs 9521, 9526, 9528):**

## `alias name := existingTheorem` for Forwarding Names

Use `alias` to forward names to existing theorems, avoiding duplication.

**Reference (PR 9552):**

## Private Helper Abbreviations

In complex constructions, use `private lemma _name`, `abbrev evalNum`, `abbrev evalDen` to structure complex proofs.

**Reference (PR 9661):**
> `_mem_pbo`, `_mem_V`, `evalNum`, `evalDen` pattern in Proj sheaf isomorphism

## `constructor <;> intro hz` Pattern

In `intro` patterns, `constructor <;> intro hz` can work for multi-goal splits.

**Reference (PR 9601, riccardobrasca):**
> "It seems to work, so why not."

## `let`/`have` over Anonymous `I` Binders

Prefer `let`/`have` over anonymous implicit binders (`I`) for readability in proof blocks.

**Reference (PR 9709, 9714, ADedecker):**
> "could you turn them to regular `let`s and `have`s?"

## Double-Deprecation Avoidance

When deprecating a renamed lemma, ensure the alias goes old→new, not creating a chain of deprecations.

**Reference (PR 9755):**
> Avoid double-deprecation chains

## `InfHom`/`SupHom` as Canonical Distributivity Proof Vehicle

For distributivity lemmas, construct an explicit `InfHom`/`SupHom` and use `map_finset_inf'` rather than manual case analysis.

**Reference (PR 9833):**

## Structure Inheritance Must Preserve All Fields

Throwing away `zpow`/`div` fields from `groupWithZero` creates instance diamonds. All structure fields must be carried through.

**Reference (PR 9855, eric-wieser):**

## Structure Inheritance: More Complete Parent First

When inheriting from structure parents, put the more complete parent first for better eta reduction.

**Reference (PR 9927, mattrobball):**

## Large Refactors Should Be Two Phases

Large refactors should be split: (1) add preferred parents, (2) use spread style.

**Reference (PR 9927):**

## `Fin.succAbove`/`Fin.predAbove` as Standard Pattern

`Fin.succAbove` and `Fin.predAbove` are the standard pattern for face map indexing.

**Reference (PR 9938):**

## `OfNat` Dual-Lemma + `no_index`

For any `natCast_X` lemma, also add `ofNat_X [n.AtLeastTwo]` with `no_index` so `simp` fires on literal numerals.

**Reference (PR 10030):**

## `@[coe, simps]` on Coercions

New coercions should get both `@[coe]` and `@[simps]` attributes to generate projection simp lemmas.

**Reference (PR 10034):**

## `inferInstanceAs` over `by infer_instance`

Use `inferInstanceAs` over `by infer_instance` for explicitness.

**Reference (PR 10028):**

## `_prime` Lemma for Generalization, Drop Original

When generalizing a lemma, use `_prime` suffix for the more general version and drop the original.

**Reference (PR 10074, urkud):**
> "remove `nullMeasurableSet_lt` as a separate lemma, since it will be a special case of `nullMeasurableSet_lt'`

## Expert Direct Constructor + `mk'` Convenience Constructor

Provide both direct constructor (for experts) and `mk'` (for convenience).

**Reference (PR 10079, j-loreaux+adamtopaz):**
> "The direct constructor is what experts will use, and `mk'` is for convenience"

## `DFunLike.congr_fun` for Extracting lemmas from Structure Fields

Use `DFunLike.congr_fun` to extract readable leq lemmas from `compr₂` fields.

**Reference (PR 10079, j-loreaux):**

## `@[reassoc, simp]` Dual Attribute on Whisker Lemmas

Add both `@[reassoc]` and `@[simp]` on whisker lemmas that should both reorder and simplify.

**Reference (PR 10061, 10076, adamtopaz):**

## `@[simps! ... custom projections]` for Custom Field Projections

Use `@[simps! field1 field2 ...]` to explicitly list which fields to project when default projection isn't desired.

**Reference (PR 10076):**

## `#find_home!`-Guided Instance Placement

Use `#find_home!` to find the correct location for instance placement.

**Reference (PR 10172):**

## Prove-in-Terms-of Not Copy-Paste for Deprecated Structures

When replacing a deprecated structure with a new definition, reprove old-API results in terms of the new API rather than duplicating proofs.

**Reference (PR 10238, eric-wieser):**
> "Can you prove one using the other, rather than copy-pasting the file?"

## `rfl`-Only for dsimp Eligibility

Only `rfl` survives `dsimp`; prefer `rfl` over semantically equivalent lemmas when the goal is dsimp-eligibility.

**Reference (PR 10238, eric-wieser):**

## Copyright Attribution for Copy-Pasted Files

When creating a new file by adapting another, update copyright and author fields to reflect original authorship.

**Reference (PR 10238, eric-wieser):**

## `abbrev` for Derived Defs

When a definition = `charpoly mvPolynomialX` with rename, use `abbrev`.

**Reference (PR 10343, eric-wieser):**

## `@[ext]` on ClosureOperator

Make `ext'` the default extensionality lemma using `@[ext]` on ClosureOperator.

**Reference (PR 10343):**

## `Heyting.Regular` for Bundled Algebraic Substructures

Use `RegularOpens X := Heyting.Regular (Opens X)` to inherit boolean algebra structure automatically.

**Reference (PR 10332):**

## `abbrev classOf`

Use `abbrev` for lightweight notation rather than `def`.

**Reference (PR 10343):**

## Priority Tuning for `Zero`/`One` Instance Resolution

Tune priority for `Zero`/`One` instance resolution directions.

**Reference (PR 10343):**
