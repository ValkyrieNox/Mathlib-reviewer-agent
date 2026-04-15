# Reviewer Batch Evaluation Report

Dataset root: `/volume/rhxie/tongwen-research/mathlib_dataset/prs_04000_to_04999`
Processed PRs: 4 / 4
Threaded PRs: 4
Total findings: 22
Historical threads: 24
Micro recall proxy: 0.292
Micro precision proxy: 0.136
Duplicate finding count: 0

## Slot Metrics
- `typeclass_instance_design`: deep PRs 3, findings 9, matched threads 2, matched findings 2, unmatched historical threads 0, matched/finding ratio 0.222
- `surface_style`: deep PRs 0, findings 6, matched threads 5, matched findings 1, unmatched historical threads 0, matched/finding ratio 0.167
- `simp_rewrite_normal_form`: deep PRs 3, findings 3, matched threads 0, matched findings 0, unmatched historical threads 2, matched/finding ratio 0.0
- `performance_transparency`: deep PRs 2, findings 2, matched threads 0, matched findings 0, unmatched historical threads 0, matched/finding ratio 0.0
- `proof_work`: deep PRs 4, findings 1, matched threads 0, matched findings 0, unmatched historical threads 0, matched/finding ratio 0.0
- `file_import_namespace_home`: deep PRs 3, findings 1, matched threads 0, matched findings 0, unmatched historical threads 0, matched/finding ratio 0.0
- `compat_meta`: deep PRs 3, findings 0, matched threads 0, matched findings 0, unmatched historical threads 0, matched/finding ratio None
- `documentation`: deep PRs 3, findings 0, matched threads 0, matched findings 0, unmatched historical threads 2, matched/finding ratio None
- `existing_api_reuse_search`: deep PRs 3, findings 0, matched threads 0, matched findings 0, unmatched historical threads 0, matched/finding ratio None
- `generalization_hypothesis_strength`: deep PRs 3, findings 0, matched threads 0, matched findings 0, unmatched historical threads 0, matched/finding ratio None
- `naming`: deep PRs 3, findings 0, matched threads 0, matched findings 0, unmatched historical threads 0, matched/finding ratio None
- `public_api_shape`: deep PRs 3, findings 0, matched threads 0, matched findings 0, unmatched historical threads 0, matched/finding ratio None

## False-Negative Priority
- PR #4009: threads 0/14, findings 12, unmatched findings 12
  top unmatched thread: `Mathlib/Topology/Algebra/Module/StrongTopology.lean` (slot None)
  top unmatched finding: `proof_work` at `Mathlib/Algebra/Algebra/Subalgebra/Basic.lean`:1192
- PR #4004: threads 1/3, findings 5, unmatched findings 4
  top unmatched thread: `Mathlib/RingTheory/TensorProduct.lean` (slot simp_rewrite_normal_form)
  top unmatched finding: `surface_style` at `Mathlib/RingTheory/TensorProduct.lean`:83
- PR #4008: threads 5/6, findings 1, unmatched findings 0
  top unmatched thread: `README.md` (slot None)

## False-Positive Priority
- PR #4009: threads 0/14, findings 12, unmatched findings 12
  top unmatched thread: `Mathlib/Topology/Algebra/Module/StrongTopology.lean` (slot None)
  top unmatched finding: `proof_work` at `Mathlib/Algebra/Algebra/Subalgebra/Basic.lean`:1192
- PR #4004: threads 1/3, findings 5, unmatched findings 4
  top unmatched thread: `Mathlib/RingTheory/TensorProduct.lean` (slot simp_rewrite_normal_form)
  top unmatched finding: `surface_style` at `Mathlib/RingTheory/TensorProduct.lean`:83
- PR #4000: threads 1/1, findings 4, unmatched findings 3
  top unmatched finding: `typeclass_instance_design` at `Mathlib/Init/Algebra/Order.lean`:392

## Duplicate-Pressure Priority
No cases in this bucket.

## Novel-Finding Priority
No cases in this bucket.
