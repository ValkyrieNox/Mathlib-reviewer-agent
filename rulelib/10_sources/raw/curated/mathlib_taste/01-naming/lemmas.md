# Lemma Naming Principles

## Name After the Statement

Lemma names should describe what the lemma **states**, not the proof infrastructure or internal data structure.

**Do:** name a lemma about ground set `E` → `ground_set_of_*`
**Don't:** name it `ground` if the statement is about `E`

## Rename Tokens Only When the Statement Uses That API

Token-level rename passes must track the lemma statement, not just nearby implementation details.

**Do:** Rename to `...intCast...` only when the statement is actually about `Int.cast` behavior.
**Don't:** Mechanically rename every `int_cast`-shaped name when the statement is about a different API (for example `Int.castAddHom`).

## `_iff` Suffix for Equivalence Lemmas

Equivalence lemmas (`↔`) must have names ending in `_iff`.

**Do:** `mul_inv_mem_unitary_iff`
**Don't:** `mul_inv_mem_unitary`

This suffix communicates the statement type and enables correct attribute application.

## Instance Names: `<Type>.inst<InstanceType>` Convention

Instance names should follow the `<Type>.inst<InstanceType>` pattern for consistency and discoverability.

**Do:** `Sym2.instFintype [Fintype α] : Fintype (Sym2 α) where`, `Prod.instInhabited`
**Avoid:** `Sym2.fintypeInstance` or `inhabited_Sym2` — inconsistent with established convention

**Rationale:** The `inst<InstanceType>` suffix is the established mathlib convention for instances. The type itself is the namespace, so `Sym2.instFintype` reads as "the Fintype instance for Sym2".

**Reference (PR 8211, YaelDillies):** "`instance Sym2.instFintype [Fintype α] : Fintype (Sym2 α) where` is the convention as I've understood it."

## Use `protected alias` for Protected Constructor Aliases

When creating an alias for a constructor or lemma that needs a protected namespace, use `protected alias`.

**Do:** `protected alias ⟨_, Nonempty.sym2⟩ := sym2_nonempty`
**Avoid:** Plain `alias sym2_nonempty ↔ Nonempty.sym2` without `protected`

**Rationale:** The `protected` keyword prevents the alias from shadowing or conflicting with other names in the namespace. The `⟨_, ...⟩` pattern is used when the alias is a conjunction of a constructor with an existing name.

**Reference (PR 8211, YaelDillies):**
> "You can fix it while you're here."
> ```suggestion
> protected alias ⟨_, Nonempty.sym2⟩ := sym2_nonempty
> ```

## `mulEquiv`/`ofMulEquiv` for Group Representation Maps

When defining the canonical isomorphism between a group and a presented group, prefer `mulEquiv` and `ofMulEquiv` over `repr`/`ofRepr`.

**Do:** `mulEquiv : W ≃* M.CoxeterGroup`, `ofMulEquiv` for the forward map
**Don't:** `repr`/`ofRepr` — less informative names

**Rationale:** `mulEquiv` clearly signals this is a multiplicative equivalence (group isomorphism). `ofMulEquiv` follows the standard naming for structure-preserving maps.

**Reference (PR 8223, joelriou):**
> "`mulEquiv` and `ofMulEquiv` would be better names than `repr` and `ofRepr`."

## Include Statement Variable Names

When a lemma's statement uses a distinctive variable name (e.g., `encard`), that name must appear in the lemma identifier for searchability.

**Do:** `encard_eq_of_subset` — user sees `s.encard` in types
**Don't:** `size_eq_of_subset` when the variable is `encard`

## Include Domain Tokens in Broad Lemma Families

When a name shape could plausibly belong to many domains, include the owning domain token for discoverability.

**Do:** Use names such as `isUnit_of_coeff_isUnit_isNilpotent` for polynomial-specific statements.
**Don't:** Use generic names that hide the domain, even when namespace context technically disambiguates.

## Extend Existing Constructor Lemma Families

When a constructor-based lemma family already exists, new lemmas should follow that family naming pattern.

**Do:** Reuse established constructor-prefix families such as `Prod.mk_*` when adding related lemmas.
**Don't:** Introduce parallel ad hoc names that duplicate an existing constructor-lemma family.

## Reflect Inequality Direction in Names

Lemmas about `<` equivalences should include `lt` in the name, not `ne`.

**Do:** `forall_lt_iff_eq_bot`
**Don't:** `forall_ne_iff_eq_bot`

## `Nat.cast` over `Int.ofNat` in Names

Use `Nat.cast` in lemma names (the surface API) even when `Int.ofNat` appears internally. If findability is a concern, add `@[deprecated]` aliases rather than changing the canonical name.

## Hypothesis-as-Conclusion Naming: `C_of_H` Pattern

When a lemma's **conclusion** is the main predicate and the **hypothesis** provides a property, put the hypothesis type after `_of_` in the name.

**Pattern:** `$(name C)_of_$(name H)` — lemma concludes C from hypothesis H

**Examples:**
- `rank_mul_eq_right_of_isUnit_det` — conclusion: `rank_*_eq_rank`, hypothesis: `IsUnit A.det`
- `of_isUnit` — lemma concludes X from `IsUnit` hypothesis

**Rule:** If H appears in the hypothesis (not conclusion), it belongs after `_of_`:
- `rank_mul_eq_right_of_isUnit_det` ✓ (conclusion is about rank equality, IsUnit is in hypothesis)
- `rank_mul_isUnit_eq_rank` ✗ (misleading — suggests IsUnit is in the conclusion)

**Counter-example from PR 6051:** A lemma named `rank_mul_isUnit_eq_rank` was corrected to `rank_mul_eq_right_of_isUnit_det` because the IsUnit hypothesis belongs after `_of_`.

## Use `ediv` and `emod` Tokens for Integer Division Names

Integer division/modulo lemma names should track the `Std` Euclidean naming convention.

**Do:** Use `ediv` and `emod` tokens in new `Int` lemma names.
**Don't:** Introduce new `Int` lemma names with `div` or `mod` tokens when they denote Euclidean division behavior.

## Prefer `mul_right` over `rmul`

**Do:** Use `mul_right` naming for right-multiplication variants (e.g., `isMulLeftInvariant_map_mul_right`)
**Don't:** Use `rmul` — it is non-standard and not idiomatic

**Reason:** `rmul` is not a recognized Lean/mathlib token. Use `mul_right` instead. PR 6071.

## Use `uIcc` and `uIoc` Tokens for Unordered Interval APIs

Unordered-interval declarations should use the `uIcc` and `uIoc` tokens in names.

**Do:** Use names such as `ordConnected_iff_uIcc_subset` and `preimage_add_const_uIcc`.
**Don't:** Keep introducing `...interval...` and `...interval_oc...` names for unordered-interval APIs.

## Reserve Base Names for General Statements

When both a specialized and a generalized theorem exist, keep the base name for the generalized statement and suffix the specialized theorem.

**Do:** Use `count_replicate` for the two-argument general form and `count_replicate_self` for the same-argument specialization.
**Don't:** Keep the base name on a narrow special case that blocks a natural generalized theorem name.

## Remove Genuine Syntactic Tautology Lemmas

Delete tautology lemmas only after confirming the statement is not malformed by coercion placement.

**Do:** Fix coercion annotations and coercion paths first when a cast lemma becomes tautological for elaboration reasons.
**Don't:** Delete `norm_cast` and coercion-facing lemmas only because the current ported statement simplifies to a reflexive form.

**Do:** Delete true tautologies that add no content and rely on existing coercion and simp infrastructure.
**Don't:** Keep lemmas like `val_eq_coe` solely to satisfy local rewriting habits.

## Name and State Coercion Lemmas on Coercions, Not Projections

Public lemmas about hom-like objects should be phrased in terms of coercions/application, not internal projections like `.toFun`.

**Do:** State lemmas as `f x = ...` and name with `_apply` or coercion-facing terminology.
**Don't:** Expose projection internals (`f.toFun x`) in user-facing lemma statements unless the lemma is explicitly about internals.

## Universe Annotations: `Type*` over `Type _`

Use `Type*` instead of `Type _` for explicit universe level annotations in variables and declarations.

**Do:** `variable {R : Type*}`
**Don't:** `variable {R : Type _}`

**Reason:** `Type*` is the standard mathlib4 form. `Type _` can cause issues with unification and is less idiomatic. PR 6052.

## Use Lean 4 Indexed Lattice Tokens in Lemma Names

For lemmas about indexed unions, indexed intersections, and complete lattice binders, keep names on Lean 4 tokens.

**Do:** Use tokens such as `unionᵢ`, `interᵢ`, `unionₛ`, `interₛ`, `supᵢ`, `infᵢ`, `csupᵢ`, and `cinfᵢ` in new lemma names.
**Don't:** Introduce new lemma names with legacy tokens such as `Union`, `Inter`, `Sup`, `Inf`, `supr`, or `infi`.

## Keep Canonical Names and Disambiguate Locally

When a local theorem name collides with an existing canonical theorem, disambiguate locally without inventing a new API name.

**Do:** Prefer explicit namespace qualification when reusing established theorem names in a namespace.
**Do:** Use `nonrec` only when local dot-notation behavior requires it.
**Don't:** Rename canonical theorem families only to avoid local collisions.

## Use `coprodᵢ` Tokens for Filter Coproduct APIs

Filter coproduct lemmas should use Lean 4 token forms in names.

**Do:** Use `coprodᵢ` tokens in new names such as `mem_coprodᵢ_iff` and `coprodᵢ_mono`.
**Don't:** Introduce new filter-coproduct names with legacy `Coprod` tokens.

## Use `continuousWithinAt` Tokens for One-Sided Continuity Families

For one-sided continuity APIs, theorem names should follow Lean 4 `continuousWithinAt` naming.

**Do:** Use names like `continuousWithinAt_right_of_...` and `continuousWithinAt_left_of_...`, and keep matching `#align` targets.
**Don't:** Introduce new one-sided continuity lemmas with legacy `continuous_at_right` or `continuous_at_left` tokens.

## Use Surface Operators in Public Lemma Statements

**Do:** Prefer statement forms like `(m ^ n : ℕ)` in public lemmas about exponentiation.
**Don't:** Expose workaround-only operator internals such as explicit `Pow.pow` in stable public statement surfaces.

## Use `↔` Instead of Proposition Equality for Equivalence Lemmas

**Do:** State proposition-equivalence lemmas as `P ↔ Q` and keep `_iff` naming.
**Don't:** State ordinary equivalence lemmas as `P = Q` unless the theorem is explicitly about proposition equality.

## Use Lean 4 CamelCase Tokens for Cast and Composition Lemma Names

**Do:** Use Lean 4 tokens such as ofReal and compOfReal in new lemma names and alignment targets.
**Don't:** Keep legacy Lean 3 token forms such as of_real or comp_of_real in canonical Lean 4 lemma names.

## Use `_assoc` Naming for Reassociation Lemmas

**Do:** Put `[reassoc]` on the base lemma and use the generated `_assoc` lemma name for composition-on-the-right variants.
**Don't:** Introduce manual `_comp` lemma names when the reassociation form is the real API shape.

