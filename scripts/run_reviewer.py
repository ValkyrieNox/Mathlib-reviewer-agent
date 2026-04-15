#!/usr/bin/env python3
"""Run the dataset-mode reviewer agent on a PR JSON + diff pair."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from mathlib_review_agent.reviewer.evaluate import evaluate_review_result
from mathlib_review_agent.reviewer.orchestrator import review_case_from_paths
from mathlib_review_agent.reviewer.render import write_review_artifacts


def _default_output_dir(pr_json_path: Path) -> Path:
    stem = pr_json_path.stem
    return REPO_ROOT / "outputs" / "reviewer" / stem


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=REPO_ROOT)
    parser.add_argument("--pr-json", type=Path, required=True)
    parser.add_argument("--pr-diff", type=Path, required=True)
    parser.add_argument("--mode", default="dataset")
    parser.add_argument("--max-findings", type=int, default=12)
    parser.add_argument("--disable-leansearch", action="store_true")
    parser.add_argument("--deep-review-mode", choices=["heuristic", "hybrid", "llm"], default="hybrid")
    parser.add_argument("--review-model")
    parser.add_argument("--review-base-url")
    parser.add_argument("--review-reasoning-effort")
    parser.add_argument("--output-dir", type=Path)
    parser.add_argument("--line-window", type=int, default=25)
    parser.add_argument("--evaluation-mode", choices=["heuristic", "llm"], default="heuristic")
    parser.add_argument("--judge-model")
    parser.add_argument("--judge-base-url")
    parser.add_argument("--judge-reasoning-effort")
    parser.add_argument("--judge-shortlist-k", type=int, default=4)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    output_dir = args.output_dir or _default_output_dir(args.pr_json)

    case, result = review_case_from_paths(
        repo_root=args.repo_root,
        pr_json_path=args.pr_json,
        pr_diff_path=args.pr_diff,
        mode=args.mode,
        max_findings=args.max_findings,
        enable_leansearch=not args.disable_leansearch,
        deep_review_mode=args.deep_review_mode,
        deep_review_model=args.review_model,
        deep_review_base_url=args.review_base_url,
        deep_review_reasoning_effort=args.review_reasoning_effort,
    )
    try:
        evaluation = evaluate_review_result(
            case,
            result,
            line_window=args.line_window,
            evaluation_mode=args.evaluation_mode,
            judge_model=args.judge_model,
            judge_base_url=args.judge_base_url,
            judge_reasoning_effort=args.judge_reasoning_effort,
            shortlist_k=args.judge_shortlist_k,
        )
    except RuntimeError as exc:
        print(f"reviewer evaluation failed: {exc}", file=sys.stderr)
        return 2
    write_review_artifacts(output_dir, case, result, evaluation=evaluation)

    print(f"reviewer completed for PR #{case.pr_id}")
    print(f"findings: {len(result.findings)}")
    print(f"deep review mode: {result.deep_review_mode}")
    print(f"evaluation mode: {evaluation['summary']['evaluation_mode']}")
    if evaluation['summary'].get('judge_model'):
        print(f"judge model: {evaluation['summary']['judge_model']}")
    print(f"historical thread matches: {evaluation['summary']['matched_thread_count']}")
    print(f"output_dir: {output_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
