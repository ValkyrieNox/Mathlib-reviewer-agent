# Naming Conventions — Identifiers

## Multi-Word Identifiers: Category Determines Case

Use `snake_case` for Props and predicates (functions returning `Prop`).
Use `UpperCamelCase` for Types and functions returning `Type`.

**Do:** `Set.Subsingleton`, `Set.Infinite` (Props)
**Do:** `QuotientGroup.lift`, `Set.Union` (Types)
**Don't:** Apply snake_case to Type-returning definitions indiscriminately.

Underscores are legal in Lean definition/theorem names — do not avoid them.

## `×` Is `Prod` Not `Mul` in Names

The product type `×` is named `Prod` in Lean. Lemma names involving product types should use `Prod` (or the unicode `×` for infix), not `Mul`.

**Do:** `Prod.mk_inj`, `prodOpEquiv`, lemma parameters `×`
**Avoid:** `Mul.mk_inj`, `tensorHom` (use `tensor_hom`)

**Rationale:** `×` denotes the categorical product, which is the cartesian product (`Prod`), not the multiplicative structure (`Mul`). Using `Prod` keeps naming consistent with the mathematical structure.

**Reference (PR 8117, alreadydone):**
> "Please rename this: × is called `Prod`, not `Mul`."

## Rename `tensorHom` to `tensor_hom` in Category Theory

When porting or writing category theory code, rename `tensorHom` to `tensor_hom` (snake_case). `tensorHom` is a Lean 3 remnant; Lean 4 uses snake_case.

**Do:** `tensor_hom`
**Avoid:** `tensorHom` — Lean 3 style

**Reference (PR 8191, yuma-mizuno):**
> "I also renamed `tensorHom` to `tensor_hom` (probably a remnant from porting)."

## Acronym Token Normalization

When a compound identifier starts with an acronym, lowercase the acronym as a single token.

**Do:** `enatCard`
**Don't:** `ENatCard`, `ENat_card`

## Tactic Names: snake_case; Helper Definitions: camelCase

Tactic and command surface syntax uses `snake_case`.
Definitions and helper functions use `camelCase`.

**Do:** `simp_all`, `clear_`, `with_options`
**Don't:** `simpAll`, `clearAll`

## Monadic Analogue Names Use `M` Suffix

For monadic analogues of existing operations, use an `M` suffix (Lean 4 style), not an `m` prefix.

**Do:** `mapM`, `zipWithM`, `joinM`
**Don't:** `mmap`, `mzip_with`, `mjoin` in new API names

## Lean 4 Monad Operation Names Use `pure`

When porting Lean 3 code, use Lean 4 monad-operation terminology.

**Do:** Rename monad-operation uses to `pure` in new declarations and docs.
**Don't:** Introduce new monad-operation APIs centered on `return`.

## Cast Type Classes Use Lean 4 Noun Form

For cast-related type classes, use Lean 4 class names without a `Has` prefix.

**Do:** `RatCast`, `NatCast`, `IntCast`
**Don't:** Introduce or keep new `HasRatCast`-style names

## Keep `Has` Prefix for Non-Typeclass Predicate APIs

Use `Has` prefixes for Prop-valued predicate definitions that are not typeclasses.

**Do:** `HasOrthogonalRows`, `HasOrthogonalCols`
**Don't:** Drop the prefix to names like `OrthogonalRows` when the declaration is not a typeclass

## Capitalize Tokens Only for Types and Namespaces

In theorem and lemma names, keep concept tokens lowercase unless the token is a type or namespace name.

## `inclusion` for Subalgebra/Submodule Embeddings

When defining the embedding map from a subalgebra (or submodule) to its parent, use the name `inclusion` (not `ofLe`).

**Canonical examples in mathlib:** `Set.inclusion`, `Subring.inclusion`, `Subalgebra.inclusion`, `Subfield.inclusion`, `Submodule.inclusion`

**Do:** `Submodule.inclusion`, `Subalgebra.inclusion`
**Don't:** `Submodule.ofLe` (this name already exists with different meaning — it creates a linear map from a submodule inequality)

**Rationale:** `inclusion` is the established convention across `Set`, `Subring`, `Subalgebra`, `Subfield`. It is consistent and self-documenting: an inclusion map literally includes one algebraic subobject into another.

**Reference (PR 8434, PR 8470, jcommelin):**
> "The doc says: `This is the non-unital subalgebra version of Submodule.ofLe, or Subring.inclusion`"
> "I think we should rename `Submodule.ofLe` to `Submodule.inclusion`... I've seen that name for these kinds of maps. Let me look at how Set, Subring, Subalgebra and Subfield handle this."

## `.{v, v'}` for Explicit Universe Parameters

