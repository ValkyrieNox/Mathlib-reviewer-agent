# Measurable Set Patterns

## Use `setOf {s | s.property}` for Anonymous Dot Notation

When defining lemmas about measurable sets with a property, use `setOf {s | s.Finite}` form to enable anonymous dot notation on the accessor.

**Do:**
```lean
lemma MeasurableSet.sep_finite [Countable α] (hS : MeasurableSet S) :
    MeasurableSet {s ∈ S | s.Finite} := ...
-- Enables: hs.finite where hs : MeasurableSet S
```

**Why:** Enables idiomatic Lean usage (`hs.finite`) and avoids verbose access patterns.
