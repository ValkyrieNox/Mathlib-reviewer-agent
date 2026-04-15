# Dual Involutive Patterns

## Derive `dual_injective` from `dual_involutive`

When a function is involutive (`f (f x) = x`), derive injectivity from that fact rather than reproving it from scratch.

**Pattern:**
```lean
theorem dual_involutive.injective : Injective (dual R)
```

This avoids redundant injectivity proofs when the involution already establishes the key property.

## Avoid Both `Injective` and `Involutive` Lemmas — Use the Class Directly

When a function is involutive, avoid separately named `dual_injective` and `dual_involutive` lemmas. The `Involutive` class already provides the `Injective` instance via `Involutive.injective`.

**Do:** Use `Involutive.injective` directly — already provided by the class
**Don't:** Add separate `dual_injective` and `dual_involutive` lemmas with equivalent content

**Why:** Having both `dual_injective` and `dual_involutive` where one is defeq to the other adds redundant API surface. The `Involutive` class already packages both.

**Reference (PR 8732, eric-wieser):**
> "This lemma is defeq to `dual_injective`; I don't think there's any need to have both."

## Bourbaki Ordering Conventions

When literature has multiple conventional orderings (e.g., quaternion algebra constants), Bourbaki is an accepted authority. Note deviations in documentation.
