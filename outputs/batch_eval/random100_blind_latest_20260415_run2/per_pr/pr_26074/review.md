# Reviewer Report: PR #26074

Title: [Merged by Bors] - feat(Dynamics/BirkhoffSum): add 2 lemmas for `birkhoffSum`/`birkhoffAverage` concerning `ae_eq` observables 
Author: oliver-butterley
Mode: dataset
Deep Review Mode: hybrid
Files changed: 2
Findings: 1

## Routed Slots
- `proof_work`: deep (score 6)
  reasons: always-on skim; default skim slot; proof-bearing declarations changed
- `documentation`: deep (score 4)
  reasons: always-on skim; default skim slot; new or changed declaration headers
- `existing_api_reuse_search`: deep (score 3)
  reasons: always-on skim; new or changed declaration headers
- `file_import_namespace_home`: deep (score 3)
  reasons: always-on skim; import or namespace level changes
- `generalization_hypothesis_strength`: deep (score 3)
  reasons: always-on skim; theorem or lemma statement changes
- `naming`: deep (score 3)
  reasons: always-on skim; new or changed declaration headers
- `public_api_shape`: deep (score 3)
  reasons: always-on skim; new or changed declaration headers
- `compat_meta`: skim (score 2)
  reasons: always-on skim; default skim slot
- `surface_style`: skim (score 2)
  reasons: always-on skim; default skim slot
- `abstraction_ownership_source_core_bridge`: skim (score 1)
  reasons: always-on skim
- `performance_transparency`: skim (score 1)
  reasons: always-on skim
- `simp_rewrite_normal_form`: skim (score 1)
  reasons: always-on skim
- `typeclass_instance_design`: skim (score 1)
  reasons: always-on skim

## Findings
1. [medium/high] `birkhoffAverage_ae_eq_of_ae_eq` is an extremely thin wrapper over existing API
   location: `Mathlib/Dynamics/BirkhoffSum/QuasiMeasurePreserving.lean:39`
   slot: `existing_api_reuse_search`
   evidence: `llm_rule_grounded`
   nearby lines: 31, 39
   rule ids: `CR-c2f349a42d4c`
   rationale: This theorem is proved entirely by `EventuallyEq.const_smul` applied to the immediately preceding `birkhoffSum_ae_eq_of_ae_eq`. That makes it a packaging lemma with essentially no new content beyond existing API, so it falls under the usual "avoid redundant thin wrappers" concern unless there is clear repeated downstream demand for the average-specific form. The same review signal appears on nearby added lines 31, 39, so this is merged as one root-cause finding.
   suggested action: Consider dropping this theorem and using `EventuallyEq.const_smul (birkhoffSum_ae_eq_of_ae_eq hf hÏ n) ((n : R)â»Â¹)` at call sites. If you want to keep it, please justify the extra API surface with concrete repeated uses of the `birkhoffAverage`-specific statement.
  semantic support: leansearch semantic matches for 'theorem birkhoffSum_ae_eq_of_ae_eq (hf : QuasiMeasurePreserving f μ μ) (hφ : φ =ᵐ[μ] ψ) n :': MeasureTheory.Measure.QuasiMeasurePreserving.birkhoffSum_ae_eq_of_ae_eq, MeasureTheory.Measure.QuasiMeasurePreserving.birkhoffAverage_ae_eq_of_ae_eq, MeasureTheory.Measure.QuasiMeasurePreserving.ae_eq
  nearby API: `MeasureTheory.Measure.QuasiMeasurePreserving.birkhoffSum_ae_eq_of_ae_eq` in `Mathlib.Dynamics.BirkhoffSum.QuasiMeasurePreserving` (distance 0.128)
  nearby API: `MeasureTheory.Measure.QuasiMeasurePreserving.birkhoffAverage_ae_eq_of_ae_eq` in `Mathlib.Dynamics.BirkhoffSum.QuasiMeasurePreserving` (distance 0.149)
  semantic support: leansearch semantic matches for 'birkhoff Sum ae eq of ae eq': MeasureTheory.AEEqFun.compMeasurePreserving.congr_simp, MeasureTheory.Measure.QuasiMeasurePreserving.iterate, MeasureTheory.Measure.QuasiMeasurePreserving.exists_preimage_eq_of_preimage_ae
  nearby API: `MeasureTheory.AEEqFun.compMeasurePreserving.congr_simp` in `Mathlib.MeasureTheory.Function.LpSpace.Basic` (distance 0.414)
  nearby API: `MeasureTheory.Measure.QuasiMeasurePreserving.iterate` in `Mathlib.MeasureTheory.Measure.QuasiMeasurePreserving` (distance 0.409)

## Historical Comparison
- evaluation mode: llm
- historical threads: 7
- matched historical threads: 0
- partial-overlap threads: 0
- matched findings: 0
- partial-overlap findings: 0
- recall proxy: 0.0
- precision proxy: 0.0
- judge model: gpt-5.4
