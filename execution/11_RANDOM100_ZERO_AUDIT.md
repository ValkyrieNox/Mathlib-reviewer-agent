# Random100 Zero-Match Audit

Scope: only the latest blind 100-PR experiment and its evaluation logic.

## Verdict

The `0 matched historical threads` result is **not caused by the correct-rate formula being wrong** and I do **not** see evidence of a counting bug in the batch evaluator.

The zero result is explained by two facts:

1. The run used the **heuristic** deep-review path, not the newer rule-grounded deep-review path.
2. The LLM evaluator only counts a thread as a match when it returns `same_issue`; `partial_overlap` is tracked separately and does not contribute to `matched_historical_threads`.

So the zero is a strict-ness/configuration outcome, not a metric-definition bug.

## 1. Did it use the current/latest reviewer code path?

What the latest zero run actually says:

- Run summary: [summary.json](</volume/rhxie/tongwen-research/mathlib-review-agent/outputs/batch_eval/random100_blind_latest_heuristic_judged_20260415/summary.json>)
- Run manifest: [run_manifest.json](</volume/rhxie/tongwen-research/mathlib-review-agent/outputs/batch_eval/random100_blind_latest_heuristic_judged_20260415/run_manifest.json>)

Key fields in the summary:

- `deep_review_mode = "heuristic"`
- `evaluation_mode = "llm"`
- `review_model = "gpt-5.4"`
- `judge_model = "gpt-5.4"`

So this run did **not** exercise the newest rule-grounded deep-review mode. It used the heuristic reviewer path and only the evaluator was LLM-backed.

Relevant code paths:

- `run_reviewer_batch_eval.py` passes `--deep-review-mode` through to the reviewer batch runner: [run_reviewer_batch_eval.py:49](</volume/rhxie/tongwen-research/mathlib-review-agent/scripts/run_reviewer_batch_eval.py:49>)
- `batch_eval.py` forwards that mode into `review_case_from_paths(...)`: [batch_eval.py:276](</volume/rhxie/tongwen-research/mathlib-review-agent/src/mathlib_review_agent/reviewer/batch_eval.py:276>)

Important timing note:

- `slot_llm.py` was modified before the run manifest generation time, but the run artifacts still do not pin a commit hash.
- The run artifact itself still records `deep_review_mode: heuristic`, which is the decisive fact for this audit.

## 2. Did it use the intended random 100 PR sample?

Yes.

Evidence:

- Blind input manifest: [redaction_manifest.json](</volume/rhxie/tongwen-research/mathlib-review-agent/outputs/batch_eval/random100_blind_inputs_20260415/redaction_manifest.json>)
- Source sample declared in that manifest:
  - `source_sample = "/volume/rhxie/tongwen-research/mathlib-review-agent/outputs/batch_eval/random100_llm_parallel_20260415/sampled_prs.json"`
- The manifest says `sample_count = 100`.
- The run manifest selected PR IDs exactly match the sampled PR IDs list.

The blind manifest shows it redacted only the review-related fields and kept the PR JSON plus diff path:

- removed fields: `comments`, `reviews`, `reviewThreads`, `reviewThreadsEnriched`, `timelineItems`, `reviewRequestHistory`
- original JSON path kept separate from the redacted JSON path

So the reviewer did **not** see the historical review content in the blind run.

## 3. Is the correct-rate metric computed as matched real comments/threads over total real comments/threads?

Yes.

The aggregate batch summary computes:

- `correct_rate = matched_threads / total_threads`

Exact code:

- [batch_eval.py:240](</volume/rhxie/tongwen-research/mathlib-review-agent/src/mathlib_review_agent/reviewer/batch_eval.py:240>)

The evaluator summary also uses:

- `recall_proxy = matched_thread_count / historical_thread_count`

Exact code:

- [evaluate.py:97](</volume/rhxie/tongwen-research/mathlib-review-agent/src/mathlib_review_agent/reviewer/evaluate.py:97>)

This matches the requested definition:

- numerator: matched historical review threads
- denominator: total historical review threads

Extra findings do **not** reduce this rate. They only affect the separate precision-style counters.

## 4. Is there an evaluation bug or configuration mismatch that can explain the zero?

I do **not** see a counting bug. I do see a **configuration mismatch / overly strict evaluation policy** that can explain the zero.

### Strictness in the evaluator

In `evaluate.py`, the LLM judge only counts a thread as matched when:

- verdict is `same_issue`
- and a candidate finding was selected

`partial_overlap` is tracked separately and does not increase `matched_thread_count`.

Exact code:

- [evaluate.py:255](</volume/rhxie/tongwen-research/mathlib-review-agent/src/mathlib_review_agent/reviewer/evaluate.py:255>)

Also, the shortlist stage is conservative:

- `candidate_findings` come from a same-file heuristic shortlist
- if no same-file shortlist exists, the thread is immediately `no_match`

Exact code:

- [evaluate.py:274](</volume/rhxie/tongwen-research/mathlib-review-agent/src/mathlib_review_agent/reviewer/evaluate.py:274>)

### What this means for the zero run

The latest blind 100 run reports:

- `total_historical_threads = 402`
- `matched_historical_threads = 0`
- `correct_rate = 0.0`

That is internally consistent with the code. The run simply produced:

- zero `same_issue` judgments
- only `partial_overlap` / `no_match`

The report also shows:

- `pr_partial_only_count = 13`
- `total_findings = 200`

So there was output, but none of it cleared the evaluator’s exact-match threshold.

## Concrete conclusion

The latest zero run is best explained as:

- correct sample
- correct denominator
- no metric bug
- but a **heuristic reviewer path** plus a **strict same_issue-only judge** that produced no exact semantic matches on that sample

If you want the next audit step, the most useful follow-up is to rerun the same 100 PRs with the newer rule-grounded deep-review mode and compare the matched-thread count against this baseline.
