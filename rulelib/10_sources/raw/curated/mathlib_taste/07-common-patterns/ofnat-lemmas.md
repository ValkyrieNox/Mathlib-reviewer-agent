# `ofNat` Lemmas

## Add Alongside `natCast` Lemmas

When adding number-cast lemmas for a new algebraic structure, add both `natCast` and `ofNat` versions in paired form.

**Pattern:**
```lean
@[simp] theorem ofNat_re (n : ℕ) [n.AtLeastTwo] : (ofNat(n) : ℍ[R,c₁,c₂,c₃]).re = ofNat(n) := rfl
@[simp] theorem natCast_re (n : ℕ) : (n : ℍ[R,c₁,c₂,c₃]).re = n := rfl
```

Both directions must have simp lemmas for smooth casting behavior.

## Use `Nat.cast` for Non-Literal Naturals

When casting non-literal naturals, use `Nat.cast`-style forms.

**Do:** Write casts for variables and expressions with `Nat.cast`-compatible forms.
**Don't:** Invoke `ofNat` on non-literal terms in theorem statements or proofs.

## `no_index` Around `OfNat.ofNat` — Standard Comment and Workaround

When a lemma's LHS uses `OfNat.ofNat` with `no_index` to prevent universal matching, add a standard comment block and a TODO explaining why `@[simp]` is withheld.

**Pattern:**
```lean
-- See note [no_index around OfNat.ofNat]
--
-- TODO: This lemma needs to be `@[simp]` for confluence in the presence of `CharP.cast_eq_zero` and
-- `Nat.cast_ofNat`, but with `no_index` on its entire LHS, it matches literally every expression so
-- is too expensive. If lean4#2867 is fixed in a performant way, this can be made `@[simp]`.
--
-- @[simp]
theorem CharP.ofNat_eq_zero [AddMonoidWithOne R] (p : ℕ) [p.AtLeastTwo] [CharP R p] :
    (no_index (OfNat.ofNat p : R)) = 0 :=
  cast_eq_zero R p
```

**Rule:** The issue is that `no_index (OfNat.ofNat p)` on a bare numeral still matches every numeral expression. The `no_index` prevents the elaborator from instantiating the implicit `AtLeastTwo` proof differently for each occurrence. When `@[simp]` on such a lemma causes `simpNF` to report universal matching, withhold `@[simp]` and document with a TODO pointing to the relevant lean4 issue.

**Reference (PR 8006, fpvandoorn):** "This seems like a bad simplification rule, since this simplification rule tries to match against every subexpression"

**Reference (PR 8006, eric-wieser):** `CharP.ofNat_eq_zero` — the lemma needed `no_index` because the bare numeral LHS was too general