## Preserve Source Lemma Names in Forward Ports

Forward ports should keep source-aligned declaration names unless there is a clear upstream rename.

**Do:** Keep existing source lemma names during forward-port work when the source declaration name is unchanged.
**Don't:** Rename a forward-ported lemma in mathlib4 only for local style preference.

## Keep New Induction Principle Names Aligned with Existing Families

**Do:** Name new finite-index induction principles as extensions of existing families, for example `induction_on_fintype_pi` next to `induction_on_pi`.
**Don't:** Introduce ad hoc induction names when an existing family token already defines the naming shape.

## Name Rewrite Lemmas by the Intended Normal Form Direction

**Do:** Choose lemma names that match the preferred simplification direction, for example `foo_eq_bar` when rewriting goals toward `bar`.
**Don't:** Name lemmas in the opposite direction when the intended automation flow rewrites the other way.

## Prefer One Canonical `_iff` Theorem Per Predicate Pair

**Do:** Keep one canonical `_iff` theorem and derive directional corollaries only when downstream usage requires them.
**Do not:** Keep both one-way and `_iff` versions with duplicate proof content when the `_iff` theorem already covers rewriting needs.

## Keep Cardinality Lemma Families on One API Surface

**Do:** Use `Nat.card` names with `[Finite α]` for new generalized cardinality lemmas, and keep `Fintype.card` names for explicitly fintype-level lemmas.
**Don't:** Mix `Nat.card` and `Fintype.card` surfaces inside one canonical lemma family.

## Keep Coercion Lemma Families Complete

**Do:** Add the basic companion lemmas (`coe_one`, `coe_mul`, `coe_pow`, `coe_zpow`, and direct-coercion compatibility lemmas) together when introducing a new coercion path.
**Don't:** Add one-off coercion lemmas that leave obvious sibling rewrites missing.

## Split `_iff` APIs When Directions Need Different Hypotheses

**Do:** State each direction as a separate theorem when one direction needs weaker assumptions, then derive the `_iff` theorem from them.
**Don't:** Force stronger assumptions on both directions only to keep a single `_iff` theorem.

## Use Snake_Case for All Lemma Names; Avoid CamelCase Residues

**Do:** `max_power_factor`, `symm_apply`
**Don't:** `max_powerFactor`, `symmApply`

CamelCase in lemma identifiers is a mathlib3 residual. Lean 4 convention is snake_case throughout. If CamelCase is found in a lemma name, correct it. (PR 3558, PR 3477)

## Almost Never Edit `#align` Targets

When `#align` causes issues (duplicate alignment, `norm_cast` complaints), fix the underlying **lemma name** — don't edit the `#align` line itself.

**Do:** Fix the lemma name (e.g., add `_root_` prefix) so the `#align` correctly points to it.
**Don't:** Delete or rename the `#align` directive to point to a different name.

**Exception:** When the original mathlib3 name is wrong (was a mathlib3 bug), add a porting note explaining the correction. (PR 3671)

## Theorem Names Should Match the Definition Name Pattern

When a theorem is the canonical statement associated with a definition, its name should follow the same naming convention as the definition.

**Do:** `OrthonormalBasis.measurePreserving_measurableEquiv` — the theorem is named after the def `OrthonormalBasis.measurableEquiv`, with the property appended with underscore
**Avoid:** Names that don't follow the established pattern for theorems about a specific definition

**Rationale:** A theorem named after its definition is easier to find with tab-completion and conveys the connection to readers.

**Reference (PR 8427, sgouezel):**
> "We should name them after the definitions they are about."

## Theorem Names Describe the Conclusion, Not Internal Data

Lemma names should describe the **conclusion** of the lemma, not internal data or implementation details used in the proof.

**Do:** `ker_traceForm_eq_bot_of_isCartanSubalgebra` — the conclusion is `ker = ⊥`, and the hypothesis is `IsCartanSubalgebra`
**Don't:** `ground` when the statement is about `E` (the ground set)

**Rationale:** A lemma named after what it concludes is easier to find and signals the intent clearly. Names that reference internal data obscure what the lemma is about.

**Reference (PR 8732, eric-wieser):**
> "Usually lemma names are named after their statement; it's a bit jarring to me that the statements are about `E` but the lemma is named `ground`."

## Put the Dot-Notation Argument as First Explicit Argument

When a lemma has multiple arguments and dot notation should apply, the argument used in the dot notation call should be the first explicit argument.

**Pattern:** `theorem dual_inj {M₁ M₂ : Matroid α} : M₁﹡ = M₂﹡ ↔ M₁ = M₂` — `dual` argument is implicit, `M₁` is the first explicit

**Why:** Dot notation partial application works best when the object is the first explicit argument. If the "dot-notation item" appears later, partial application becomes awkward.

**Reference (PR 8736, sgouezel):**
> "When using dot notation, the item corresponding to dot notation should come as the first explicit argument if possible, as otherwise partial applications can be a mess."

## `surjOn` over `exists_bijOn` for Existence with Bijection

When a lemma states the existence of a subset with a bijection onto a set, prefer `surjOn` naming over `exists_bijOn`.

**Do:** `theorem exists_subset_part_bijOn : ∃ r ⊆ s, Set.BijOn P.part r P.parts`
**Don't:** `exists_bijOn_part` — awkward naming

**Rationale:** `surjOn` is the established mathlib naming for surjective-onto existence results. `exists_bijOn` conflates existence with bijection structure.

**Reference (PR 8735, YaelDillies):**
> "I think this is a clearer name, to disambiguate that it's not the part that exists."

## `part` with Existence Hypothesis Over Arbitrary Representative Selection

When a `Finpartition` chooses a part containing a given element, prefer a definition that takes the existence hypothesis explicitly over one that picks an arbitrary element.

**Do:** `def part (ha : a ∈ s) : Finset α := ...` — takes `a ∈ s` as explicit argument
**Don't:** `reprs` — picks an arbitrary element without explicit hypothesis, forcing callers to carry existence proofs

**Why:** Making the membership hypothesis explicit (`ha : a ∈ s`) keeps the API cleaner and avoids threading existence proofs through multiple calls.

**Reference (PR 8735, YaelDillies):**
> "I strongly suspect this will nicer to work with (on top of displaying better in the infoview)."

## Link to Related Famous Theorems in Module Docstrings