When a definition needs multiple universe levels explicitly written, prefer the `.{v, v'}` shorthand over the verbose `Type u` form.

**Do:** `.{v, v', v''}` — concise, consistent with mathlib4 style
**Don't:** `Type v` written out multiple times

**Rationale:** The `.{...}` dot notation for universes is the established mathlib4 convention. It is shorter and easier to read when multiple universe levels are in scope.

**Reference (PR 8453, jcommelin):**
> "I think it would be better to use `.{v, v', v''}` instead of writing `Type v` etc."

## Do Not Expand Mathematical Abbreviations in Definitions

When defining a concept with a standard abbreviation (e.g., `primitiveCharacter` for "primitive Dirichlet character"), do not expand the abbreviation in the definition name.

**Do:** `def primitiveCharacter` — the abbreviation is standard in number theory
**Don't:** `def primitiveDirichletCharacter` — over-expansion is verbose and non-standard

**Rationale:** Number theorists use abbreviations like `primitiveCharacter` as the canonical name. Over-expanding makes the API less usable and diverges from mathematical convention.

**Reference (PR 8440, jcommelin):**
> "I think we can drop this: `even, odd` and `reduction` are the names used in the rest of the file."

**Do:** `transpose_hasOrthogonalRows_iff_hasOrthogonalCols`
**Don't:** Use forms like `transpose_OrthogonalRows_iff_OrthogonalCols`

## Distinct Names for Distinct Commands

If two commands differ by only one character, rename one to avoid user confusion.

**Do:** `on_goal` and `on_goals` (only if both genuinely exist with different arities)
**Don't:** Two commands named `foo` and `fooo`

## Category Wrapper Names Must Disambiguate from Structure Names

When a bundled category wraps an existing structure, make the category name visibly distinct.

**Do:** Use a suffix such as `Cat` for bundled category names, for example `SemiNormedGroupCat`.
**Don't:** Introduce category names that are near-duplicates of existing structure names.

## Names Must Match Behavior

A command's name must accurately reflect its operational semantics. Misleading names must be renamed or documented.

**Do:** `move_to_front` if it moves the nth item to front
**Don't:** `swap` if it does not actually swap two items

## Established Algebra Names Are Preferred

Use canonical distributivity names over directional variants.

**Do:** `mul_add`, `add_mul`
**Don't:** `left_distrib`, `right_distrib`

## Match Existing Family Casing Conventions

When extending an established naming family, match the existing token casing pattern.

**Do:** Follow existing family forms such as `intervalOC` when that family uses endpoint-capitalization tokens.
**Don't:** Introduce mixed variants like `intervalOc` or ad hoc casing that diverges from the family.

## Section Labels Do Not Rename Established API Families

Section headers are organizational and do not define namespace or casing policy for declaration names.

**Do:** Keep established family names such as `Dfinsupp.mapRange.*` when the existing API already uses that token form.
**Don't:** Rename declarations to match a local section title such as `MapRange` when that section is not a namespace.

## Preserve Established All-Caps Acronym Families

When a namespace or type family is established with an all-caps acronym token, keep that token unchanged.

**Do:** Keep acronym families such as `FP` in names and module paths when extending that API.
**Don't:** Introduce mixed-case variants such as `Fp` in the same family.

## Keep Single-Letter Prefix + Acronym Tokens All-Caps

When an identifier combines a one-letter prefix with an acronym family token, preserve the all-caps token.

**Do:** Use names such as `RTendsto` and `PTendsto` in those families.
**Don't:** Introduce mixed-case forms such as `Rtendsto` or `Ptendsto`.

## Disambiguate Near-Duplicate Names

Declarations with the same purpose but different types/arity must use a disambiguating suffix (e.g., prime or type token).

**Do:** `f'`, `f₃`, `zipWith₁`, `zipWith₂`
**Don't:** Two overloads of `f` with no distinguishing mark

## Proof Identifiers: lowercase; Proposition Names: Capitalized

Proof helper names (functions used in proofs) are lowercase.
Proposition/theorem names follow capitalization conventions: `Injective`, `CommSemiring`, etc.

**Do:** `proof₁`, `combine_terms`
**Don't:** `Proof₁`, `Injective_proof`

## Avoid Abbreviations Unless Widespread

Do not introduce new abbreviations. Use full words.

**Do:** `LocalDecl`, `sublist`
**Don't:** `LDecl`, `subList` (unless already established)

## Do Not Expose Mathport Artifact Suffixes in New Names

Names like `_x` / `ₓ` are migration artifacts. Do not introduce them as new declaration names.

**Do:** Rename to idiomatic Lean names (and keep a `#align` when needed)
**Don't:** Publish new API declarations named `fooₓ` or `foo_x`

