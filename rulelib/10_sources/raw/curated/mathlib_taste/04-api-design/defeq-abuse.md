# Defeq Abuse

## Avoid Defeq Between Structurally Different Types

Do not rely on definitional equality between types that are structurally different.

**Do:** Give newtypes an explicit constructor (e.g., `Language.mk`)
**Don't:** Use `Language := Set` and rely on defeq to make them interchangeable

**Why:** Defeq between structurally different types is brittle — elaborator changes can break defeq judgments, and the types are not actually interchangeable.

## Do Not Force Defeq Between Non-Comparable Instance Paths

When two instance paths are not comparable in the hierarchy, do not force them to commute globally.

**Do:** Restate hypotheses at the required class level or choose local instance assumptions explicitly in the affected proof or metaprogram branch.
**Don't:** Add global hierarchy hacks to pretend unrelated instance paths are definitionally equal.

## Prefer Native Arrow-Type Instances Over Defeq Re-Encodings

When category infrastructure already provides an instance on arrow types, use it directly.

**Do:** Work with the existing instance on `a ⟶ b` and adapt local notation or lemmas around that instance.
**Don't:** Re-encode the same hom type through defeq aliases to force category inference.

## Avoid Defeq via Arrow Type in Structure Parameters

Defining a structure as `def Equiv.setOrderIso (e : α ≃ β)` where the type of `e` is given as an arrow type is defeq abuse — it relies on the fact that `Equiv` unfolds to a function arrow type in certain contexts.

**Do:** Define separate structures that respect definitional equality rather than relying on the `Equiv` arrow type to stand in for the order-isomorphism type.
**Don't:** Use `α ≃ β` as a parameter type when the intent is to use it as an order isomorphism

**Rationale:** When `Equiv` is used as a type-level arrow, Lean's definitional equality may not preserve the intended structure. The `setImage` approach via `Function.Embedding.setImage` is defeq-clean.

**Reference (PR 8476, alexjbest, sgouezel):**
> "Is this defeq abuse?"
> "I think using `Equiv.setOrderIso (e : α ≃ β)` might be problematic."
> "Using `α ≃ β` as the type to make an `OrderIso` is a bit questionable"

## Use Functor Equalities Only for Definitional (`rfl`) Cases

At the functor level, equation statements are reserved for definitional equalities.
When equality is not definitional, expose the relationship as a natural isomorphism.

**Do:** state non-definitional `map_id`/`map_comp` style results as natural isomorphisms.
**Don't:** publish propositional equalities of functors when the proof is not `rfl`.

**Reference (PR 10402, TwoFX):**
> "the correct way to state `map_id` and `map_comp` is as a natural isomorphism. We only state equalities of functors if they are definitional (i.e., the proof is `rfl`)"
