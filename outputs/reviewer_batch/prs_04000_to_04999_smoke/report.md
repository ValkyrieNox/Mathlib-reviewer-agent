# Reviewer Batch Evaluation Report

Dataset root: `/volume/rhxie/tongwen-research/mathlib_dataset/prs_04000_to_04999`
Processed PRs: 2 / 2
Threaded PRs: 1
Total findings: 12
Historical threads: 1
Micro recall proxy: 1.0
Micro precision proxy: 0.083
Duplicate finding count: 5

## Slot Metrics
- `typeclass_instance_design`: deep PRs 1, findings 6, matched threads 1, unmatched historical threads 0, matched/finding ratio 0.167
- `naming`: deep PRs 2, findings 4, matched threads 0, unmatched historical threads 0, matched/finding ratio 0.0
- `file_import_namespace_home`: deep PRs 2, findings 1, matched threads 0, unmatched historical threads 0, matched/finding ratio 0.0
- `simp_rewrite_normal_form`: deep PRs 2, findings 1, matched threads 0, unmatched historical threads 0, matched/finding ratio 0.0
- `compat_meta`: deep PRs 2, findings 0, matched threads 0, unmatched historical threads 0, matched/finding ratio None
- `documentation`: deep PRs 2, findings 0, matched threads 0, unmatched historical threads 0, matched/finding ratio None
- `existing_api_reuse_search`: deep PRs 2, findings 0, matched threads 0, unmatched historical threads 0, matched/finding ratio None
- `generalization_hypothesis_strength`: deep PRs 2, findings 0, matched threads 0, unmatched historical threads 0, matched/finding ratio None
- `proof_work`: deep PRs 2, findings 0, matched threads 0, unmatched historical threads 0, matched/finding ratio None
- `public_api_shape`: deep PRs 2, findings 0, matched threads 0, unmatched historical threads 0, matched/finding ratio None

## False-Negative Priority
No cases in this bucket.

## False-Positive Priority
- PR #4000: threads 1/1, findings 7, unmatched findings 6
  top unmatched finding: `typeclass_instance_design` at `Mathlib/Init/Algebra/Order.lean`:392
- PR #4001: threads 0/0, findings 5, unmatched findings 5
  top unmatched finding: `naming` at `Mathlib/MeasureTheory/Measure/MeasureSpace.lean`:1062

## Duplicate-Pressure Priority
- PR #4000: threads 1/1, findings 7, unmatched findings 6
  top duplicate group: `typeclass_instance_design` in `Mathlib/Init/Algebra/Order.lean` x3 at lines [392, 398, 404]
- PR #4001: threads 0/0, findings 5, unmatched findings 5
  top duplicate group: `naming` in `Mathlib/MeasureTheory/Measure/MeasureSpace.lean` x2 at lines [1062, 1071]

## Novel-Finding Priority
- PR #4001: threads 0/0, findings 5, unmatched findings 5
  top unmatched finding: `naming` at `Mathlib/MeasureTheory/Measure/MeasureSpace.lean`:1062
