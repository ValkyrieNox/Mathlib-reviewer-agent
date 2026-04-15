# 10. Reviewer Service API

This document freezes the local service/API wrapper around the reviewer pipeline.

## Goal

Expose the reviewer in a reusable local service form without changing the reviewer core:

1. Review a PR from `PR JSON + diff`.
2. Review a direct Lean code snippet/string.
3. Review an uploaded `.lean` file over HTTP.

The service reuses the current reviewer pipeline and runtime packs:

- `scalpel_13_default`
- `reviewer_support_default`
- `reviewer_policy_default`

## Endpoints

### `GET /healthz`

Returns service status and the active runtime pack keys.

### `GET /v1/meta`

Returns service metadata:

- repo root
- reviewer pack key
- support pack key
- policy pack key
- reviewer slot keys

### `POST /v1/review/pr-paths`

Review a PR from local files.

Request body:

```json
{
  "repo_root": "/volume/rhxie/tongwen-research/mathlib-review-agent",
  "pr_json_path": "/abs/path/pr_4000.json",
  "pr_diff_path": "/abs/path/pr_4000.diff",
  "mode": "dataset",
  "max_findings": 12,
  "enable_leansearch": true,
  "deep_review_mode": "hybrid",
  "review_model": null,
  "review_base_url": null,
  "review_reasoning_effort": null,
  "include_evaluation": false,
  "evaluation_mode": "heuristic",
  "line_window": 25,
  "judge_model": null,
  "judge_base_url": null,
  "judge_reasoning_effort": null,
  "judge_shortlist_k": 4
}
```

### `POST /v1/review/pr-files`

Review a PR from uploaded files.

Multipart form fields:

- `pr_json_file`
- `pr_diff_file`
- same review options as above as form fields

### `POST /v1/review/code`

Review inline Lean code.

Request body:

```json
{
  "repo_root": "/volume/rhxie/tongwen-research/mathlib-review-agent",
  "code": "theorem foo : ... := by ...",
  "file_path": "InlineReview.lean",
  "title": "Inline Lean code review",
  "body": "",
  "imports": ["Mathlib"],
  "prefix": "",
  "suffix": "",
  "mode": "inline",
  "max_findings": 12,
  "enable_leansearch": true,
  "deep_review_mode": "hybrid",
  "review_model": null,
  "review_base_url": null,
  "review_reasoning_effort": null,
  "include_evaluation": false,
  "evaluation_mode": "heuristic",
  "line_window": 25,
  "judge_model": null,
  "judge_base_url": null,
  "judge_reasoning_effort": null,
  "judge_shortlist_k": 4
}
```

### `POST /v1/review/code-file`

Review an uploaded `.lean` file.

Multipart form fields:

- `code_file`
- optional:
  - `file_path`
  - `title`
  - `body`
  - `imports`
  - the same review options as `code`

## Response shape

All review endpoints return the same top-level shape:

```json
{
  "input_kind": "pr-paths | pr-files | code | code-file",
  "request": { "...": "..." },
  "case": { "...": "..." },
  "summary": { "...": "..." },
  "routing": [ ... ],
  "findings": [ ... ],
  "support_evidence": [ ... ],
  "historical_thread_hits": [ ... ],
  "evaluation": null
}
```

The response body is the same structured review payload that the CLI writes to disk.

## CLI

Run the service:

```bash
cd /volume/rhxie/tongwen-research/mathlib-review-agent
PYTHONPATH=src python3 scripts/run_reviewer_service.py serve --host 127.0.0.1 --port 8000
```

Expose it to other machines on the same network:

```bash
cd /volume/rhxie/tongwen-research/mathlib-review-agent
PYTHONPATH=src python3 scripts/run_reviewer_service.py serve --host 0.0.0.0 --port 8000
```

Run a one-off PR review:

```bash
cd /volume/rhxie/tongwen-research/mathlib-review-agent
PYTHONPATH=src python3 scripts/run_reviewer_service.py review-pr \
  --pr-json /abs/path/pr_4000.json \
  --pr-diff /abs/path/pr_4000.diff
```

Run a one-off code review:

```bash
cd /volume/rhxie/tongwen-research/mathlib-review-agent
PYTHONPATH=src python3 scripts/run_reviewer_service.py review-code \
  --code-file /abs/path/snippet.lean \
  --file-path InlineReview.lean \
  --import Mathlib
```

Call the HTTP API directly with `curl`:

```bash
curl -X POST http://127.0.0.1:8000/v1/review/pr-paths \
  -H 'Content-Type: application/json' \
  -d '{
    "pr_json_path": "/abs/path/pr_4000.json",
    "pr_diff_path": "/abs/path/pr_4000.diff",
    "deep_review_mode": "heuristic",
    "max_findings": 12
  }'
```

```bash
curl -X POST http://127.0.0.1:8000/v1/review/code \
  -H 'Content-Type: application/json' \
  -d '{
    "code": "theorem Foo : True := by simp",
    "file_path": "InlineReview.lean",
    "title": "Inline Lean code review",
    "deep_review_mode": "heuristic"
  }'
```

```bash
curl -X POST http://127.0.0.1:8000/v1/review/code-file \
  -F code_file=@/abs/path/MyFile.lean \
  -F file_path=Mathlib/MyArea/MyFile.lean \
  -F deep_review_mode=heuristic
```

## Remote Client

The intended “give someone a URL and let them use it” workflow is:

1. service side runs:
   - `scripts/run_reviewer_service.py serve`
2. remote user runs:
   - [use_reviewer_service.py](/volume/rhxie/tongwen-research/mathlib-review-agent/scripts/use_reviewer_service.py)

The client supports:

- `review-file`
- `review-code`

and writes:

- `review.json`
- `review.md`
- `comment.md`

to a caller-chosen local output directory.

## Notes

- The service does not modify the reviewer core.
- The code review endpoint materializes inline code into a synthetic Lean file review case and then reuses the same reviewer pipeline.
- `deep_review_mode=llm` and `include_evaluation=true` both require a valid `OPENAI_API_KEY` in the environment.
- If you bind to `0.0.0.0`, anyone who can reach that machine and port can call the API. In practice you would usually put it behind an internal proxy or gateway before broader sharing.
