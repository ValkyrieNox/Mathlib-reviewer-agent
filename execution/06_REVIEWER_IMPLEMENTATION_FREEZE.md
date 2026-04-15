# Reviewer Implementation Freeze

## Status

The V1 dataset-mode reviewer agent is now implemented against the canonical rule database and the fixed reviewer runtime bundle.

This implementation is the current executable baseline for reviewer-agent work. Later agent work should build on this contract instead of redefining the reviewer pipeline from scratch.

## Fixed Runtime Bundle

The production reviewer bundle is fixed to:

- `rulelib/40_runtime/reviewer/scalpels/scalpel_13_default.json`
- `rulelib/40_runtime/reviewer/support/reviewer_support_default.json`
- `rulelib/40_runtime/reviewer/policy/reviewer_policy_default.json`

The reviewer does not switch between multiple scalpel-pack shapes at runtime.

## Implemented Input Contract

The current reviewer consumes:

- `pr_x.json`
- `pr_x.diff`

The primary normalization entrypoint is:

- `src/mathlib_review_agent/reviewer/input_adapter.py`

The runtime convenience entrypoint is:

- `src/mathlib_review_agent/reviewer/orchestrator.py`

The CLI entrypoint is:

- `scripts/run_reviewer.py`

## Implemented Pipeline

The reviewer pipeline now has these concrete stages:

1. `Input Adapter`
   - load PR metadata
   - load comments, reviews, historical review threads, commits
   - parse unified diff

2. `Signal Extraction`
   - detect declaration changes
   - detect import changes
   - derive keyword counts and file metrics
   - detect porting markers

3. `13-slot Routing`
   - all slots receive skim coverage
   - signal-heavy slots are upgraded to deep review

4. `Rule Retrieval`
   - retrieve slot-local canonical rules from the fixed runtime pack
   - retrieve policy rules for policy-sensitive slots
   - retrieve support rules for retrieval-backed slots

5. `Deep Retrieval`
   - semantic retrieval via LeanSearch
   - current client: `src/mathlib_review_agent/reviewer/leansearch.py`
   - current retrieval use is concentrated in:
     - `existing_api_reuse_search`
     - `public_api_shape`
     - `typeclass_instance_design`
     - proof/rewrite-related support slots

6. `Slot Review`
   - apply slot-specific reviewer heuristics
   - emit candidate findings

7. `Merge / Rank / Render`
   - merge duplicate candidate findings by slot + location
   - keep strongest formulation
   - render structured output and Markdown output

8. `Historical Evaluation`
   - compare findings against historical review threads
   - emit lightweight recall/precision proxies

## Implemented Modules

- `src/mathlib_review_agent/reviewer/models.py`
- `src/mathlib_review_agent/reviewer/diff_parser.py`
- `src/mathlib_review_agent/reviewer/input_adapter.py`
- `src/mathlib_review_agent/reviewer/runtime.py`
- `src/mathlib_review_agent/reviewer/leansearch.py`
- `src/mathlib_review_agent/reviewer/signals.py`
- `src/mathlib_review_agent/reviewer/orchestrator.py`
- `src/mathlib_review_agent/reviewer/render.py`
- `src/mathlib_review_agent/reviewer/evaluate.py`
- `scripts/run_reviewer.py`

## Current Output Contract

Each reviewer run writes:

- `review_case.json`
- `review_result.json`
- `evaluation.json`
- `review.md`

The sample output directory used during implementation is:

- `outputs/reviewer/pr_4000`

## Current Invocation

Example:

```bash
cd /volume/rhxie/tongwen-research/mathlib-review-agent
PYTHONPATH=src python3 scripts/run_reviewer.py \
  --pr-json /volume/rhxie/tongwen-research/mathlib_dataset/prs_04000_to_04999/pr_4000.json \
  --pr-diff /volume/rhxie/tongwen-research/mathlib_dataset/prs_04000_to_04999/pr_4000.diff \
  --output-dir /volume/rhxie/tongwen-research/mathlib-review-agent/outputs/reviewer/pr_4000
```

## Verified Sample

The reviewer was run end to end on:

- `mathlib_dataset/prs_04000_to_04999/pr_4000.json`
- `mathlib_dataset/prs_04000_to_04999/pr_4000.diff`

The current sample run:

- completed successfully
- emitted structured findings
- emitted Markdown review output
- matched the historical instance-related review thread in that PR

## Known Boundaries

This is the current executable reviewer baseline, not the final ceiling of reviewer quality.

Still intentionally left for later iterations:

- stronger theorem/generalization reasoning
- richer public-API shape checks
- deeper namespace/home reasoning beyond diff-local heuristics
- broader offline evaluation over many PRs
- modifier handoff integration
