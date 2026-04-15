#!/usr/bin/env python3
"""Serve or run the Mathlib reviewer through a local HTTP API."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import uvicorn


REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from mathlib_review_agent.reviewer.evaluate import evaluate_review_result
from mathlib_review_agent.reviewer.orchestrator import review_case
from mathlib_review_agent.reviewer.orchestrator import review_case_from_paths
from mathlib_review_agent.reviewer.render import write_review_artifacts
from mathlib_review_agent.service.app import create_app
from mathlib_review_agent.service.runtime import build_inline_review_case


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    serve = subparsers.add_parser("serve", help="Run the FastAPI service.")
    serve.add_argument("--repo-root", type=Path, default=REPO_ROOT)
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8000)
    serve.add_argument("--reload", action="store_true")
    serve.add_argument("--log-level", default="info")

    review_pr = subparsers.add_parser("review-pr", help="Run one PR review from JSON + diff files.")
    review_pr.add_argument("--repo-root", type=Path, default=REPO_ROOT)
    review_pr.add_argument("--pr-json", type=Path, required=True)
    review_pr.add_argument("--pr-diff", type=Path, required=True)
    review_pr.add_argument("--mode", default="dataset")
    review_pr.add_argument("--max-findings", type=int, default=12)
    review_pr.add_argument("--disable-leansearch", action="store_true")
    review_pr.add_argument("--deep-review-mode", choices=["heuristic", "hybrid", "llm"], default="hybrid")
    review_pr.add_argument("--review-model")
    review_pr.add_argument("--review-base-url")
    review_pr.add_argument("--review-reasoning-effort")
    review_pr.add_argument("--include-evaluation", action="store_true")
    review_pr.add_argument("--evaluation-mode", choices=["heuristic", "llm"], default="heuristic")
    review_pr.add_argument("--judge-model")
    review_pr.add_argument("--judge-base-url")
    review_pr.add_argument("--judge-reasoning-effort")
    review_pr.add_argument("--judge-shortlist-k", type=int, default=4)
    review_pr.add_argument("--line-window", type=int, default=25)
    review_pr.add_argument("--output-dir", type=Path)

    review_code = subparsers.add_parser("review-code", help="Run one inline Lean code review.")
    review_code.add_argument("--repo-root", type=Path, default=REPO_ROOT)
    group = review_code.add_mutually_exclusive_group(required=True)
    group.add_argument("--code", help="Inline Lean code to review.")
    group.add_argument("--code-file", type=Path, help="Read Lean code from a file.")
    review_code.add_argument("--file-path", default="InlineReview.lean")
    review_code.add_argument("--title", default="Inline Lean code review")
    review_code.add_argument("--body", default="")
    review_code.add_argument("--import", dest="imports", action="append", default=[], help="Lean import to prepend. May be repeated.")
    review_code.add_argument("--prefix", default="")
    review_code.add_argument("--suffix", default="")
    review_code.add_argument("--mode", default="inline")
    review_code.add_argument("--max-findings", type=int, default=12)
    review_code.add_argument("--disable-leansearch", action="store_true")
    review_code.add_argument("--deep-review-mode", choices=["heuristic", "hybrid", "llm"], default="hybrid")
    review_code.add_argument("--review-model")
    review_code.add_argument("--review-base-url")
    review_code.add_argument("--review-reasoning-effort")
    review_code.add_argument("--include-evaluation", action="store_true")
    review_code.add_argument("--evaluation-mode", choices=["heuristic", "llm"], default="heuristic")
    review_code.add_argument("--judge-model")
    review_code.add_argument("--judge-base-url")
    review_code.add_argument("--judge-reasoning-effort")
    review_code.add_argument("--judge-shortlist-k", type=int, default=4)
    review_code.add_argument("--line-window", type=int, default=25)
    review_code.add_argument("--output-dir", type=Path)

    return parser.parse_args(argv)


def _default_output_dir(name: str) -> Path:
    return REPO_ROOT / "outputs" / "service" / name


def _write_result_bundle(output_dir: Path, result: dict[str, object]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "review.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)

    if args.command == "serve":
        app = create_app(repo_root=args.repo_root)
        uvicorn.run(app, host=args.host, port=args.port, reload=args.reload, log_level=args.log_level)
        return 0

    if args.command == "review-pr":
        result_dir = args.output_dir or _default_output_dir(args.pr_json.stem)
        case, review_result = review_case_from_paths(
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
        evaluation = None
        if args.include_evaluation:
            evaluation = evaluate_review_result(
                case,
                review_result,
                line_window=args.line_window,
                evaluation_mode=args.evaluation_mode,
                judge_model=args.judge_model,
                judge_base_url=args.judge_base_url,
                judge_reasoning_effort=args.judge_reasoning_effort,
                shortlist_k=args.judge_shortlist_k,
            )
        artifacts = write_review_artifacts(result_dir, case, review_result, evaluation=evaluation)
        print(json.dumps({"output_dir": str(result_dir), "artifacts": {k: str(v) for k, v in artifacts.items()}}, indent=2, ensure_ascii=False))
        return 0

    if args.command == "review-code":
        code_text = args.code if args.code is not None else args.code_file.read_text(encoding="utf-8")
        result_dir = args.output_dir or _default_output_dir(Path(args.file_path).stem)
        case = build_inline_review_case(
            code=code_text,
            file_path=args.file_path,
            title=args.title,
            body=args.body,
            imports=args.imports,
            prefix=args.prefix,
            suffix=args.suffix,
            mode=args.mode,
        )
        review_result = review_case(
            case,
            repo_root=args.repo_root,
            max_findings=args.max_findings,
            enable_leansearch=not args.disable_leansearch,
            deep_review_mode=args.deep_review_mode,
            deep_review_model=args.review_model,
            deep_review_base_url=args.review_base_url,
            deep_review_reasoning_effort=args.review_reasoning_effort,
        )
        evaluation = None
        if args.include_evaluation:
            evaluation = evaluate_review_result(
                case,
                review_result,
                line_window=args.line_window,
                evaluation_mode=args.evaluation_mode,
                judge_model=args.judge_model,
                judge_base_url=args.judge_base_url,
                judge_reasoning_effort=args.judge_reasoning_effort,
                shortlist_k=args.judge_shortlist_k,
            )
        write_review_artifacts(result_dir, case, review_result, evaluation=evaluation)
        print(json.dumps({"output_dir": str(result_dir)}, indent=2, ensure_ascii=False))
        return 0

    raise AssertionError(f"unsupported command: {args.command}")


if __name__ == "__main__":
    raise SystemExit(main())