## Manually Shorten Verbose Auto-Generated Instance Names

Auto-generated instance names can become unreadable when type names repeat.

**Do:** Rename repetitive auto-generated instance names to concise stable names such as `WithZero.instCommMonoid`.
**Don't:** Keep names with duplicated type tokens such as `WithZero.instCommMonoidWithZeroWithZero` when a clear manual name is available.

## Terminology Must Be Technically Correct

Names must not imply a concept stronger than what the code actually implements.

**Do:** `Telescope` only for actual telescope sequences of binders
**Don't:** `Telescope` for a general list structure

## Naming Cleanup During Touched-PRs

When a PR already touches a declaration block, apply any pending naming cleanups in the same pass.

## Keep Temporary Workaround Labels Out of Stable Names

Implementation status belongs in docs and TODOs, not in long-lived declaration names.

**Do:** Use neutral declaration names and document temporary behavior with `TODO` notes.
**Don't:** Keep workaround adjectives in stable declaration names.

## Structure Field Casing Follows Field Kind

Case structure fields according to what they represent, not by a single mechanical rule.

**Do:** Use theorem-style naming for proposition-valued fields and definition-style naming for data/computational fields.
**Don't:** Force every field to one casing style regardless of whether it is a proposition or data field.

## Mixed Tokens in snake_case Use lowerCamel Structure Fragments

When a snake_case name includes a CamelCase structure token, write that token in lowerCamel form.

**Do:** `modEq_zero_iff_dvd`, `transGen_of_pred_of_ne`, `reflTransGen_of_pred_of_reflexive`
**Don't:** `ModEq_zero_iff_dvd`, `trans_gen_of_pred_of_ne`, `refl_trans_gen_of_pred_of_reflexive`

## Keep Established Mixed-Case API Tokens Inside snake_case Names

When an API family already uses mixed-case tokens, preserve those tokens in new declarations.

**Do:** `insertNth_apply_same`, `forall_iff_succAbove`, `isSome_find_iff`
**Don't:** Rewrite those family tokens into new variants such as `insert_nth`, `succ_above`, or `is_some`

## Audit Mechanical Renames for Semantic Drift

Bulk rename passes must be followed by statement-level checks.

**Do:** Verify renamed declarations still express the intended theorem and notation semantics.
**Don't:** Accept over-broad search-replace output without declaration-level validation.

## Recursor Hypothesis Names Must Match Constructor Semantics

When refactoring custom recursors and induction helpers, use branch names that match the actual constructor behavior.

**Do:** Use constructor-aligned names such as `empty` and `insert` when those are the semantics of the branch.
**Don't:** Keep mismatched or legacy branch names that hide the constructor meaning.

## Remove Legacy `restate_axiom` Prime Field Scaffolding

Lean 4 ports should use canonical unprimed structure-field names without duplicated compatibility scaffolding.

**Do:** Rename structure fields to canonical Lean 4 names and delete matching `restate_axiom`-based prime wrappers.
**Don't:** Keep prime-suffixed field names plus `restate_axiom` boilerplate once canonical fields exist.

## Proposition Tokens Stay Lowercase in Theorem Names

When naming lemmas about proposition-valued predicates, use lowercase predicate tokens in free theorem names.

**Do:** Use names like `finite_of_encard_le_coe` and `encard_lt_top_iff_finite`.
**Don't:** Introduce names like `Finite_of_encard_le_coe` when `Finite` is not the namespace head.

## Keep Sequence Accessor Family Tokens Consistent

**Do:** Keep theorem names and parameter names in one accessor family such as `get?` or `nth` within the same declaration.
**Don't:** Mix `get?` and `nth` tokens for the same concept inside one declaration surface.

## Preserve Type-Like Namespace Token Casing

**Do:** Keep namespace tokens type-cased when declarations live in a type-like namespace, such as `WeakDual.CharacterSpace.*`.
**Don't:** Downcase type-like namespace tokens to match term-level constants such as `characterSpace`.

## Structure Projection Names Use lowerCamel

Projection names that are part of public APIs should follow Lean lowerCamel casing.

**Do:** Use lowerCamel projection names such as `set`, `set_mem`, and `finiteAtNhds`.
**Don't:** Keep upper-case projection names such as `Set` in stable declaration surfaces.

## Capital `I` for Imaginary Unit Constant

Names of constants like the imaginary unit should use capital `I`, not lowercase `i`.

**Do:** `I`, `Complex.I`
**Don't:** `i`, `Complex.i`

**Reason:** The imaginary unit is universally denoted `I` in mathematics. PR 2718.

## Rename `star_trivial` to `star_eq_self`