When a module contains results related to a famous theorem (e.g., Wilson's theorem, Fitting lemma), add a `See also` pointer in the module documentation.

**Do:** `/-- See also `Nat.prime_iff_fac_equiv_neg_one` (Wilson's theorem). -/` in the module docstring
**Avoid:** Leaving famous related results unmentioned in module docs

**Rationale:** Mathematicians searching for Wilson's theorem should be led to related results. Linking in module docs aids discoverability.

**Reference (PR 8465, jcommelin):**
> "See also `Nat.prime_iff_fac_equiv_neg_one` (Wilson's theorem)."

## Theorem Names Describe the Statement, Not the Proof Ingredient

Theorem names should describe what the theorem **states**, not the proof infrastructure or internal data structure used in the proof.

**Do:** name a lemma about `verticalStrip E` → `verticalStrip`
**Don't:** name it after the proof method or a generic name when the statement is about a specific operation

**Reference (PR 7915, PatrickMassot):**
> "Theorem names should describe what they state, not the proof ingredients."

## `of_lt` Suffix for Strict Inequality Variants

Strict inequality variants of lemmas should use the `of_lt` suffix, following the established `le_of_lt` / `of_lt` naming symmetry.

**Do:** `positivity_of_lt` — strict positivity version of `positivity`
**Don't:** Arbitrary suffixes for strict inequality variants

**Reference (PR 7946, eric-wieser):**
> "The suffix `of_lt` is the standard way to name strict inequality variants."

## `_surjective` Suffix for Surjective Variants

Surjective variants of constructions should use the `_surjective` suffix.

**Do:** `of_surjective` — follows the established suffix convention
**Don't:** Non-standard suffixes for surjective variants

**Reference (PR 7963, eric-wieser):**
> "`of_surjective` as the suffix seems standard."

## Theorem Names Follow Type Conventions; Def Names Can Be Descriptive

Theorem names should be based on the type of the hypotheses and conclusion (type-based naming), not descriptive words like "recurrence," "identity," or "formula."

**Do:** `psum_eq_mul_esymm_sub_sum (k : ℕ) (h : 0 < k) : ...` — name reflects the transformation from hypothesis to conclusion
**Don't:** `esymm_recurrence` — "recurrence" is descriptive, not type-based

**Exception:** `def` names can be more descriptive since they introduce new vocabulary. `private` declarations can also use descriptive names if they are never looked up by users.

**Reference (PR 6112, PR 6139):**
> "Names for `def`s can be what we like but we try to name `theorem`s based on the type of the hypotheses and conclusion."
> "trying to name this based on type would yield something like: `sum_filter_pairs_eq_sum_powersetLen_sum`"

## `pairMap` Over `T`: Rename Internal Map `def`s with Type-Based Names

Internal map `def`s used in proofs should have type-based names, not single-letter symbols.

**Do:** `pairMap` for a map on `Finset σ × σ` that pairs up elements
**Don't:** `T_map` or `T` as the definition name

## `{pred,succ}_add_self` / `self_add_{pred,succ}` Naming for Commutative Nat Ops

For binary operations on `ℕ` with a natural symmetry via `add_comm`, prefer `{pred,succ}_add_self` (commutative form first) over `self_add_{pred,succ}` (commutative form second).

**Do:** `pred_add_self n : pred n + n = (2*n).pred`
**Don't:** `self_add_pred n : n + pred n = (2*n).pred` — less canonical ordering

**Also:** Distinguish `pred`/`succ` (Nat-specific unary ops) from `sub_one`/`add_one` (cancelative arithmetic). Use `sub_one_add_self` for the subtraction-one variant.

**Why:** This matches the symmetry convention of `Nat` lemmas where the more "canonical" form (smaller first argument) comes first, consistent with how `add_comm` rewrites. (PR 7123, eric-wieser)

## `measure_{norm_,}{ge,gt}_lt_top` Distinction for Norm vs Raw Value

When the same measure-of-level-set relation holds for both raw values and norm values, use `measure_norm_{ge,gt}_lt_top` for the norm version to distinguish from the raw `measure_{ge,gt}_lt_top`.

**Do:** `Integrable.measure_ge_lt_top` (raw) + `Integrable.measure_norm_ge_lt_top` (norm)
**Don't:** Same lemma name used for both raw and norm versions

**Also:** Group related lemmas together in the file for easier discoverability. (PR 7167, sgouezel)

**Rationale:** Single-letter names for definitions are Lean 3 style. In Lean 4, definition names should be searchable. When the definition is private and internal, descriptive type-based names (like `pairMap`) are preferred over Unicode single-letter names.

**Reference (PR 6112):**
> "What does the `T` stand for here? Note that the naming convention does not allow `_`s in `def` names; so this should be `tMap` or something."

## Use `psum` Notation for Summation Over Univariate Power Sums

When defining the power sum polynomial `∑ i, X_i^n`, the notation `psum` (power sum) is preferred over `powerSum` or generic `sum`.

**Do:** `def psum (s : Multiset R) (n : ℕ) : R := (s.map (· ^ n)).sum`
**Don't:** `def sum_powers n := ∑ i, X i ^ n` — avoid generic "sum" in the name

**Reference (PR 6112):**
> "`MvPolynomial.psum`: The degree-`n` power sum evaluated at the elements of `s`."

## Prefer Semantic Names Over Symbol-Reading Names

Lemma names should describe the **semantic meaning** of the statement, not the symbol or notation used internally.

**Do:** `CoversTop` — semantic name describing the property
**Don't:** `ObjectsCoverTop` — verbose, mechanical name that describes the construction rather than the semantic content

**Rationale:** Semantic names are discoverable by mathematicians who think in terms of properties. Symbol-reading names obscure meaning and are not portable across alternative definitions.

**Reference (PR 8612, YaelDillies):**
> "I prefer the semantic names over names obsessed with symbol-reading."

## Brevity in Naming: Prefer Shorter Names When Equally Clear

When a short name and a long name describe the same concept equally well, prefer the shorter name.

**Do:** `CoversTop` — concise
**Don't:** `ObjectsCoverTop` — unnecessarily verbose; `Objects` adds no semantic value

**Rationale:** Shorter names are easier to read and type. Verbose prefixes like `Objects` should only be used when they disambiguate or add meaningful context.

**Reference (PR 8632, jcommelin):**
> Suggested `CoversTop` instead of `ObjectsCoverTop`.

## Use `{pred,succ}_add_self` / `self_add_{pred,succ}` Naming for Commutative Nat Ops

Universe parameters should generally be inferred; explicit `Type _` annotations are only needed when there's a specific universe mismatch to resolve.

**Do:** Let Lean's universe inference handle most polymorphic declarations
**Don't:** Write `variable (σ : Type _)` when `_` can be resolved automatically, or write `Type _` in function arguments unnecessarily

**Exception:** When a universe mismatch occurs, explicit universe annotations may be needed.

**Reference (PR 6119):**
> "Isn't `Type _` considered harmful those days?" — this was resolved by removing unnecessary universe polymorphism.

## Add `protected` to Instance Names to Avoid Name Clashes

Instance names that might conflict with other instances should be marked `protected`.

**Do:** `protected def instInfiniteProdComm : Infinite { p : M × M // Commutes p.1 p.2 }`
**Don't:** Unguarded instance names that could shadow similarly-named instances in other modules

**Reference (PR 6104):**
> "Can you add a `commProb_function` shorthand for when the family is non-dependent?" — and reviewer suggested `instInfiniteProdCommutes` as a protected name.

## Base-Class Instances Use `to*` Naming, Not `inst*`

For typeclass instances that are base classes of a bundled type (like `StarOrderedRing K` for a field `K`), prefer `to*` naming over `inst*` naming, because `inst*` is auto-generated convention and `to*` is cleaner for base-class instances.

**Do:** `instance IsROrC.toStarOrderedRing : StarOrderedRing K`
**Don't:** `instance IsROrC.instStarOrderedRing` — the `inst` prefix is auto-generated style and redundant for base-class instances

**Reference (PR 6210):**
> "`instance IsROrC.toStarOrderedRing : StarOrderedRing K` would be better I think; the `inst` naming convention doesn't apply for base-class instances (as those are usually auto-generated to start with `to`)."

## Protect `Function.Commute` to Avoid Ambiguous Overloads

When `Function.Commute` is opened alongside a local `Commute` instance, name clashes arise. Consider protecting `Function.Commute` to prevent ambiguity.

**Do:** `protected def Function.Commute` — or rename local instances to avoid the overload
**Don't:** Leave `Function.Commute` unprotected when a local `Commute` class is also in scope with `open Function`

**Reference (PR 6290):**
> "Presumably `Function.Commute` should just be protected, because otherwise it's always going to be an ambiguous overload with `open Function`."

## `'` Suffix on Lemmas: Document the Semantic Relationship

When a lemma name ends with `'` (prime), the docstring must explain how the primed lemma relates to the unprimed version.

**Do:** Add docstring such as "Similar to `foo` but assuming `X` instead of `Y`."
**Don't:** Leave the primed lemma without any comparison to the unprimed version.

**Reference (PR 6354, eric-wieser):**
> "I'm not sure what the convention is for prime notation in mathlib, but I think it should at least be documented what distinguishes these lemmas from the unprimed ones."

## Name Lemmas After the Most General Applicable Structure

When a lemma could plausibly apply to multiple structure types (e.g., both `Submodule` and `Subalgebra`), name it after the most general structure in its statement.

**Do:** `Submodule.eq_top_of_finrank_eq` instead of `FiniteDimensional.eq_top_of_finrank_eq` when the statement does not require `FiniteDimensional` hypothesis beyond what's needed for `Submodule`.
**Don't:** Use a narrower structure name when the lemma statement works on a broader structure.

**Reference (PR 6304, eric-wieser):**
> "The same statement could (or maybe even does) exist for `Subalgebra`, so perhaps this lemma belongs to `Submodule`."

## Avoid `.symm` Attribute Names When No Such Attribute Exists

When a lemma states commutativity without invoking a `.symm` attribute, name it after the actual property rather than using a `.symm` suffix.

**Do:** `traceForm_comm` — named for the commutativity property
**Don't:** `traceForm_symm` when there is no `.symm` attribute and the statement is about trace commutativity

**Reference (PR 6308, eric-wieser):**
> "`traceForm_comm` is a better name than `traceForm_symm` since it's not about a `.symm` attribute."

## Use `trans` and `@[trans]` for Transitive Derivation Lemmas

When a derivation lemma expresses transitivity, name it `trans` and tag with `@[trans]`.

**Do:** `Derives.trans : Translates A B → Transforms B C → Transforms A C` with `@[trans]`
**Don't:** Use non-standard names for transitive derivation lemmas that don't follow the `trans` naming pattern.

**Reference (PR 6385, multiple reviewers):**
> "`Derives.trans` should be the one tagged with `@[trans]`."

## Use Explicit Named Universe Parameters Over `Type _` / `Type*`

Named explicit universe parameters are preferred over anonymous `Type _` or implicit `Type*` annotations.

**Do:** `variable (R : Type u) (A : Type v)` with explicit universe names
**Don't:** `variable (R : Type _) (A : Type*)` — implicit/anonymous universes reduce readability

**Reference (PR 6385, eric-wieser):**
> "Named universes like `u v` are clearer than anonymous `Type _` in declaration signatures."

## Use `namespace` Over `open` When Defining Notation

When creating notation within a module, prefer `namespace` blocks over `open` statements for defining local notation.

**Do:** `namespace CFG` with `def transforms ...` then `end CFG`
**Don't:** `open CFG` for defining notation — `namespace` + explicit `end` is more contained

**Reference (PR 6385, alexjbest):**
> "`namespace CFG` should be used rather than `open CFG`."

## Use Dot Notation for Namespaced Projections in Public Lemmas

When a declaration is inside a namespace and has a projection-style name, use dot notation for clarity.

**Do:** `CFG.Derives.transforms` — the dot makes the namespace and projection explicit
**Don't:** Flattened or ambiguous projection names without namespace dot notation

**Reference (PR 6385, alexjbest):**
> "`CFG.Derives.transforms` is clearer with dot notation than alternatives."

## Universe Parameters: Explicit Named Over Anonymous `Type _`

Explicit named universe parameters should be used rather than `Type _` or `Type*` in function signatures.

**Do:** `def foo {R : Type u} [CommRing R] : ...` with named `u`
**Don't:** `def foo {R : Type*} [CommRing R]` — anonymous universes reduce clarity and make error messages harder to read

**Reference (PR 6385, eric-wieser):**
> "Named universes are preferred over anonymous `Type _` or `Type*`."

## Use Projection-Style Dot Accessors for Lemma Names on Typeclass Properties

When a lemma states a property of a term-level projection from a typeclass (e.g., `IsRegular X.pow n`), name it with the projection first and the property accessor second.

**Do:** `isRegular_X.pow n` — so downstream can project with `.left` / `.right` or chain via dot notation
**Don't:** `X_pow_isRegular n` — this buries the projection and makes dot-chaining awkward

**Reference (PR 6450, eric-wieser):**
> "This would be nice to state as `RightRegular (X^n)` (which is defeq) or similar... `isRegular_X.pow n` from which this result and the symmetric one is a single projection away (`.left` and `.right`)."

## Use `ker_eq_bot` Over `ker_eq_zero` for Kernel Equality Lemmas

When a lemma states that a kernel is trivial, prefer `ker_eq_bot` (consistent with `SetLike`-based structure APIs) over `ker_eq_zero`.

**Do:** `ker_eq_bot : ker g = ⊥`
**Don't:** `ker_eq_zero` when the structure API uses `⊥` notation

**Reference (PR 6447, riccardobrasca):**
> "The naming `ker_eq_bot` is preferred in mathlib's `LinearMap` API."

## `HasFiniteFibers`: Use a Structure, Not a Typeclass, Unless Inference Is Reliable

When defining a property like `HasFiniteFibers`, do not automatically make it a typeclass. Only use a class if the typeclass inference system can actually infer the property in practice.

**Do:** Define `HasFiniteFibers` as a structure or proposition. Make it a class only if you have concrete use cases where Lean can synthesize it.
**Don't:** Make every useful predicate a typeclass "in principle" when no instance-searchable evidence exists.

**Reference (PR 6449, ADedecker + YaelDillies):**
> "I would not have use cases for (binary) disjoint unions, but is it standard to include those as a part of API when a new general definition like this is made a class? ... Regarding making it a class, my question is more 'are there any cases where the typeclass system would actually have enough information to infer `HasFiniteFibersOn`?'"

## `nnnorm` Over `‖·‖ₙ` for Non-Negative Norm Notation

For notation representing a non-negative norm, prefer the `nnnorm` token over Unicode dot-over-bar notation.

**Do:** `‖x‖ₙ` (with `nnnorm` as the underlying token)
**Don't:** Other Unicode variants — `nnnorm` is the mathlib standard for non-negative norm notation

**Reference (PR 6487, joneugster):**
> "We denote the *spectral radius* is the supremum of the `nnnorm` (`‖·‖ₙ`) of elements in the spectrum."

## `coe_` Prefix for Coefficient Lemmas with `norm_cast`

Lemmas about coercion from a structure (especially to a set or carrier) should use the `coe_` prefix and carry both `@[simp, norm_cast]` attributes.

**Do:**
```lean
@[simp, norm_cast]
theorem coe_ofConvexCone (s : ConvexCone 𝕜 E) : ↑(ofConvexCone s) = s := Iff.rfl
```
**Don't:** Omit the `norm_cast` attribute on coefficient lemmas, or use non-standard prefixes.

**Reference (PR 6437, YaelDillies + eric-wieser):**
> "`coe_ofConvexCone` and `coe_ofConvexCone_symm` with `norm_cast` so that it's usable by `dsimp`."

## Docstring Spelling Must Match the Lean Identifier It Documents

When a docstring refers to a Lean identifier or notation, the spelling in the docstring must exactly match the identifier name.

**Do:** Use the same spelling in docstring and code (e.g., `binomial` in both places)
**Don't:** Use one spelling in the docstring and a different spelling in the Lean code

**Reference (PR 6425, eric-wieser):**
> "Do you mean `binomial`? You use one spelling in the docstring, but a different one everywhere else."

## Use Backticks for Lean Identifiers in Docstrings

When referencing a Lean identifier in a docstring, wrap it in backticks so it renders as code and links correctly in generated docs.

**Do:** `/-- The ideal of \`A ⊗[R] B\` generated by \`I\` is the image of \`I ⊗[R] B\`. -/`
**Don't:** Write identifier names without backticks in docstrings — they become plain text and unsearchable as code

**Reference (PR 6447, kbuzzard):**
> "I think the backticks make a (positive) difference in the API docs; there are several more of these below which probably should also be added."

## Canonical Structural Identity Lemmas Should Carry `@[simp]`

Canonical lemmas that state definitional identities for operations (e.g., `X * divX p + C (p.coeff 0) = p`) should be marked `@[simp]` so they participate in simplification.

**Do:** `@[simp] theorem X_mul_divX_add (p : R[X]) : X * divX p + C (p.coeff 0) = p`
**Don't:** Leave canonical identity lemmas without `@[simp]` when they are the intended normal-form equation

**Reference (PR 6428, ocfnash):**
> "`@[simp] theorem X_mul_divX_add (p : R[X]) : X * divX p + C (p.coeff 0) = p`"

## Use `nonZeroDivisorsLeft` / `nonZeroDivisorsRight` as `Submonoid` Types

For one-sided zero-divisor predicates, define `nonZeroDivisorsLeft` and `nonZeroDivisorsRight` as `Submonoid` types (not bare predicates), enabling use of `Submonoid.pow_mem` and related API.

**Do:**
```lean
def nonZeroDivisorsLeft (R : Type*) [Semiring R] : Submonoid R := ...
```
**Don't:** Define one-sided zero-divisor predicates as plain propositions without access to `Submonoid` API

**Reference (PR 6450, ocfnash + adomani):**
> "I propose introducing `nonZeroDivisorsLeft` and `nonZeroDivisorsRight` so that I can get this result via `Submonoid.pow_mem` which is essentially what you're suggesting."

## Use `toConvexCone_*` Naming for Lemmas About the Coercion to ConvexCone

Lemmas about the coercion from a refined structure to `ConvexCone` should use `toConvexCone_` as prefix, reserving `coe_` for lemmas about coercion to a `Set`.

**Do:** `toConvexCone_positive : ↑(positive 𝕜 E) = ConvexCone.positive 𝕜 E` — about the specific positive cone map
**Don't:** `coe_positive` when the lemma is about the coercion to `ConvexCone`, not to `Set`

**Reference (PR 6437, eric-wieser):**
> "I think this (and any other lemmas about `↑` that refer to `ConvexCone`) should be called `toConvexCone_positive` so that `coe_` can be reserved for the statements about coercion to a set."

## Use `k ≠ 0` Over `k_pos : 0 < k` When `NeZero` Is Not Needed

When stating existence theorems about `k : ℕ` where `k ≠ 0` suffices, prefer explicit `k ≠ 0` with `.bot_lt` transition over `NeZero` and `0 < k`.

**Do:** `theorem exists_ne_one_of_nontrivial (H : Subgroup G) [Nontrivial H] : ∃ a : G, a ≠ 1`
**Don't:** `theorem exists_ne_one_of_nontrivial (H : Subgroup G) (k_pos : 0 < k) : ∃ a : G, a^k ≠ 1` when `k ≠ 0` is sufficient

**Reason:** `k ≠ 0` avoids `NeZero` import and the `.bot_lt` transition. Lean 4 prefers `≠ 0` over `0 <` in existence premises. PR 6500.

## Explicit Universe Parameters Over Implicit/Anonymous

When a theorem or definition can be made universe-polymorphic, do so explicitly with named universe parameters rather than leaving them implicit or using `Type*`.

**Do:** `variable {n : ℕ} [NeZero n] [Fintype (Fin n)]` — explicit universe
**Don't:** Rely on implicit inference for universe polymorphism when explicit is straightforward

**Reference (PR 6500, tb65536):**
> "I think you should try to make everything universe polymorphic, if possible."

## `Nat.card` Alongside `Fintype.card` for Generalized Cardinality

When adding cardinality lemmas, provide both `Nat.card` versions (generalized) and `Fintype.card` versions (fintype-specific) when both instances are derivable.

**Do:** Add both `Nat.card (DihedralGroup n) = 2 * n` and `Fintype.card { p : DihedralGroup n × DihedralGroup n // Commute p.1 p.2 } = n * (n + 3)`
**Don't:** Only add `Fintype.card` versions when `Nat.card` generalization is straightforward

**Reference (PR 6502, eric-wieser):**
> "Can you state the fintype version too, for `Fintype.card { p : DihedralGroup n × DihedralGroup n // Commute p.1 p.2 }`?"

## Match `cast_eq_zero` Naming with `cast` Prefix for New Lemmas

When adding a new lemma about casting a natural number to a ring, use the `cast` prefix to match `cast_eq_zero`.

**Do:** `theorem charP_iff_cast (p : ℕ) : CharP R p ↔ (p : R) = 0`
**Don't:** `theorem charP_iff` without the `cast` prefix when the statement parallels `cast_eq_zero`

**Reference (PR 6516, eric-wieser):**
> "I'd be tempted to add a `cast` to this name to match `cast_eq_zero`."

## `_v` Spelling for Vertex-Related Identifiers

When naming objects related to a vertex in a graph, prefer the `_v` suffix spelling (enabling dot notation `v`) over longer forms.

**Do:** `commonNeighbors_v` or `walkLengthTwoEquivCommonNeighbors` enabling `.v` projection
**Don't:** `common_neighbors` or other non-dot-friendly spellings

**Reference (PR 6507, eric-wieser):**
> "I think the `_v` spelling is preferred (and there's movement towards making `v` by itself legal)."

## Name the General Form with Base Name; Specialized Versions Get Suffixes

When multiple versions of a lemma exist (e.g., `sum_subgroup_pow_eq_zero` for general and specific fields), keep the base name for the most general form and suffix the specialized versions.

**Do:** `card_zpowers_le (a : G) {k : ℕ} (k_pos : k ≠ 0)` — general form, `k ≠ 0` is sufficient
**Don't:** `card_zpowers_le' (a : G) (k_pos : 0 < k)` for a variant when the general form doesn't need `NeZero`

**Reference (PR 6500, ericrbg + riccardobrasca):**
> "also, I think we're preferring `k ≠ 0` and using `.bot_lt` to transition it where needed."

## `abbrev` Over `structure` for Thin Wrapper Types

When a definition is just a thin wrapper around another type (especially for category theory `IsKan` over `Limits.IsInitial`), prefer `abbrev` to avoid forcing structure nesting on users.

**Do:** `abbrev IsKan (t : LeftExtension f g) := Limits.IsInitial t`
**Don't:** `structure IsKan ... extends Limits.IsInitial ...` when no additional data is needed

**Reference (PR 6552, yuma-mizuno + joelriou):**
> "Maybe it is enough to just define `abbrev IsKan (t : LeftExtension f g) := Limits.IsInitial t`?"

## Use `Nat.card` Cardinality Version When `Fintype` Instance Is Unavailable

When adding a cardinality lemma, if the `Fintype` instance is not available or requires extra assumptions, provide a `Nat.card` version instead.

**Do:** Add `Nat.card (DihedralGroup n) = 2 * n` when fintype instance for `DihedralGroup n` is not readily available
**Don't:** Force a `Fintype` instance when it requires extra `[NeZero n]` that complicates the API

**Reference (PR 6502, tb65536):**
> "One issue is that if `n = 0`, then `DihedralGroup n` is infinite. I could add the lemma, but it would need a typeclass assumption on `n`."

## `_inj` Suffix for Operation Injectivity Lemmas

When a lemma states that an operation (e.g., `transpose`, `conjTranspose`) is injective, use the `_inj` suffix following the established pattern for `mulEquiv_inj`, `addEquiv_inj`, etc.

**Do:** `transpose_injective : Function.Injective (transpose : Matrix m n α → Matrix n m α)` + `@[simp] theorem transpose_inj {A B : Matrix m n α} : Aᵀ = Bᵀ ↔ A = B`
**Don't:** Omit the `_inj` theorem when `eq_iff` derivation is straightforward

**Reference (PR 6615, eric-wieser):**
> "Can we add `transpose_inj`? It's a one-liner using `transpose_injective.eq_iff`."

## `num_eq_zero` Follows `cast_eq_zero` Pattern for ℚ Lemmas

When adding a lemma about the numerator of a rational number equaling zero, use the `num_eq_zero` name to parallel the `cast_eq_zero` naming convention for other numeric casts.

**Do:** `@[simp] lemma num_eq_zero {q : ℚ} : q.num = 0 ↔ q = 0`
**Don't:** `numeral_eq_zero` or other non-standard names for this lemma

**Reference (PR 6638, eric-wieser):**
> "Should this be `num_eq_zero` to match `cast_eq_zero`?"

## `ker_fst` / `ker_snd` as Canonical Names for Kernel Projections

For kernel projection lemmas on product types, use `ker_fst` and `ker_snd` as the canonical names, with `SetLike.ext fun _ => (and_true/trues).symm` as the standard proof pattern.

**Do:**
```lean
@[simp] lemma ker_fst : ker (fst G G') = .prod ⊥ ⊤ := SetLike.ext fun _ => (and_true _).symm
```
**Don't:** Non-standard kernel projection names without the `ker_` prefix

**Reference (PR 6639, eric-wieser):**
> "`ker_fst` and `ker_snd` are the standard names with the `SetLike.ext fun _ => ...` pattern."

## `prodPrimeFactors` for Arithmetic Functions Involving Prime Factor Products

When defining an arithmetic function that computes a product over prime factors, use `prodPrimeFactors` as the canonical name.

**Do:** `def prodPrimeFactors [CommMonoidWithZero R] (f : ℕ → R) : ArithmeticFunction R`
**Don't:** `productPrimeFactors` or other non-standard compound names

**Reference (PR 6662, jcommelin):**
> "The consensus on Zulip was `prodPrimeFactors` as the canonical name."

## `Type*` in Variable Declarations Over `Type _`

When declaring universe-polymorphic variables, prefer `Type*` over `Type _` in the declaration body.

**Do:** `variable {α β ι M N : Type*}`
**Don't:** `variable {α β ι M N : Type _}`

**Reference (PR 6640, eric-wieser):**
> "Using `Type*` in `variable` is preferred over `Type _`."

## Dependent Function Patterns for Sum Types: `forall_sum_pi` / `exists_sum_pi`

For lemmas about dependent functions on `Sum α β` types, follow the `forall_sum_pi` / `exists_sum_pi` naming pattern.

**Do:**
```lean
theorem forall_sum_pi {γ : α ⊕ β → Sort*} (p : (∀ ab, γ ab) → Prop) :
    (∀ fab, p fab) ↔ (∀ fa fb, p (Sum.rec fa fb)) :=
```

**Reference (PR 6658, eric-wieser):**
> "Using `forall_sum_pi` and `exists_sum_pi` for these dependent-function-over-sum types."

## `a * b⁻¹` vs `a / b` in Names: Match the Algebraic Context

Use `a * b⁻¹` in lemma names for groups; use `a / b` for fields. Do not mix contexts.

**Do:** Group lemma uses `*` and `⁻¹`; field lemma uses `/`
**Don't:** Use `/` notation in group-only contexts where `*` and `⁻¹` are more natural

**Reference (PR 6640, eric-wieser):**
> "For groups, `a * b⁻¹` is more natural; for fields, `a / b` is appropriate."

## Use `Equiv` Suffix for Equivalence Constructions

When a construction produces an `Equiv` (bijection), name it with the `Equiv` suffix to signal its type.

**Do:** `antidiagonalEquivFin` — the name signals this is an `Equiv`-type construction
**Don't:** Names that hide the fact that the result is an equiv when it is

**Reference (PR 6728, eric-wieser):**
> "`antidiagonalEquivFin` is the right name for this construction."

## Use `liftOn`/`recOn` Constructor Documentation for New Inductive Structures

When introducing a new inductive structure with `liftOn`/`recOn` constructors, document what the constructor does in the docstring.

**Do:** Add a docstring comment for `liftOn`/`recOn` constructors explaining their behavior
**Don't:** Leave constructor behavior undocumented when the structure is non-trivial

**Reference (PR 6729, eric-wieser):**
> "Constructor docstrings for `liftOn`/`recOn` are important for usability."

## Avoid Embedding Hypothesis Variable Names as Semantic Tokens

When a lemma's statement uses distinctive hypothesis names, the lemma name should capture the *semantic property*, not the specific variable name.

**Do:** `append_singleton_append_inj_of_nmem` — the `nmem` captures the "not member" property
**Don't:** `append_singleton_append_inj_of_notin_x_or_notin_z` — embedding variable names (`notin_x`, `notin_z`) adds noise

**Reference (PR 6856, eric-wieser):**
> "Lemma names should not reference the names of their variables."

YaelDillies:
> "This part of the name is inferrable." — meaning not all variable references are prohibited, but names derived purely from variable names are.

## `coe` in Theorem Names Only When Genuinely Distinguishing

When a theorem lemma involves a coercion, only add `coe` to the name when it genuinely distinguishes it from a related lemma.

**Do:** `equiv_snd_eq_self` — clear without `coe`
**Don't:** `coe_equiv_snd_eq_self` — `coe` is noise when the statement is already clear

**Reference (PR 6899, ChrisHughes24):**
> "I prefer to leave it [without `coe`], because the `coe` in the name feels like noise to me."

**Counter-example where `coe` is useful:** When the same-base-name lemma exists for both a subtype equality and a coefficient equality, `coe` helps distinguish them.

## Put `det` Before Matrix Identifier in Determinant Theorem Names

When naming theorems about matrix determinants, put `det` before the matrix type/operation identifier.

**Do:** `det_vandermonde_add`, `det_matrixOfPolynomials`, `det_eval_matrixOfPolynomial`
**Don't:** `vandermonde_det_add`, `matrixOfPolynomials_det`

**Reference (PR 6893, Vierkantor):**
> "It's generally nicer to put the simpler expression on the right of the equals sign. Also, we usually write `det` before the matrix in theorem names."

## Use `ker` as Named API for `Filter.ker`

When a lemma is about the intersection of all sets in a filter, use `ker` as the canonical name (not `sInter_sets` or similar).

**Do:** `Filter.HasBasis.ker : l.ker = ⋂ (i) (_ : p i), s i` — thin wrapper giving a name to the concept
**Don't:** `Filter.HasBasis.sInter_sets : ⋂₀ l.sets = ...` — naming the bare intersection instead of the concept

The `ker` abbreviation (`def ker (f : Filter α) : Set α := ⋂₀ f.sets`) makes the concept of "kernel of a filter" first-class and nameable. Use the `ker` lemma naming pattern rather than direct `sInter` rewrites.

(PR 6965: `Filter.ker` added as a named abbreviation, `HasBasis.sInter_sets` renamed to `HasBasis.ker`)

## Preserve `#align` When Theorem Essence Is Unchanged

When a theorem's statement or name changes (e.g., parameter order), preserve the `#align` directive if the underlying theorem is essentially the same result.

**Do:** Keep `#align foo_bar_bar foo_bar_bar'` even after renaming
**Don't:** Delete `#align` when the theorem is essentially the same result, even if the statement changed

**Reference (PR 6875, fpvandoorn):**
> "I would still keep the `#align`." — even after the theorem statement was substantially reworked.

## `_pos` Suffix for Positive-Integer Theorem Versions

When a theorem has both a full-integer version and a positive-only version, the positive-integer variant should use the `_pos` suffix.

**Do:** `beattySeq_symmDiff_beattySeq_pos` — positive integers only
**Don't:** `beattySeq_symmDiff_beattySeq_positive` or other non-standard suffixes for the positive-only variant

**Reference (PR 7027, YaelDillies):**
> "Can you ensure that every statement is available both under `name` for the 'all of `Int`' version and `name_pos` for the `> 0` version?"

## `_eq` vs `_iff` Naming: Equality vs Biconditional

Lemmas that state an **equality** should use `_eq` (or `_eq_iff` for the bidirectional form). The `_iff` suffix is reserved for **propositional biconditional** lemmas (`↔`).

**Do:** `haarMeasure_eq`, `haarMeasure_eq_iff` — equality lemmas
**Don't:** `haarMeasure_iff` when the statement is an equality; `haarMeasure_eq` when it's a true biconditional

When in doubt: if the statement has `=` in the type, use `_eq`; if it has `↔`, use `_iff`.

**Reference (PR 7034, eric-wieser):**
> "I think `map_addHaar` might be a better name here, since the statement is `map _ (addHaar b) = _`."

## Convexity Lemma Variables: `0 < a`, `0 < b`, `a + b = 1`

For convexity, concavity, and related inequality statements, use `a`, `b` with conditions `0 < a`, `0 < b`, `a + b = 1` rather than `θ`-based naming.

**Do:** `lemma equiv_lemma {a b m : ℝ} (ha : 0 < a) (hb : 0 < b) (hab : a + b = 1) : ...`
**Don't:** `lemma equiv_lemma {θ : ℝ} (hθ : 0 < θ) (hθ' : θ < 1)` when `a + b = 1` is the natural structure

**Reference (PR 7040, YaelDillies):**
> "We rather use `0 < a`, `0 < b`, `a + b = 1` than `0 < θ`, `θ < 1`"

## `symmDiff` Token for Symmetric Difference of Sets

When naming theorems about the symmetric difference of sets, use the `symmDiff` token.

**Do:** `beattySeq_symmDiff_beattySeq_pos` — the symmetric difference of two Beatty sets
**Don't:** `beattySeq_symmetricDifference_beattySeq_pos` or other non-standard compound names

## `basisFun` Naming for Function-Based Basis Definitions

Basis definitions constructed from a function or index type should use `basisFun` as the canonical name.

**Do:** `EuclideanSpace.basisFun` — the standard basis for `EuclideanSpace`
**Don't:** `EuclideanSpace.basisPi` or other non-standard basis names

**Reference (PR 7037, eric-wieser):**
> "This basis already exists elsewhere... (it's effectively `LinearIsometryEquiv.refl`!)"

## `bif` for Bool-Result Conditionals; `if` for Propositions

Use `bif` when the result type is `Bool`; use `if` for propositions.

**Do:** `bif h then x else y` when result is `Bool`-valued
**Don't:** `if h then x else y` when the result type is `Bool`

**Reference (PR 7059, ADedecker):**
> "Should this whole proof use `bif` instead of `if`?"

## Make Arguments Implicit When Inferable from Other Hypotheses

When a hypothesis already mentions an argument (e.g., `hA : IsUnit A.det`), that argument can be made implicit using `{}`.

**Do:** `theorem matrix_determinant_lemma {A : Matrix m m α} (U : Matrix m n α) (V : Matrix n m α) (hA : IsUnit A.det)`
**Don't:** `theorem matrix_determinant_lemma (A : Matrix m m α) (U : ...) (V : ...) (hA : IsUnit A.det)` when `A` is deducible from `hA`

**Reference (PR 7086, mo271):**
> "Perhaps the argument `A` could be made implicit, since it is mentioned already in `hA`"

## Docstrings for Non-Obvious Lemma Statements

Lemmas with non-obvious or unusual statements should have docstrings explaining their meaning.

**Do:** Add docstring to `haarMeasure_eq` explaining what it states
**Don't:** Leave structurally unusual lemmas undocumented

**Reference (PR 7034, eric-wieser):**
> "I think this lemma could do with a docstring; the statement looks quite strange to me!"

## TODO Comments Should Record the Full Desired Statement

TODO comments for unimplemented features should record the complete desired result, not a vague note.

**Do:** `-- TODO: add the form det(A + uv^T) = det(A) + v^T * adj(A) * u`
**Don't:** `-- TODO: add matrix determinant lemma` (no mathematical content)

**Reference (PR 7086, eric-wieser):**
> "Can you update the TODO comment to include this statement?" — the full formula was requested.

## Use `Set.compl` and `Disjoint` for Complement and Disjointness

When stating results about set complement or disjointness, prefer the standard mathlib idioms `Set.compl` and `Disjoint` over ad hoc rewrites.

**Do:** `Disjoint (beattySet r) (beattySet' r.conjugateExponent)` — use the `Disjoint` relation
**Do:** `Set.compl (beattySet r)` — use `Set.compl` for complement
**Don't:** Custom set-theoretic complement rewrites or disjointness expressions that bypass the standard API

**Reference (PR 7027, tb65536):**
> "Can you instead phrase this in terms of `Set.compl`"
> "Can you instead phrase this in terms of `Disjoint`"

## `map_*` Prefix for Lemmas Whose Statement Leads with a Map

When a lemma's statement leads with a `map` operation (e.g., `map _ (addHaar b) = _`), name it with `map_` as prefix.

**Do:** `map_addHaar_eq`, `map_comp_haar`
**Don't:** `addHaar_map_eq` when the `map` appears first in the statement

**Reference (PR 7034, eric-wieser):**
> "I think `map_addHaar` might be a better name here, since the statement is `map _ (addHaar b) = _`."

## Adopt New Dot Notation When It Becomes Available

When a new dot-notation extension becomes available for a function family, update existing lemmas to use it. New dot notation improves readability and makes the API more consistent.

**Do:** Update lemma proofs to use new dot notation when it becomes available (e.g., use `Finset.centerMass_of_sum_add_sum_eq_zero` instead of the explicit form)
**Don't:** Keep old explicit forms when a cleaner dot notation is available in the same module

**Why:** Dot notation makes proof scripts more readable and consistent. As new dot notation is added to the library, update existing code to adopt it.

**Reference (PR 7298, YaelDillies):**
> "I would use `centerMass_of_sum_add_sum_eq_zero` instead of `Finset.centerMass_of_sum_add_sum_eq_zero`."

## Theorem Names About `FooBar x`: Lowercase First Token

When a theorem is about `FooBar x` (a binary relation or operation applied to an argument), the theorem name should use lowercase first token and camelCase for subsequent tokens.

**Do:** `point_of_LinesInter` → `point_of_linesInter`, `diffSide_of_B_B_Para`
**Don't:** `Point_of_LinesInter`, `DiffSide_of_B_B_Para`

**Rationale:** The first token is kept lowercase by convention; subsequent tokens follow camelCase. This matches the mathlib naming guide. Names that start with an acronym (e.g., `A ↔ B`) keep the acronym lowercase as a single token.

**Reference (PR 7300, eric-wieser):**
> "If a theorem is about `FooBar x`, it should have `fooBar` in its name not `foobar`. I think the naming guide explains this a little better than I have."
> "No, they should be `point_of_lineInter`; the first letter is kept lowercase. It's somewhat arbitrary, but it's what the style guidelines say, and following them makes things consistent."

## Name Lemmas After the Main Conclusion, Not an Intermediate Projection

When a lemma's conclusion mentions a concept `X`, name the lemma `X_*`, not `*_ofIntermediateProjection` if the intermediate projection is not the main subject.

**Do:** `changeLevel_eq_cast_of_dvd` when the conclusion is about `changeLevel`
**Don't:** `ofUnitHom_eq_changeLevel` when the conclusion is about `changeLevel`

**Rationale:** Users search for lemmas by the concept they want. If a lemma concludes `changeLevel χ = cast χ`, name it to surface `changeLevel`.

**Reference (PR 7320, MichaelStollBayreuth):**
> "The name of this lemma should refer to `changeLevel` instead of `ofUnitHom`."

## Use Named Accessor Over Numeric Projection in Lemma Names

When a structure has a field with a meaningful name, use that name (`.field`) in lemma names rather than a numeric projection (`.1`).

**Do:** `.dvd` accessor for divisibility lemmas
**Don't:** `.1` for the same accessor

**Rationale:** Named accessors improve readability and grep-ability. Numeric projections obscure meaning.

**Reference (PR 7352, MichaelStollBayreuth):**
> "maybe use `.dvd` in place of `.1` to improve readability."

## Add Both Directions When Adding a `simp` Lemma

When introducing a `simp` lemma for an equality or equivalence, consider whether the symmetric form is equally useful and add it in the same PR.

**Do:** Add `foo_eq_bar` and `bar_eq_foo` both as `simp` lemmas when both directions are used
**Don't:** Add only one direction when the other is equally natural

**Reference (PR 7337, eric-wieser):**
> "As you're making this `simp`, can you add the symmetric version too?"

## Avoid Using Backtick Code Blocks for Non-Lean Content

Use backtick code blocks only for Lean code. For mathematical expressions or prose, use `$...$` LaTeX or plain text.

**Do:** Write mathematical expressions inline with LaTeX: `$a \cdot b = b \cdot a$`
**Don't:** Wrap mathematical prose in `` `code` `` blocks when the content is not Lean syntax

**Reference (PR 7337, eric-wieser):**
> "I'm not a huge fan of using `` `code` `` blocks to display stuff that isn't lean code, especially here where it *is* lean code but means something different! Perhaps better to write it as $\LaTeX$?"

## Use `variable (x) in` Blocks for Local Explicit Parameters

When a parameter should be explicit in a group of lemmas but implicit elsewhere, use a `variable (x) in` block to set it explicitly for a local scope.

**Do:**
```lean
variable (f) in
theorem SameCycle.equivalence : Equivalence (SameCycle f) := ...
```
**Don't:** Make the parameter implicit everywhere and force callers to provide explicit type ascriptions

**Reference (PR 7353, eric-wieser):**
> "I think it make sense to make it an explicit parameter anyway, even without my golfing attempt."
> "`variable (f) in` theorem SameCycle.equivalence : Equivalence (SameCycle f) :="

## Source Attribution for Axiom Definitions

When defining axioms (or axiom-like typeclasses), cite the specific source in the module docstring and the typeclass docstring. This helps users understand provenance and verify against the original system.

**Reference (PR 7300, urkud):**
> "Do you use some specific book as the source for the list of axioms? If yes, then this should be mentioned both in the module docstring and in the typeclass docstring."

## Explicit Named Universe Parameters Over `Type _` / `Type*`

Named explicit universe parameters are preferred over anonymous `Type _` or implicit `Type*` annotations in declarations. The universe level for structure fields (`D : Type`) may legitimately stay as `Type` without `*` when the field is almost always a finite indexing type.

**Do:** `def ValuedCspTerm (D : Type*) (C : D → Type*) (Γ : ValuedCspTemplate D C) (ι : Type*) := ...`
**Don't:** `Type _` in declaration arguments where named universes are clearer

**Exception:** In structure fields, `D : Type` is acceptable when D is almost always a finite indexing type and adding universe polymorphism would make the structure depend on another universe unnecessarily.

**Reference (PR 7404, fpvandoorn):**
> "No, you should almost never use `Type` without a `*`. I fully agree with Eric here, you should use `Type*` by default."
> "The reason that `D : Type` in the structure is sort-of acceptable, is [universe dependency issue]."

## Avoid Autoimplicit Parameters with Single-Letter Names; Use Explicit Named Parameters

Autoimplicit parameters with single-letter names (e.g., `{m : ℕ}`) should be avoided in favor of explicit named parameters. Explicit parameters are the mathlib convention and are more readable.

**Do:** `lemma digits_of_two_le_of_pos {b : ℕ} (hb : 2 ≤ b) (hn : 0 < n) : Nat.digits b n = ...`
**Don't:** `lemma digits_of_two_le_of_pos {m : ℕ} (hm : 2 ≤ m) (hn : 0 < n)` when `b` is the canonical name for a base

**Reference (PR 7428, dwrensha):**
> "Moreover, currently `m` is an autoimplicit, which I think goes against general mathlib style."

## No Underscores in Definition Names; Only in Lemma Names

The naming convention reserves underscores for lemma names. Definition names should not contain underscores.

**Do:** `def quotientEquivClasses` — no underscore
**Don't:** `def classes_equiv_quotient` — underscore in definition name

**Reference (PR 7444, eric-wieser):**
> "The naming convention is to not use `_` in function names (only for theorems)."

## `Similar` Over `Similarity` for Predicate Names

When naming a predicate on families of points (analogous to `Congruent`), prefer `Similar` over `Similarity`.

**Do:** `def Similar` as the predicate name, `Similarity` as the module title
**Don't:** `Similarity` as the predicate name when `Similar` is available

**Reference (PR 7479, JovanGerb):**
> "I would prefer to call this `Similar`, analogous to `Congruent` (because we say two triangles are congruent/similar)."

## Use `Optimal` (Adjective) Over `Optimum` (Noun) for Solution-Type Names

When naming lemmas about optimal solutions, prefer `OptimalSolution` (adjective) over `OptimumSolution` (noun). `Optimum` is typically a noun meaning "the best achievable result"; `Optimal` is the adjective form.

**Do:** `def OptimalSolution {Γ : ValuedCsp D C} {ι : Type*} (x : ι → D) : Prop`
**Don't:** `def OptimumSolution` when the adjective form is available

**Reference (PR 7404, fpvandoorn):**
> "`Optimum` is usually used as a noun."

## Name Lemmas After the Conclusion, Not the Hypothesis

When a lemma's conclusion mentions a concept `X` and its hypothesis mentions an intermediate projection `Y`, name the lemma `X_of_Y`, not `Y_X`. The name should front-load the conclusion, not the hypothesis.

**Do:** `isPrime_of_maximally_disjoint` — conclusion is `IsPrime`, hypothesis is `maximally_disjoint`
**Don't:** `maximally_disjoint_isPrime` — buries the conclusion

**Reference (PR 7460, Vierkantor):**
> "The lemma should be named after what it concludes, not what it assumes."

## `val_eq_zero.not` Over Adding a `val_ne_zero` Lemma

For `ZMod n`, when `val_eq_zero` exists, `a.val ≠ 0 ↔ a ≠ 0` follows by `.not`. Avoid adding a separate `val_ne_zero` lemma when the negating direction is trivial.

**Do:** `val_eq_zero.not` — `val_ne_zero` is redundant
**Don't:** Add a dedicated `val_ne_zero` lemma when `val_eq_zero.not` suffices

**Reference (PR 7424, eric-wieser):**
> "`val_eq_zero.not` is sufficient."

## Universe Polymorphism for Typeclass-Directed Definitions

When a definition is directed by a typeclass (e.g., `Arity`), universe polymorphism may be needed for it to work as a drop-in replacement.

**Do:** Ensure the definition is universe-polymorphic when it must unify with a typeclass parameter
**Don't:** Use `Arity` (which has a specific universe) without generalizing when the definition needs to work with arbitrary type parameters

**Reference (PR 7404, eric-wieser):**
> "I think you might need the universe polymorphism for it to work as a drop-in replacement."


## Use Noun Form (`Shatter`) for Structure Names, Verb Form (`Shatters`) for Relations

When naming structures or relations, distinguish between the noun form (for the structure/object) and the verb form (for the action/relation). `Shatter` is a noun referring to the structure; `Shatters` would be a verb for the shattering relation.

**Do:** `Shatter` — noun form for the shattering structure
**Don't:** `Shatters` — verb form doesn't fit the mathematical concept being named

**Rationale:** Using the correct grammatical form makes names more readable and consistent with mathematical terminology conventions.

**Reference (PR 7524, eric-wieser):**
> "`Shatter` (noun) not `Shatters` (verb)."

## Conclusion-First Naming: `.of_` Pattern for Hypothesis-as-Conclusion

When a lemma's conclusion is the main predicate and the hypothesis is the enabling property, use the `.of_` pattern to put the hypothesis first.

**Do:** `IsNowhereDense.of_isClosed_null` — lemma concludes `IsNowhereDense` from `IsClosed` + null hypothesis
**Don't:** `isClosed_null_of_isNowhereDense` — hypothesis-first naming hides the conclusion

**Also:** When the property (`IsOpen`, `IsClosed`) is central to the lemma's purpose, include it in the lemma name even if it would normally be inferrable.

**Reference (PR 7640, sgouezel/urkud):**
> "The naming convention rather starts with the conclusion, and names relevant assumption after `of`."
> "If you rename your lemma like this: `IsNowhereDense.of_isClosed_null` then it'll be possible to write `.of_isClosed_null _ _` when Lean expects a proof of `IsNowhereDense _`."

## Explicit Reference to Library Notes for `no_index` Cases

When a lemma uses `no_index` and a library note exists explaining the convention, reference it explicitly in the PR or comment.

**Do:** Reference `no_index` library note when adding lemmas that use the annotation
**Don't:** Add `no_index` without understanding why or referencing the convention

**Reference (PR 7660, eric-wieser):**
> "Do you think it makes sense to reference the no_index library note for each of these?"

## Explicit Universe Names Over `Type*` When Already Named in the File

When a file already uses explicit universe names (e.g., `uα uβ uι uπ`), prefer those over `Type*`. `Type*` is a good compromise when universes aren't already named, but explicit names are clearer when they're already in scope.

**Do:** Use explicit universe names like `uα uβ uι uπ` when they are already used in the file
**Don't:** Replace explicit named universes with `Type*` when the file already went to the effort of naming them

**Reference (PR 7638, eric-wieser):**
> "`Type*` is a great compromise for when you're feeling lazy, but if files already go to the effort of naming universes manually, I'd argue that replacing them with `Type*` is a regression."

## Include Property Name (`IsOpen`, `IsClosed`) in Lemma Name When It Is Central

When a lemma's statement features a property like `IsOpen` or `IsClosed` prominently, include it in the lemma name even if it might seem redundant.

**Do:** `isClosed_and_discrete_iff` — `IsClosed` is in the name
**Don't:** `open_and_discrete` — the property name is missing

**Reference (PR 7628, ocfnash):**
> "I recognise that when splitting a large file it is best to keep any ancillary changes to an absolute minimum but perhaps here we could make an exception and use carrier types that are consistent with the `cofinite_cocompact` above."

## `mono` for Monotone Version Naming; Match Existing API

When adding monotone versions of lemmas, use `mono` as the suffix to match the established API convention.

**Do:** `filterMap_mono` — monotone version following the established `Finset`/`Multiset` API
**Don't:** `filterMap_superset` — inconsistent with the established `mono` naming pattern

**Reference (PR 7672, fpvandoorn):**
> "I significantly prefer the `mono` naming scheme. However, since that would make it inconsistent with the `Multiset` version, feel free to keep it as is."

## Use `comp₂` for Curried Composition Lemma Names

When a lemma is about curried two-argument composition, use `comp₂` in the name to match the `AnalyticAt.comp₂` API.

**Do:** `AnalyticAt.comp₂` — clean name for curried two-arg composition
**Don't:** `AnalyticAt.comp₂_curried` — redundant, `comp₂` already indicates the curried form

**Reference (PR 7677, sgouezel):**
> "The canonical name per our naming conventions would be `AnalyticAt.comp₂`."

## `mk_eq_zero` — Canonical Name for `Cardinal.mk` Zero Case

When a lemma states `#α = 0 ↔ IsEmpty α`, name it `mk_eq_zero`. This is the established canonical name in mathlib's Cardinal library.

**Do:** `mk_eq_zero : #α = 0 ↔ IsEmpty α`
**Don't:** Invent new names like `card_eq_zero` or `mk_zero` for the same statement

**Reference (PR 8202, YaelDillies):** "Oh you're right. `mk_eq_zero`." — established name confirmed by reviewer

## `apply_eq`/`apply_ne` Suffixes for Projection Lemmas

For structure projection lemmas involving equality or inequality of indices, use `apply_eq`/`apply_ne` suffixes. These form a consistent family: `one_apply_eq`, `charmatrix_apply_ne`, `stdBasisMatrix.apply_same`, `scalar_apply_ne`, etc.

**Do:** `diagonal_apply_eq`, `charmatrix_apply_eq`
**Avoid:** `diagonal_eq_of_apply`, `scalar_ne_of_apply` — inconsistent with the established family

**Reference (PR 8115, Vierkantor):** "I would even argue for making this a `@[simp]` lemma. Also because many of the specializations of `diagonal` also have this `apply_eq` and `apply_ne` variation."

## `alias ⟨_, Name⟩` for Forward Direction of `_iff` Lemmas

When attaching a canonical name to the forward direction of an `_iff` lemma, use `alias ⟨_, Name⟩ := iff_lemma`.

**Use:** `alias ⟨_, arg_mul⟩ := arg_mul_eq_add_arg_iff` — gives the forward direction a clean accessible name
**Avoid:** Adding a separate manually-proved lemma when `alias` covers the forward direction with the `⟨_, ...⟩` pattern

**Pattern:** `alias ⟨constructor, canonicalName⟩ := iff_lemma_name`
**Why:** The `⟨_, ...⟩` pattern creates a constructor-style alias for the forward direction of an iff, giving it a clean dot-notation name.

**Reference (PR 8346, j-loreaux):**
> "I think it should instead be: `alias ⟨_, arg_mul⟩ := arg_mul_eq_add_arg_iff`"

## `protected alias` for Theorem Aliases with Projection Names

When creating aliases for theorems that share a name with a structure projection, use `protected alias` to prevent shadowing.

**Format:** `protected alias ⟨constructor_form, _⟩ := <existing_name>`

**Pattern:**
```lean
protected alias ⟨_, Nonempty.sym2⟩ := sym2_nonempty
```

**Rule:** `protected` prevents the alias from shadowing the projection in `#print`. Use the `⟨_, _⟩` pattern when the alias needs a constructor-style name.

**Reference (PR 8211, YaelDillies):** "Can you fix it while you're here. `protected alias ⟨_, Nonempty.sym2⟩ := sym2_nonempty`"

## Instance Names: `<Type>.inst<InstanceType>` Convention

Instance names should follow the `<Type>.inst<InstanceType>` pattern for discoverability.

**Do:** `Sym2.instFintype`, `Prod.instInhabited`
**Don't:** `Sym2.fintypeInstance` or `inhabited_Prod` — inconsistent with the established convention

**Reference (PR 8211, YaelDillies):** "`instance Sym2.instFintype [Fintype α] : Fintype (Sym2 α) where` is the convention as I've understood it."

## Rename `Prod` to `×` is `Prod`, Not `Mul` in Product Contexts

When referring to the product type's constructor in docstrings or comments, use `Prod` (capitalized), not `Mul`. `×` is the notation; `Prod` is the identifier.

**Do:** "The type is `Prod α β` (notation `α × β`)"
**Don't:** "The type is `Mul α β`" when referring to the product

**Reference (PR 8117, alreadydone):** "Please rename this: × is called `Prod`, not `Mul`."

## Avoid Unnecessary Lambdas in Theorem Statements Intended for Rewriting

Do not include unnecessary `fun` lambdas in theorem statements that are meant to serve as rewrite rules. Every lambda creates a barrier: `rw` cannot match inside lambdas, and `convert` fails when lambdas appear in rewrite-path lemmas.

**Do:** State theorems without unnecessary lambdas so they can be used as rewrite rules
**Don't:** Wrap intermediate expressions in `fun` when the lemma is intended to be applied with `rw` or `convert`

**Why:** A lemma like `∀ {I J : Type*} [CommRing I] [CommRing J], (∃ x, I →+* J) ↔ ...` cannot be used with `rw` if it contains an intermediate lambda that `rw` can't look through. Removing the lambda makes the lemma a proper rewrite rule.

**Also:** Even when a lambda seems "natural" for the statement, consider whether the theorem will be used for rewriting. If it will be, remove the lambda.

**Reference (PR 8522, kim-em):**
> "This PR removes unnecessary lambda in theorem statements. We want to be able to `rw` by these lemmas."

**Reference (PR 8522, kmill):**
> "we can't remove the lambda in theorems we want to rewrite by, as then `rw` can't use them when lambdas appear"
> "No, even just those lemmas cause problems with `convert`. Sad."

## Keep Potentially Ambiguous Names Qualified

When unqualifying names would make semantics depend on local `open` context, keep explicit qualification.

**Do:** Keep forms such as `Set.univ`, `Set.range`, or fully-qualified `prod` APIs when ambiguity is plausible.
**Don't:** Apply broad qualification-removal sweeps that make readers guess which namespace a name came from.

**Rationale:** This improves readability across refactors and avoids extra elaborator branching over many candidate constants.

## Name Predicate-Driven Lemmas for Dot Notation

When a lemma is meant to be used from a predicate hypothesis, place it under that predicate namespace to support dot notation.

**Do:** Use names like `Odd.eval_neg`, `Even.eval_neg`, `Odd.toUnitHom_eval_neg_one`.
**Don't:** Keep free-floating names that hide the predicate receiver and make dot-notation use awkward.

**Rationale:** Predicate-namespaced lemmas make call sites more discoverable and align with review preferences in algebraic APIs.

## Reserve `sum` Tokens for Aggregate-Sum APIs

In lemma names, use `sum` tokens only for true aggregate sums (`Finset.sum`, `List.sum`, etc.), not ordinary binary addition.

**Do:** Use names such as `val_add_eq_of_add_lt` for binary `+` lemmas on `Fin` values.
**Don't:** Introduce `...sum...` tokens for lemmas whose statements are about plain binary addition.

**Rationale:** Overloading `sum` for non-aggregate arithmetic makes search and naming conventions ambiguous.

**Reference (PR 8960, Command-Master):**
> "`sum` is for sums of sets/lists/etc."

## Prime-Suffix Rules Must Match Existing Family Semantics

In established lemma families, prime suffixes should only be added where the family convention requires them.

**Do:** Apply prime-suffix renames only to declarations whose semantics match the family's prime-token convention.
**Don't:** Rename sibling lemmas in bulk when the family convention distinguishes them (for example, renaming both `smul_prod` and `smul_sum` together).

**Reference (PR 8936, eric-wieser):**
> "The rule is that lemmas about multiplicatively-distributive actions get the prime."

## Batch 92 Signals: Dot-Notation and Constructor Naming

When a small proof-golf or cleanup PR introduces/renames lemmas, reviewers still expect discoverable API naming.

**Do:** Prefer names that align with existing searchable families and dot-notation usage (for example `BddAbove.mul`, `singleton_smul`).
**Don't:** Keep ad hoc names that are locally readable but hard to discover from established API patterns.

**Reference (PR 9201, PR 9205):** reviewer requests aligned naming with existing set/pointwise and dot-notation conventions.

## Batch 92 Signals: Unusual Assumptions Need Name+Doc Support

Lemmas with non-obvious strong assumptions need stronger naming/doc support than namespace context alone.

**Do:** Add clarifying docstrings and, when needed, more descriptive names for the assumption regime.
**Don't:** Assume namespace alone is enough disambiguation when assumptions are mathematically unusual.

**Reference (PR 9203, eric-wieser):** discussion around `AffineIndependent.convexHull_inter` assumptions/doc clarity.

## Align New Lemma Names with Adjacent API Families

When adding lemmas around an established operation family (for example `update`/`erase`), match nearby canonical naming tokens and orient equalities for searchability.

**Do:** align with existing neighbors (`Function.update_*`, `Finset.erase_*`) and keep rewrite direction discoverable (`erase_eq_update_zero` plus companion lemmas).
**Don't:** introduce isolated names or opposite-direction naming that hides the lemma from users searching family tokens.

**Reference (PR 9316, eric-wieser):** naming converged through discussion around `erase_eq_update_zero`, `update_erase_eq_update`, and `erase_update_eq_erase`.


## Prefer Canonical `le`/`lt` Direction Tokens Over `ge`/`gt` Variants

For inequality-family lemma names, prefer canonical `le`/`lt` orientation tokens even when the natural-language statement is read as "greater-than".

**Do:** names like `one_half_le_sum_primes_ge_one_div` that expose the canonical inequality direction token for searchability.
**Don't:** introduce sibling names centered on `ge_half`/`gt_*` wording when they fragment the existing family.

**Rationale:** reviewers consistently optimize for grep/discoverability over prose order. Keeping one canonical orientation reduces duplicate aliases and rename churn.

**Reference (PR 9313, alexjbest):** reviewer requested `half_le` naming over `ge_half`-style wording.

## Keep Noun Forms Matched to Standard Mathematical English

When introducing a new notion, declaration names and nearby docs should use the standard noun form used in existing families.

**Do:** prefer noun forms like `linearDisjointness` / `linearDisjoint_*` that match established mathematical phrasing and sibling APIs.
**Don't:** mix adjective phrases and ad hoc nouning that drift from established family terminology.

**Reference (PR 9651, alreadydone):** review requested consistent noun-form naming around linear disjointness.

## Keep Backward-Compatible Aliases When Compressing Long Names

Rename cleanups that shorten unwieldy names should preserve migration paths when old names are still useful and not dangerously ambiguous.

**Do:** keep selected old names as aliases when reviewers explicitly request compatibility retention.
**Don't:** delete all legacy names in one sweep after introducing shorter canonical names.

**Reference (PR 9904, YaelDillies):**
> "Could you keep `mul_lt_mul_of_pos_of_nonneg`/`mul_lt_mul_of_nonneg_of_pos` as aliases of the new names?"

## Put the More Complicated Side on the Left in `_iff` Lemmas

When one side of an equivalence is syntactically more complicated or less canonical, put that side on the left and normalize toward the simpler side.

**Do:** `theorem neg_mem_ball_zero {r : ℝ} {x : E} : -x ∈ ball p 0 r ↔ x ∈ ball p 0 r := ...`
**Don't:** orient the lemma so the canonical/simple side is on the left and the transformed side is on the right.

**Rationale:** this keeps rewrite direction aligned with canonical normal forms and improves discoverability of the "simpler target" shape.

**Reference (PR 10119, urkud):**
> "The \"more complicated\" expression should be on the left."

## Anonymous Dot Notation as Underused Proof Pattern

Anonymous dot notation can simplify proofs but is underused.

**Do:** Use `· exact h` or `· simp [h]` in proof blocks
**Don't:** Overuse when it doesn't shorten the proof

**Reference (PR 9436, alreadydone):**
> "Several missed opportunities to use the anonymous dot notation throughout the file."

## Special-Case Lemmas Alongside Main API

When adding main API lemmas, add special-case variants like `period_one`, `period_inv` alongside.

**Do:** Add both general and special-case lemmas (`period_one`, `period_inv`) in the same PR
**Don't:** Omit special-case lemmas that downstream users will need

**Reference (PR 9490, Vierkantor):**

## `to_additive` on Doc Comment Annotations

`to_additive` can be applied to doc comment annotations.

**Reference (PR 9490, Vierkantor):**

## Constructor Naming: `Of` Preferred over `From`

For constructor-style definitions that build a structure from data, prefer `of_*` naming over `from_*`.

**Do:** `LaurentSeries.ofForallLtEqZero`
**Don't:** `LaurentSeries.fromForallLtEqZero`

**Reference (PR 9574, urkud):**
> "We usually use `Of`, not `From`."

## Uppercase Type-Level Predicates

Type-level predicates like `IsPWO`, `toBCF` use all-caps acronyms, not camelCase.

**Reference (PR 9581):**
> Acronym capitalization: `toBcf` → `toBCF`

## Dual Lemmas for Symmetric Theorems

When adding a theorem about `BddBelow`, also add the dual `BddAbove` version via `h.dual.*` before merge.

**Do:** Add both `BddBelow.wellFoundedOn_lt` and `BddAbove.wellFoundedOn_gt`
**Don't:** Leave only one direction of a symmetric theorem

**Reference (PR 9574, urkud):**
> "Please add the dual lemma `BddAbove.wellFoundedOn_gt` (you can prove it by `h.dual.wellFoundedOn_lt`)."

## Dot Notation Name Inference

Name lemmas to match what Lean 4 dot notation would infer. For example, `MeromorphicOn.id` works with dot notation.

**Reference (PR 9621, sgouezel):**
> "With the new dot notation in Lean 4, this kind of lemma should be named `MeromorphicOn.id`"

## `_naturality` Suffix for Natural Transformation Theorems

Use `_naturality` suffix for theorems about natural transformation behavior.

**Reference (PR 9638, jcommelin):**

## Numbered Suffixes `t₁, t₂` over Primed `t, t'`

In topology and mathematical contexts, `t₁, t₂` (subscript) preferred over `t, t'`.

**Reference (PRs 9671, 9673, YaelDillies+sgouezel):**
> "I prefer the latter" — numbered suffixes over primed variants

## "One Operation = One Atom" Naming

Single-function compound operations should be one token, not underscore-split. Pragmatic position: don't block PRs on naming inconsistency mathlib already has.

**Reference (PR 9619, YaelDillies):**
> "It's one operation, so should be one atom... don't block this PR on a naming decision mathlib isn't consistent about"

## Theorem Name Must Include Key Operation

When a lemma's whole point is about a particular operation, that operation must appear in the name.

**Reference (PR 9635, ocfnash):**
> "Given that the whole point of this lemma is to obtain a `finsum`, I think it should appear in the name"

## No `.carrier`; Use Coercion to Set Instead

Never use `.carrier` to access the underlying set of a structure — use the coercion to `Set` instead.

**Reference (PR 9718, eric-wieser):**
> "you should never write `.carrier`, but should write a coercion to a `Set` instead"

## `LeftInverse` over `RightInverse` for Injectivity

`LeftInverse` is more idiomatic than `RightInverse` for proving injectivity — `RightInverse.injective` is a wrapper.

**Reference (PR 9718, eric-wieser):**

## No Primed Names for Canonical Definitions

Only use primed names (`def map'`) for non-canonical variants. Canonical definitions should not be primed.

**Reference (PR 9718, eric-wieser):**
> "I don't think this should be primed"

## `foo_iff` Naming: Map on Left for Simp

For `Iff` lemmas, put the map on the left and use `*_iff` suffix — this also makes it a good `simp` lemma.

**Reference (PR 9718, eric-wieser):**
> "`foo_iff` is how statements of the form `Foo ↔ Bar` are named... putting the `map` on the left also makes this a nice `simp` lemma"

## Numeric Literals: `one`/`two_inv` over `1`/`2` in Names

Prefer word-based names like `one`, `two_inv` over numeric literals `1`, `2` in lemma names.

**Reference (PR 9734, kim-em+dupuisf):**
> "`half` by itself is the operation of dividing by two, `one_half` for `1/2`, `two_inv` for `2⁻¹`"

## Remove Redundant Namespace Suffixes

If a name is already in a namespace, don't repeat the namespace concept in the suffix.

**Reference (PR 9712):**
> `isVonNBounded_basis_iff` → `isVonNBounded_iff` (basis already in namespace)

## `mem_of_eqOnSource'` Naming Pattern

Structure field membership lemmas should use `mem_of_*` pattern rather than `eq_on_source'`.

**Reference (PR 9800, YaelDillies):**
> "Should we rename `eq_on_source'` to `mem_of_eqOnSource'`?"

## `NeZero n` over `n+1`

When defining bounded order on `Fin`, prefer `[NeZero n]` constraint over forcing `n+1`.

**Reference (PR 9809):**

## `a ≠ 1` over `1 < a` for Composable Inequality

Use `a ≠ 1` over `1 < a` for composable inequality (use `.ne'` accessor).

**Reference (PR 9901, dupuisf):**
> "`a.natAbs ≠ 1` and `a ≠ 1`" over `1 < a`

## Theorem Names Must Be Discoverable

Theorem names should be discoverable — avoid internal variable names like `bounded` as lemma names.

**Reference (PR 9943, alexjbest):**

## `∃ a, y = f a` Orientation Preference

Prefer `∃ a, y = f a` over `∃ a, f a = y` — result on the left.

**Reference (PR 9962):**

## `of_finite` Suffix Convention

`of_finite` is the standard suffix for finite-type constructions.

**Reference (PR 9963):**

## `⊆` vs `≤` Distinction (Set vs Submodule)

Use `⊆` for sets, `≤` for submodules — they are not interchangeable.

**Reference (PR 10017):**

## `Type*` over `Type _`

Prefer `Type*` (explicit universe) over `Type _` (implicit).

**Reference (PR 10000):**

## `normal_X` Naming over `is_normal_X`

Use `normal_X` naming convention for normal-subgroup theorems, not `is_normal_X`.

**Reference (PR 10024):**

## `_neg_mem` over `_symmetric` for Negation Lemmas

Use `_neg_mem` over `_symmetric` for lemmas of form `(-x ∈ S) ↔ (x ∈ S)`.

**Reference (PR 10024):**

## `*_nhds_zero_*` over `*_nhds_0_*`

Use word "zero" (`*_nhds_zero_*`) not digit (`*_nhds_0_*`).

**Reference (PR 10077):**

## `underscore-internal-cap` Naming for Internal Structures

Internal structures with underscores use capitalized segments: `Comon_EquivMon_OpOp`.

**Reference (PR 10088, joelriou):**

## `coe_` Prefix for Coercion Projection Lemmas

Use `coe_` prefix for coercion projection lemmas.

**Reference (PR 10016):**

## Avoid `.1`/`.2` Projection Notation — Use Full Field Names

**Reference (PR 10147):**

## Don't Use "volume" When No Volume Measure Is Involved

**Reference (PR 10141):**

## `pow` vs `iterate` Naming — Check for Existing Lemmas First

Confusing naming hides existing lemmas.

**Reference (PR 10158):**

## `def` Names: Lowercase for Prop, Uppercase for Types

**Reference (PR 10158):**

## Dot-Notation Naming for Lemma Direction Suffixes

When using dot notation, prefer `foo.of_add_left` over `foo.left_of_add`.

**Reference (PR 10135, YaelDillies):**
> "The difference between `left_ne_zero_of_mul` and here is that we have access to dot notation here"

## `protected` on Dot-Notation Lemmas

Lemmas intended primarily for dot-notation access should be `protected` to signal design intent.

**Reference (PR 10216, j-loreaux):**
> "when lemmas are intended for dot-notation access, they should be `protected`"

## Dot-Notation Namespace over `_root_` Lemmas

Prefer dot-notation namespace access over `_root_` lemma references.

**Reference (PR 10268, sgouezel):**

## Name Lemmas by Actual Operation, Not Surface Coercion

**Reference (PR 10252):**

## `_inj` Suffix for `Function.Injective` Lemmas

Lemmas proving `Function.Injective` should use the `_inj` suffix.

**Reference (PR 10314, sgouezel):**

## Remove Unnecessary Qualifiers from Names

Reviewers push back on superfluous qualifiers in lemma names.

**Reference (PR 10314, sgouezel):**

## `n+1` over `n.succ` for Consistency

Prefer `n+1` over `n.succ` for consistency with surrounding code.

**Reference (PR 10318, Ruben-VandeVelde):**

## Prefer `Pow` / `GPow` Typeclass over `HasPow R ℕ`

Prefer bundled `Pow` typeclass over unbundled `HasPow` with explicit exponent type.

**Reference (PR 10406, 奝):**
