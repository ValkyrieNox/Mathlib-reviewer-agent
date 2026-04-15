# Mathlib Reviewer Agent

Mathlib Reviewer Agent is a rule-grounded review system for Lean / Mathlib pull requests and inline Lean code.

It has two main parts:

1. A structured rule library built from the existing Mathlib style and review materials.
2. A reviewer pipeline that reads PR data or Lean code, retrieves relevant rules, and emits review findings.

This repository currently contains:

- the rule database
- the reviewer implementation
- the local HTTP service
- execution / design documents
- evaluation outputs and batch-test results

## Repository Layout

- `src/mathlib_review_agent/rulelib`
  Rule library bootstrap and build logic.
- `src/mathlib_review_agent/reviewer`
  Reviewer runtime, routing, retrieval, rendering, and evaluation.
- `src/mathlib_review_agent/service`
  FastAPI service layer for exposing the reviewer over HTTP.
- `scripts`
  Entry points for building the rule library, running the reviewer, running batch evaluation, and serving the API.
- `rulelib`
  Built rule database and exported rule artifacts.
- `execution`
  Frozen design / execution documents.
- `outputs`
  Reviewer outputs, smoke tests, and batch evaluation results.

## Rule Library

The rule library is not just a pile of source documents. It is organized as:

1. Raw source archive
2. Source atoms
3. Merge clusters
4. Canonical rules
5. Runtime packs

The current runtime reviewer bundle is centered on:

- `rulelib/40_runtime/reviewer/scalpels/scalpel_13_default.json`
- `rulelib/40_runtime/reviewer/support/reviewer_support_default.json`
- `rulelib/40_runtime/reviewer/policy/reviewer_policy_default.json`

The built SQLite database is:

- `rulelib/mathlib_rulelib.sqlite3`

## Reviewer Inputs

The reviewer currently supports two main input modes.

### 1. PR JSON + diff

This is the dataset-mode reviewer path. The expected input is:

- one `pr_x.json`
- one `pr_x.diff`

Example:

```bash
cd /volume/rhxie/tongwen-research/mathlib-review-agent
PYTHONPATH=src python3 scripts/run_reviewer.py \
  --pr-json /path/to/pr_4000.json \
  --pr-diff /path/to/pr_4000.diff \
  --output-dir /path/to/output_dir
```

### 2. Inline Lean code

The reviewer can also inspect a single Lean snippet or Lean file through the service API.

## Service

The repository includes a local HTTP service so other users can submit Lean code without needing direct access to this checkout.

Service entry point:

- `scripts/run_reviewer_service.py`

Service usage guide:

- `README_REVIEWER_SERVICE.md`

Typical startup:

```bash
cd /volume/rhxie/tongwen-research/mathlib-review-agent
PYTHONPATH=src python3 scripts/run_reviewer_service.py serve --host 0.0.0.0 --port 8000
```

Important endpoints:

- `GET /healthz`
- `GET /v1/meta`
- `POST /v1/review/pr-paths`
- `POST /v1/review/pr-files`
- `POST /v1/review/code`
- `POST /v1/review/code-file`

## Install

This project currently uses a lightweight Python setup through `pyproject.toml`.

Typical install:

```bash
cd /volume/rhxie/tongwen-research/mathlib-review-agent
python3 -m pip install -e .
```

Or install direct dependencies manually if needed.

## Current Status

What is already present:

- first complete rule library build
- canonical runtime reviewer pack
- reviewer implementation
- service/API implementation
- batch evaluation scripts
- LLM-judge evaluation support

What is still evolving:

- reviewer hit rate on real Mathlib review comments
- deeper declaration-level review quality
- modifier / auto-fix stage

## Key Documents

- `DESIGN_V2.md`
- `execution/03_CLASSIFICATION_SYSTEM_FREEZE.md`
- `execution/04_REVIEWER_AGENT_DESIGN.md`
- `execution/05_REVIEWER_AGENT_EXECUTION_PLAN.md`
- `execution/06_REVIEWER_IMPLEMENTATION_FREEZE.md`
- `execution/08_RULE_GROUNDED_DEEP_REVIEW_FREEZE.md`
- `execution/10_REVIEWER_SERVICE_API.md`

## Notes

- This repository is currently optimized for Mathlib / Lean review work, not for general-purpose code review.
- `outputs/` is intentionally kept here right now because it is part of the current evaluation and iteration workflow.