The lemma `star_trivial` expresses that the star operation equals the identity on a certain type; the name should reflect this.

**Do:** `star_eq_self`
**Don't:** `star_trivial`

**Reason:** `star_eq_self` more clearly conveys the statement semantics. PR 2718.

## Use `ₑ` Subscript to Mark Equivariant

In notation types for equivariant maps, use `ₑ` (subscript e) to denote "equivariant with respect to φ".

**Do:** `X →ₑ[φ] Y` for the type of maps equivariant with respect to φ
**Don't:** Use non-subscript notation that doesn't signal equivariance

**Example:** `MulActionHom` uses notation `X →ₑ[φ] Y` where φ is the scalar action map.

**Reason:** The `ₑ` subscript signals the semantic intent (equivariance) at a glance. PR 6057.

## `map_smul` Reserved for True Preserving Case; Use `map_smul'` for Semilinear/Equivariant

When defining a morphism class that involves scalar multiplication, reserve `map_smul` for the "true" case where the scalar action is preserved identically.

**Do:** Use `map_smul'` (or another name) for the semilinear/equivariant variant where `f (c • x) = (φ c) • f x`
**Don't:** Override the canonical `map_smul` name for the equivariant case

**Reason:** `map_smul` is the canonical lemma name for the "true" scalar multiplication preservation case. PR 6057.

## camelCase for Definition Names; No Underscores in User-Facing Def Names

Definition names should use camelCase without underscores when they are user-facing public API names.

**Do:** `finrankEquivEigsConjTransposeMulSelf` (camelCase, no underscores)
**Don't:** `finRankEquivEigsConjTransposeMulSelf` with mixed casing, or names with underscores

**Reason:** Underscores in def names are harder to read and inconsistent with Lean conventions. PR 6042.

## Keep Abbreviation Tokens Lowercase in snake_case Names

**Do:** `aemeasurable_withDensity_ennreal_iff`, `ae_withDensity_iff_ae_restrict`
**Don't:** `aEMeasurable_withDensity_eNNReal_iff` or mixed-case abbreviation tokens inside snake_case names

## Group-Lowercase for Abbreviation-Function Names

When a name starts with an abbreviation that includes a lowercase component followed by a capitalized mathematical term, lowercase the abbreviation as a group.

**Do:** `aeMeasurable` (from `Aemeasurable`), `Continuous.ennreal_mul` (from `Continuous.ENNReal.mul`)
**Don't:** `aemeasurable` (too lowercase), `Continuous.Ennreal.mul` (uppercase group)

**Reference:** PR 4214 — "We generally uncapitalize names as a group."

## Category Names Use `Cat` Suffix

Bundled category wrappers use `Cat` suffix.

**Do:** `ModuleCat`, `AlgebraCat`, `SemiRingCat`
**Don't:** `Module`, `Algebra` (when referring to the category, not the underlying structure)

**Reference:** PR 4224 — `ModuleCat` for the module category in Mathlib4.

## Structure Fields: Docstring Capitalization Convention

Definition docstrings start with uppercase. Structure field docstrings may start with lowercase.

**Do:** Definition docstrings: "Calculates the determinant..." Field docstrings: "the carrier of the subobject"
**Don't:** Force lowercase on definition docstrings, or uppercase on field docstrings

**Reference:** PR 4020, PR 4388 — "I notice that some of your docstrings start with a lowercase letter, others with uppercase. I think I prefer that all docstrings start with an uppercase letter." — but structure field docstrings may keep lowercase.

## Named Instances: `inst` Prefix for Manually Named Instances

When naming an instance manually (not auto-generated), use `inst` prefix.

**Do:** `instManifold`, `instGroupWithZero`
**Don't:** `Manifold`, `GroupWithZero` (missing `inst` prefix for manually named instances)

**Reference:** PR 4555 — "We're currently (but far from consistently) aiming to have `inst` at the beginning of all manually named instances."

## Unused Arguments: Use `_` or Descriptive `_name` for Unreferenced Binders

Unused arguments use `_` or `_name` when the name is referenced in hypotheses.

**Do:** `∀ _ {x : α} (_x : x ≠ 0)` — when `_x` is referenced later
**Don't:** `∀ _ {x : α} (_ : x ≠ 0)` when another hypothesis refers to the `_`

**Reference:** PR 4383 — "I generally prefer to replace unused arguments just with `_` where possible, but when the name of the unused argument is used in following hypotheses (like `hx`), I use `_x`."

## Name Parallel Definitions by Analogy: `ofNat` Parallel to `ofInt`

When introducing a new "coercion from a base type" definition, follow existing analogies.

**Do:** `ofNat` for natural number coercion (parallel to `ofInt`)
**Don't:** Invent unrelated names when an analogy exists

