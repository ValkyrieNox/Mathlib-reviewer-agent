# LLM Judge Evaluation Freeze

## Why This Was Added

The earlier reviewer evaluation layer only used heuristic matching:

- same file
- nearby line window
- inferred slot overlap
- token overlap

That heuristic layer is useful as a cheap proxy, but it is not a semantic judge. It can over-credit matches that are only locally or lexically similar.

So evaluation now supports an explicit `LLM-as-judge` mode.

## Frozen Evaluation Modes

The reviewer now supports two evaluation modes:

1. `heuristic`
   - cheap proxy evaluation
   - no external model call

2. `llm`
   - heuristic shortlist first
   - then LLM semantic judgment over the shortlisted candidates

`llm` mode is the preferred mode when we want to answer:

- did the reviewer really capture the same review issue?
- is this a semantic match, not just a positional or lexical match?

## Design Decision

The LLM judge does **not** compare every thread to every finding blindly.

Instead:

1. use heuristic scoring to build a small shortlist per thread
2. send the thread plus shortlisted findings to the LLM
3. ask the LLM to return:
   - `same_issue`
   - `partial_overlap`
   - `no_match`

This is now the frozen architecture for semantic evaluation.

## Implemented Files

- `src/mathlib_review_agent/reviewer/llm_judge.py`
- `src/mathlib_review_agent/reviewer/evaluate.py`
- `scripts/run_reviewer.py`

## LLM Judge Inputs

The LLM judge sees:

- PR title/body
- historical thread body
- thread file/line
- local diff snippet near the thread
- shortlisted reviewer findings
- local diff snippet near each shortlisted finding

So the decision is based on semantic content plus local diff context, not only on path/line heuristics.

## LLM Judge Outputs

Per thread, the judge returns:

- `selected_finding_id`
- `verdict`
  - `same_issue`
  - `partial_overlap`
  - `no_match`
- `confidence`
- `reason`

## CLI Contract

`scripts/run_reviewer.py` now accepts:

- `--evaluation-mode heuristic|llm`
- `--judge-model`
- `--judge-base-url`
- `--judge-shortlist-k`

## Environment Contract

`llm` mode requires:

- `OPENAI_API_KEY`

Optional:

- `OPENAI_MODEL`
- `OPENAI_BASE_URL`

If `OPENAI_MODEL` is not set, the current code defaults to `gpt-5-mini`.

## Interpretation Rule

For reporting:

- `matched_thread_count` means `same_issue`
- `partial_thread_count` means related but not fully equivalent
- `precision_proxy` currently counts only `same_issue` matches as true matches

This makes the semantic evaluation stricter than the earlier heuristic proxy.
