#!/usr/bin/env python3
"""Run batch reviewer evaluation over dataset-mode PR JSON + diff pairs."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from mathlib_review_agent.reviewer.batch_eval import (
    discover_dataset_cases,
    run_batch_review_eval,
)


def _default_output_dir(dataset_root: Path) -> Path:
    return REPO_ROOT / "outputs" / "reviewer_batch" / dataset_root.name


def _parse_pr_ids(raw: str | None) -> set[int] | None:
    if not raw:
        return None
    values = {
        int(token.strip())
        for token in raw.split(",")
        if token.strip()
    }
    return values or None


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=REPO_ROOT)
    parser.add_argument("--dataset-root", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--pr-ids", type=str)
    parser.add_argument("--start-pr", type=int)
    parser.add_argument("--end-pr", type=int)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--only-with-threads", action="store_true")
    parser.add_argument("--max-findings", type=int, default=12)
    parser.add_argument("--disable-leansearch", action="store_true")
    parser.add_argument("--deep-review-mode", choices=["heuristic", "hybrid", "llm"], default="hybrid")
    parser.add_argument("--review-model")
    parser.add_argument("--review-base-url")
    parser.add_argument("--review-reasoning-effort")
    parser.add_argument("--line-window", type=int, default=25)
    parser.add_argument("--evaluation-mode", choices=["heuristic", "llm"], default="heuristic")
    parser.add_argument("--judge-model")
    parser.add_argument("--judge-base-url")
    parser.add_argument("--judge-reasoning-effort")
    parser.add_argument("--judge-shortlist-k", type=int, default=4)
    parser.add_argument("--write-per-pr", action="store_true")
    parser.add_argument("--fail-fast", action="store_true")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    output_dir = args.output_dir or _default_output_dir(args.dataset_root)
    pr_ids = _parse_pr_ids(args.pr_ids)

    selected_cases = discover_dataset_cases(
        args.dataset_root,
        pr_ids=pr_ids,
        start_pr=args.start_pr,
        end_pr=args.end_pr,
        limit=args.limit,
        only_with_threads=args.only_with_threads,
    )
    if not selected_cases:
        print("no dataset PR cases matched the requested filters")
        return 1

    batch_payload = run_batch_review_eval(
        repo_root=args.repo_root,
        dataset_root=args.dataset_root,
        selected_cases=selected_cases,
        output_dir=output_dir,
        max_findings=args.max_findings,
        enable_leansearch=not args.disable_leansearch,
        deep_review_mode=args.deep_review_mode,
        deep_review_model=args.review_model,
        deep_review_base_url=args.review_base_url,
        deep_review_reasoning_effort=args.review_reasoning_effort,
        line_window=args.line_window,
        evaluation_mode=args.evaluation_mode,
        judge_model=args.judge_model,
        judge_base_url=args.judge_base_url,
        judge_reasoning_effort=args.judge_reasoning_effort,
        judge_shortlist_k=args.judge_shortlist_k,
        write_per_pr=args.write_per_pr,
        fail_fast=args.fail_fast,
    )

    summary = batch_payload["summary"]
    print(f"batch reviewer eval completed: {summary['processed_pr_count']} PRs")
    print(f"micro recall proxy: {summary['micro_recall_proxy']}")
    print(f"micro precision proxy: {summary['micro_precision_proxy']}")
    print(f"evaluation mode: {summary['evaluation_mode']}")
    print(f"correct rate: {summary.get('correct_rate')}")
    if summary.get("judge_model"):
        print(f"judge model: {summary['judge_model']}")
    print(f"duplicate finding count: {summary['duplicate_finding_count']}")
    print(f"output_dir: {output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