**Reference:** PR 4358 — "By analogy with `ofInt`, should this one be called `ofNat`?"

## `end Foo` Matches `namespace Foo`

When closing a namespace, the `end` must match the namespace name.

**Do:** `namespace Locale` ... `end Locale`
**Don't:** `namespace Locale` ... `end CategoryTheory.Locale`

**Reference:** PR 4593 — "Given that `Locale` is in the root namespace, `end Locale`"

## Copyright: Single Author Name

File copyright headers list one primary author.

**Do:** `Copyright (c) 2023 Sam v. Gool`
**Don't:** Multiple authors unless both contributed significantly

**Reference:** PR 4593 — "All the files I saw only list one name under copyright."

## Delaborator/Notation Options Documented in Docstrings

When a tactic responds to options like `pp.all`, document this.

**Do:** "The tactic responds to pretty printing options. For example, `set_option pp.all in extract_goal` gives the `pp.all` form."
**Don't:** Leave option behavior undocumented

**Reference:** PR 4595 — documenting `pp.all` option support.

## `fun` Preferred Over `λ` in Theorem Bodies

Lean 4 style prefers `fun` over `λ` in theorem statement and proof bodies.

**Do:** `fun x ↦ f x`
**Don't:** `λ x => f x`

**Reference:** PR 4591 — "`fun` is preferred over `λ`."

## Filenames Start with Capital Letter

File names follow Lean convention of starting with a capital letter.

**Do:** `ExtractGoal.lean`
**Don't:** `extractGoal.lean`

**Reference:** PR 4595 — "I would expect the filename to still begin with a capital letter."

## Use `orderDual` (`αᵒᵈ`) for Dual Lemmas Instead of Separate `minimum`/`maximum` Pairs

When proving a lemma about minimum, consider whether the same lemma with `maximum` follows via `orderDual`. Instead of writing separate proofs, use named arguments with `αᵒᵈ`.

**Do:**
```lean
theorem minimum_of_length_pos_le_getElem (w : i < l.length) :
    l.minimum_of_length_pos h ≤ l[i] :=
  getElem_le_maximum_of_length_pos (α := αᵒᵈ) w
```

**Don't:** Write a separate proof for the minimum version that mirrors the maximum proof.

**Exception:** When the `maximum` version is non-trivial and the `minimum` version is genuinely different, separate lemmas are acceptable.

**Reference (PR 6115, PR 6107):**
> "We already have `{l : List α}` from `variable` on line 342 so we can drop a lot of `{L : List α}`" — reviewer suggested using `αᵒᵈ` to deduplicate lemmas.
> "we can use our new fancy features!" — using order dual instead of explicit `@` / dual proof.

## Use Named Arguments (`(α := αᵒᵈ)`) When Applying Order Dual Lemmas

When applying a lemma with `orderDual`, use named argument syntax rather than changing implicit variable bindings.

**Do:** `my_dual_lemma (α := αᵒᵈ) h`
**Don't:** `@my_dual_lemma αᵒᵈ _ _ ...` — explicit universe arguments are fragile and verbose

**Reference (PR 6115, PR 6136):**
> "`coe_le_maximum_of_length_pos (α := αᵒᵈ)`" — named argument is preferred over explicit `@`.

## `ₗ` Subscript for Linear Map Variable Names

Variable names with `ₗ` subscript indicate linear (as opposed to semilinear) maps. Use `ₗ` suffix only for special cases that need fewer assumptions.

**Do:** `M`, `N` for general modules; `Mₗ`, `Nₗ` when the linear (not semilinear) version is needed
**Don't:** Mindlessly use `ₗ` on all module variable names

**Reference (PR 6133):**
> "the `ₗ` subscript variables are for special cases about linear (as opposed to semilinear) maps"

## Namespace Organization Over Indexed Names

When a definition or lemma has a natural namespace, place it there rather than adding numeric indices to the name.

**Do:** `ProbabilityTheory.kernel.IndepSets`, `ProbabilityTheory.kernel.iIndepSets`
**Don't:** `IndepSetsₖ`, `iIndepSets_k` — index-as-suffix notation is hard to read

**Reference (PR 6106):**
> "what about putting these definitions in the `ProbabilityTheory.kernel` namespace? In this way, you can even use the notation `κ.IndepSets`"

## Use `namespace` Over `open` When Defining Notation

When creating notation within a module, prefer `namespace ... end` blocks over `open` statements for defining local notation.

**Do:** `namespace CFG` with `def transforms ... end CFG`
**Don't:** `open CFG` for defining notation — `namespace` + explicit `end` provides better scoping and containment.

**Reference (PR 6385, alexjbest):**
> "`namespace CFG` should be used rather than `open CFG`."

## Use Dot Notation for Namespaced Projection-Style Names

When a declaration is inside a namespace and has a projection-style name, use explicit dot notation for readability.

**Do:** `CFG.Derives.transforms` — dot notation makes namespace and projection clear
**Don't:** Flattened or ambiguous projection names without explicit namespace dot notation.

**Reference (PR 6385, alexjbest):**
> "`CFG.Derives.transforms` is clearer with dot notation than alternatives."

## Universe Parameters: Explicit Named Over Anonymous `Type _`

Explicit named universe parameters should be used rather than `Type _` or `Type*` in function signatures.

**Do:** `def foo {R : Type u} [CommRing R] : ...` with named `u`
**Don't:** `def foo {R : Type*} [CommRing R]` — anonymous universes reduce clarity and make error messages harder to read.

**Reference (PR 6385, eric-wieser):**
> "Named universes like `u v` are clearer than anonymous `Type _` in declaration signatures."

## Type-Valued Fields with Acronyms Follow mathlib Conventions

When a structure has a type-valued field whose name is an acronym (e.g., `NT` for "nonterminal"), follow existing mathlib conventions for that acronym's casing.

**Do:** Use the established casing convention for the acronym as used throughout mathlib (e.g., `NT` if that's the canonical form).
**Don't:** Invent new casing variants for established acronyms.

**Reference (PR 6385, JLimperg):**
> "For type-valued fields with acronyms, follow mathlib conventions for that acronym."

## Mark `protected` on Single-Letter and Subscripted Names

Single-letter theorem/definition names (especially those using Greek letters) and names with subscripts should be marked `protected` to avoid naming conflicts when the same letter is used in local contexts.

**Do:** Mark `protected theorem ψ₂ ...` or `protected theorem Ψ₃ ...`
**Don't:** Leave single-letter or subscripted names unprotected when they can shadow common local variable names

**Reference (PR 6703, eric-wieser):**
> "These should probably be marked `protected`."
> "`Ψ₃` should be `protected` but `ΨSq` is long enough that it doesn't need protection."

## Use `theorem` for Primary Declarations; `lemma` for Auxiliary

Mathlib4 convention prefers `theorem` for primary/important declarations and `lemma` for auxiliary or subordinate results. When in doubt, use `theorem`.

**Do:** Use `theorem` for main results; use `lemma` for small helper lemmas
**Don't:** Use `lemma` for important theorems just because the proof is short

**Reference (PR 6729, eric-wieser):**
> "I'd lean towards `theorem` for new declarations in mathlib4."

## Use `<|` Over `$` for Function Application Pipes

In pipe chains and function application, use the back-pipe `<|` rather than `$`.

**Do:** `have zero_lt_B : 0 < B := B_ineq.trans_lt' $ cast_pos.2 $ fib_pos.2 n.succ_pos`
**Don't:** `have zero_lt_B : 0 < B := B_ineq.trans_lt' <| cast_pos.2 <| fib_pos.2 n.succ_pos` (reversed direction)

**Note:** The style guide says `<|` should be used. `$` is technically a synonym but is discouraged in mathlib for consistency.

**Reference (PR 6816, eric-wieser):**
> "The style guide says `<|` should be used (which is what mathport wrote anyway). Note: while `$` is a synonym for `<|`, its use in mathlib is disallowed in favor of `<|` for consistency as well as [other reasons]."

## `Nr` Prefix for Number-Of Counting Constants

When defining a constant that counts objects of a given type, use `Nr` (number of) as a prefix.

**Do:** `NrComplexPlaces`, `NrRealPlaces`, `NrRe₊`
**Don't:** `numComplexPlaces`, `countComplexPlaces`

**Reference (PR 6886, jcommelin):**
> "Should `Fintype.card { w : InfinitePlace K // IsComplex w }` get a name? It would improve readability... Maybe `NrComplexPlaces`?"

## `CommMul` / `AddCommMul` for Commutative Multiplicative/Additive Structures

For commutative multiplicative and additive structures, prefer `CommMul` and `AddCommMul` as the canonical names. `to_additive` maps `CommMul` → `AddCommMul` naturally.

**Do:** `class CommMul` and `to_additive existing map_neg` (for pre-existing additive counterpart)
**Don't:** `CommMagma` or other non-standard names when `CommMul` is available

**Reference (PR 7060, eric-wieser):**
> "Those names sound good to me" (re: `CommMul`, `AddCommMul` after rejecting `CommMagma`)

## Structure Fields: PascalCase for `Prop` and `Type` Fields

When defining structures whose fields include `Prop` or `Type` values (such as carrier sets or underlying types), name those fields in PascalCase without underscores.

**Do:** `Point : Type`, `OnCircle : Prop`, `Line : Type`, `Circle : Type`
**Don't:** `point : Type`, `on_circle : Prop`

**Rationale:** This follows the Lean 4 naming convention for structure fields that represent types or propositions. The PascalCase naming distinguishes these from value-level fields.

**Reference (PR 7300, eric-wieser):**
> "The mathlib 4 naming guide says these `Prop` and `Type` fields should be named as `Point`, `OnCircle`, etc, with no underscores and PascalCase. What you have looks like Lean 3 naming conventions!"

## `Prop` Definitions: Explicit Type Annotation and PascalCase Name

When defining a `Prop`-valued `def` (not a `theorem`), use an explicit `: Prop` return type annotation and a PascalCase name.

**Do:**
```lean
def DiffSide (a b : Point) (L : Line) : Prop :=
  ¬OnLine a L ∧ ¬OnLine b L ∧ ¬SameSide a b L
```
**Don't:** Omit the return type annotation or use snake_case for the definition name

**Rationale:** Explicit `: Prop` annotations improve readability and ensure correct elaboration. PascalCase distinguishes `Prop` definitions from value-level definitions.

**Reference (PR 7300, eric-wieser):**
> "Thee should be written as `def DiffSide (a b : Point) (L : Line) : Prop := ...` note: explicit type annotations, use of CamelCase for `Prop` definitions."


## Use General Method Names (`get`) Over Domain-Specific Names (`nth`) When Both Apply

When a method is conceptually the same as a standard container method, use the standard name rather than a domain-specific variant.

**Do:** `Stream.get` — `get` is the standard name for random-access lookup
**Don't:** `Stream.nth` — `nth` is redundant when `get` is available

**Rationale:** Using `get` aligns with the standard library's naming convention and avoids introducing domain-specific synonyms for general operations. PR 7514.

## Greek Letters as Type Parameters Can Mislead When Types Carry Additional Structure

When a type variable appears in a context where the type has additional structure (e.g., topological spaces, measurable spaces), prefer named variables like `X`, `Y`, `Z` to signal the extra structure.

**Do:** `α = X : Type u [TopologicalSpace X]` — clear that `X` is a topological space
**Don't:** `α : Type u [TopologicalSpace α]` with `X : α` — Greek letters hide the fact that `α` carries topological structure

**Rationale:** Greek letters like `α`, `β` are generic type names and do not signal that the type carries additional structure. Named variables like `X`, `Y`, `Z` make it clear that the type has extra mathematical structure. Also avoid variable names that contradict type annotations (e.g., `x : Y` where `Y` is a topological space — `x` is a point, not a space).

**Reference (PR 7587, PR 7589, PR 7591):**
> "I suggest renaming `X : α`, `Y : β` to `A : α`, `B : β` to make it clearer that these are topological spaces."
> "Using Greek letters `α`, `β` can be confusing when we want to emphasise that these are topological spaces rather than just types."
> "Using Greek letters for the types might lead readers to think that `α`, `β` are just bare types, whereas they actually are topological spaces."

## Numeral-Based Theorem Names: Use Descriptive Names Without `mul`

When naming theorems about specific finite cases (e.g., `Fin 2` matrices), use descriptive names like `fin_two_*` without embedding the operation in the name.

**Do:** `Matrix.fin_two_column_zero` — descriptive, clean name for `Fin 2` matrix column property
**Avoid:** Names containing `mul` like `fin_two_mul_two_left` for small numeral cases — the multiplication is not the point

**Reference (PR 7894, BoltonBailey):**
> "For theorem names about `Fin 2`, use `fin_two_*` not names with `mul` in them"

## Explicit `(s : Set α)` Annotation in Proof Terms

When declaring proof terms with set variables, use explicit type annotations for clarity.

**Do:** `∀ (s : Set α)` — explicit annotation helps readers
**Avoid:** Implicit set variable that requires readers to infer the type

**Reference (PR 7894, BoltonBailey, PR 7898, YaelDillies):**
> "Add an explicit `(s : Set α)` in the proof term rather than implicit"

## Use `∀` Over `(i : I) →` in Theorem Statements

In theorem statements, prefer `∀` notation over the dependent function arrow `(i : I) →` for non-dependent cases. `∀` is more mathematical and readable.

**Do:** `∀ {i : I}, P i` or `∀ i, P i`
**Avoid:** `(i : I) →` when `∀ i` suffices — `∀` is more mathematical and concise

**Reference (PR 7898, YaelDillies):**
> "In theorem statements, use `∀` notation rather than `(i : I) →`"
> "`∀ (i : I)` preferred over `(i : I) →`"

## `ℓ` Subscript Specifically Denotes Linearity (Not Semilinearity)

The `ℓ` subscript in notation names specifically indicates **linear** (not semilinear) maps. Use it to distinguish linear maps from semilinear maps.

**Do:** Use `ℓ` subscript for linear maps; semilinear maps use a different subscript
**Don't:** Use `ℓ` for semilinear maps — this creates a misleading notation convention

**Reference (PR 7943, eric-wieser):**
> "The `ℓ` subscript should specifically denote linearity (not semilinearity)."

## `(α := αᵒᵈ)` Dual View Trick

When a structure needs a dual view without a separate definition, use the `(α := αᵒᵈ)` syntax to get the dual type without additional definitions.

**Do:** Use `(α := αᵒᵈ)` for dual views of types
**Don't:** Define a separate `dual` type when `(α := αᵒᵈ)` gives the dual view directly

**Reference (PR 7963, eric-wieser):**
> "Using `(α := αᵒᵈ)` gives a dual view without needing a separate definition."

## Explicit Universe Name `u` Over `Type*`

When a universe must be explicit, use the named form `u` rather than `Type*`.

**Do:** `variable {u : UniverseLevel}` or explicit `u` in signatures
**Don't:** `Type*` when explicit named `u` is clearer

**Reference (PR 7955, eric-wieser):**
> "Use explicit `u` for universes rather than `Type*`."

## Explicit `(s : Set α)` in Theorem Names for Clarity

Include explicit type annotations for parameters in theorem names when they clarify the statement and make the lemma more discoverable.

**Do:** `theorem toFiniteSpan_of_subset (s : Set α)` — explicit set type in name
**Don't:** Omitting explicit `(s : Set α)` when the set parameter is central to the theorem

**Reference (PR 7955, dupuisf):**
> "Add `(s : Set α)` explicitly in the theorem name for clarity."

## Preserve Role-Based Binder Tokens in Refactors

Binder names encode role conventions in mathlib and should stay stable across refactors.

**Do:** Keep conventional role tokens such as `M` for modules and `R` for rings, especially in touched declarations.
**Don't:** Rename binders cosmetically in semantic PRs when the old tokens already match house style.

**Rationale:** Role-token stability keeps diffs small and avoids unnecessary API churn in review.

**Reference (PR 9045, eric-wieser):**
> "We usually use `M` for modules ... change this back to the old names."

## Avoid Free Variables in Lemma Names

Do not bake local proof variables into exported theorem names.

**Do:** Use stable semantic names that describe the statement family.
**Don't:** Name lemmas after locally chosen variable letters or witness names.

**Rationale:** Free-variable names make APIs brittle and hard to discover.

**Reference (PR 9131, YaelDillies):**
> "Using free variables in lemma names is a very bad idea."

## Keep Theorem Orientation Consistent with Existing Name Families

When both `foo_image` and `image_foo` orientations are plausible, follow the orientation used by nearby family lemmas.

**Do:** Match existing family direction and naming order (for example, `image_*` lemmas near other `image_*` declarations).
**Don't:** Introduce the opposite orientation unless there is a compelling rewrite reason and companion lemmas.

**Rationale:** Orientation consistency improves discoverability and rewriting predictability.

**Reference (PR 9190, YaelDillies):**
> "`image_minimals_univ` disagrees with the order you currently have and instead agrees with the one I'm suggesting."

## Keep Instance-Name Token Families Consistent in Mechanical Renames

When renaming a core naming family (for example `FunLike` → `DFunLike`), keep instance-name token style consistent across the sweep.

**Do:** use one stable instance-token pattern (for example `instDFunLike`) in touched files and migrate legacy variants systematically.
**Don't:** leave mixed instance token styles (`instFunLike`, `funLike`, `instDFunLike`) in the same mechanical rename PR.

**Rationale:** Inconsistent token families make grep/refactor tooling brittle and force manual reviewer cleanup.

**Reference (PR 9785, kbuzzard):**
> "we seem to be totally inconsistent about whether instance names are `instFunLike` or `funLike`."

## Type Variable Letters Must Match Actual Structure

Binder letters should reflect the structure available on that type, not a nearby naming habit.

**Do:** reserve space-style letters like `X`, `Y`, `Z` for types that actually carry space-level structure in context.
**Do:** use neutral/index letters when the type is only an index carrier or lacks that structure.
**Don't:** name a non-topological index type `X`/`Y` in ways that suggest nonexistent topological structure.

**Rationale:** role-accurate binder letters reduce reader confusion in mixed-structure declarations.

**Reference (PR 9863, urkud):** reviewer flagged index binders named like spaces (“the index type has no topology, so it shouldn't be named `X`”).
