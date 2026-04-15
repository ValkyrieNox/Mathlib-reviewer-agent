#!/usr/bin/env python3
"""Evaluate generated PR reviews by comment-level recall against original review comments."""

from __future__ import annotations

import argparse
import json
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any


DEFAULT_CODEX_BIN = Path(
    "/usr/local/nvm/versions/node/v24.14.1/lib/node_modules/@openai/codex/"
    "node_modules/@openai/codex-linux-x64/vendor/x86_64-unknown-linux-musl/codex/codex"
)

PRINT_LOCK = threading.Lock()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-output-dir", type=Path, required=True)
    parser.add_argument("--codex-bin", type=Path, default=DEFAULT_CODEX_BIN)
    parser.add_argument("--judge-model", default="gpt-5.4")
    parser.add_argument("--judge-reasoning-effort", default="medium")
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--timeout-seconds", type=int, default=900)
    parser.add_argument("--force", action="store_true")
    return parser.parse_args()


def _load_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def extract_review_comments(original_json_path: Path) -> list[dict[str, Any]]:
    payload = _load_json(original_json_path)
    raw_threads = payload.get("reviewThreadsEnriched") or payload.get("reviewThreads", {}).get("nodes", [])
    comments: list[dict[str, Any]] = []
    if not isinstance(raw_threads, list):
        return comments

    comment_index = 0
    for thread_index, raw_thread in enumerate(raw_threads):
        if not isinstance(raw_thread, dict):
            continue
        thread_path = str(raw_thread.get("path") or "")
        thread_line = raw_thread.get("line")
        thread_original_line = raw_thread.get("originalLine")
        raw_comments = raw_thread.get("commentsFlat") or []
        if not isinstance(raw_comments, list):
            continue
        for raw_comment in raw_comments:
            if not isinstance(raw_comment, dict):
                continue
            body = str(raw_comment.get("body") or "").strip()
            if not body:
                continue
            comments.append(
                {
                    "comment_index": comment_index,
                    "thread_index": thread_index,
                    "database_id": raw_comment.get("databaseId"),
                    "author": (raw_comment.get("author") or {}).get("login"),
                    "path": str(raw_comment.get("path") or thread_path or ""),
                    "line": raw_comment.get("line") if isinstance(raw_comment.get("line"), int) else thread_line,
                    "original_line": (
                        raw_comment.get("originalLine")
                        if isinstance(raw_comment.get("originalLine"), int)
                        else thread_original_line
                    ),
                    "body": body,
                }
            )
            comment_index += 1
    return comments


def judge_schema() -> dict[str, Any]:
    return {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "comment_results": {
                "type": "array",
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "comment_index": {"type": "integer"},
                        "verdict": {
                            "type": "string",
                            "enum": ["same_issue", "partial_overlap", "no_match"],
                        },
                        "reason": {"type": "string"},
                    },
                    "required": ["comment_index", "verdict", "reason"],
                },
            },
            "judgment_summary": {"type": "string"},
        },
        "required": ["comment_results", "judgment_summary"],
    }


def build_judge_prompt(
    *,
    pr_id: int,
    title: str,
    generated_review: str,
    review_comments: list[dict[str, Any]],
) -> str:
    payload = {
        "task": (
            "Judge whether the generated PR review semantically covers each original GitHub review "
            "comment. Use each original review comment as its own scoring unit."
        ),
        "scoring_rule": {
            "same_issue": "The generated review clearly captures the same underlying concern as the original review comment.",
            "partial_overlap": "The generated review is related but does not fully capture the same concern.",
            "no_match": "The generated review does not capture that original review comment.",
        },
        "instructions": [
            "Treat the original review comments as the denominator for recall.",
            "Do not penalize the generated review for extra content beyond the original comments.",
            "Use semantics, not keyword overlap.",
            "A single generated review may cover multiple original comments.",
            "Return strict JSON only.",
        ],
        "pr_context": {
            "pr_id": pr_id,
            "title": title,
        },
        "generated_review": generated_review,
        "original_review_comments": review_comments,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def print_progress(message: str) -> None:
    with PRINT_LOCK:
        print(message, flush=True)


def run_comment_judge(
    *,
    per_pr_dir: Path,
    pr_id: int,
    title: str,
    generated_review: str,
    review_comments: list[dict[str, Any]],
    codex_bin: Path,
    judge_model: str,
    judge_reasoning_effort: str,
    timeout_seconds: int,
) -> dict[str, Any]:
    schema_path = per_pr_dir / "comment_judge_output_schema.json"
    prompt_path = per_pr_dir / "comment_judge_prompt.txt"
    last_message_path = per_pr_dir / "comment_judge_last_message.json"
    stdout_path = per_pr_dir / "comment_judge_stdout.txt"
    stderr_path = per_pr_dir / "comment_judge_stderr.txt"

    schema_path.write_text(json.dumps(judge_schema(), ensure_ascii=False, indent=2), encoding="utf-8")
    prompt_text = build_judge_prompt(
        pr_id=pr_id,
        title=title,
        generated_review=generated_review,
        review_comments=review_comments,
    )
    prompt_path.write_text(prompt_text, encoding="utf-8")

    command = [
        str(codex_bin),
        "exec",
        "-",
        "-C",
        str(per_pr_dir),
        "--skip-git-repo-check",
        "--ephemeral",
        "--color",
        "never",
        "-s",
        "read-only",
        "-m",
        judge_model,
        "-c",
        'approval_policy="never"',
        "-c",
        f'model_reasoning_effort="{judge_reasoning_effort}"',
        "--output-schema",
        str(schema_path),
        "-o",
        str(last_message_path),
    ]

    started_at = time.time()
    timed_out = False
    try:
        completed = subprocess.run(
            command,
            input=prompt_text,
            text=True,
            capture_output=True,
            timeout=timeout_seconds,
            check=False,
        )
        return_code = completed.returncode
        stdout = completed.stdout
        stderr = completed.stderr
    except subprocess.TimeoutExpired as exc:
        timed_out = True
        return_code = None
        stdout = exc.stdout or ""
        stderr = exc.stderr or ""

    stdout_path.write_text(stdout, encoding="utf-8")
    stderr_path.write_text(stderr, encoding="utf-8")
    elapsed_seconds = round(time.time() - started_at, 3)

    payload: dict[str, Any] = {}
    if last_message_path.exists():
        try:
            payload = json.loads(last_message_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            payload = {}

    raw_results = payload.get("comment_results")
    normalized_results: list[dict[str, Any]] = []
    if isinstance(raw_results, list):
        for item in raw_results:
            if not isinstance(item, dict):
                continue
            comment_index = item.get("comment_index")
            verdict = item.get("verdict")
            reason = item.get("reason")
            if not isinstance(comment_index, int):
                continue
            if verdict not in {"same_issue", "partial_overlap", "no_match"}:
                continue
            normalized_results.append(
                {
                    "comment_index": comment_index,
                    "verdict": verdict,
                    "reason": str(reason or ""),
                }
            )

    matched_comment_count = sum(1 for item in normalized_results if item["verdict"] == "same_issue")
    partial_comment_count = sum(1 for item in normalized_results if item["verdict"] == "partial_overlap")
    total_comment_count = len(review_comments)

    return {
        "status": "timeout" if timed_out else ("ok" if return_code == 0 else "error"),
        "return_code": return_code,
        "timed_out": timed_out,
        "elapsed_seconds": elapsed_seconds,
        "judge_model": judge_model,
        "judge_reasoning_effort": judge_reasoning_effort,
        "total_real_comment_count": total_comment_count,
        "matched_real_comment_count": matched_comment_count,
        "partial_real_comment_count": partial_comment_count,
        "comment_recall": round(matched_comment_count / total_comment_count, 4) if total_comment_count else None,
        "comment_results": normalized_results,
        "judgment_summary": str(payload.get("judgment_summary") or ""),
        "prompt_path": str(prompt_path),
        "output_schema_path": str(schema_path),
        "last_message_path": str(last_message_path),
        "stdout_path": str(stdout_path),
        "stderr_path": str(stderr_path),
        "stdout_tail": stdout[-4000:],
        "stderr_tail": stderr[-4000:],
    }


def evaluate_one(
    *,
    result_path: Path,
    codex_bin: Path,
    judge_model: str,
    judge_reasoning_effort: str,
    timeout_seconds: int,
    force: bool,
) -> dict[str, Any]:
    result = _load_json(result_path)
    per_pr_dir = result_path.parent
    output_path = per_pr_dir / "comment_recall_evaluation.json"
    if output_path.exists() and not force:
        return _load_json(output_path)

    original_json_path = Path(result["judge_original_json_path"])
    review_payload = _load_json(Path(result["review_input_json_path"]))
    review_comments = extract_review_comments(original_json_path)
    generated_review = str(result.get("last_message") or "")

    evaluation = run_comment_judge(
        per_pr_dir=per_pr_dir,
        pr_id=int(result["pr_id"]),
        title=str(review_payload.get("title") or ""),
        generated_review=generated_review,
        review_comments=review_comments,
        codex_bin=codex_bin,
        judge_model=judge_model,
        judge_reasoning_effort=judge_reasoning_effort,
        timeout_seconds=timeout_seconds,
    )
    output_path.write_text(json.dumps(evaluation, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"pr_id": int(result["pr_id"]), "evaluation": evaluation, "path": str(output_path)}


def summarize(run_output_dir: Path, evaluations: list[dict[str, Any]], args: argparse.Namespace) -> dict[str, Any]:
    total_real_comment_count = sum(item["evaluation"]["total_real_comment_count"] for item in evaluations)
    matched_real_comment_count = sum(item["evaluation"]["matched_real_comment_count"] for item in evaluations)
    partial_real_comment_count = sum(item["evaluation"]["partial_real_comment_count"] for item in evaluations)
    summary = {
        "run_output_dir": str(run_output_dir),
        "judge_model": args.judge_model,
        "judge_reasoning_effort": args.judge_reasoning_effort,
        "completed_pr_count": len(evaluations),
        "total_real_comment_count": total_real_comment_count,
        "matched_real_comment_count": matched_real_comment_count,
        "partial_real_comment_count": partial_real_comment_count,
        "comment_recall": round(matched_real_comment_count / total_real_comment_count, 4)
        if total_real_comment_count
        else None,
        "evaluations": evaluations,
    }
    return summary


def main() -> int:
    args = parse_args()
    if not args.codex_bin.exists():
        raise FileNotFoundError(f"codex binary not found: {args.codex_bin}")

    result_paths = sorted(args.run_output_dir.glob("per_pr/pr_*/result.json"))
    if not result_paths:
        raise FileNotFoundError(f"no result.json files found under {args.run_output_dir}")

    print_progress(f"starting comment-level recall evaluation for {len(result_paths)} PRs")
    evaluations: list[dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=args.max_workers) as executor:
        futures = {
            executor.submit(
                evaluate_one,
                result_path=result_path,
                codex_bin=args.codex_bin,
                judge_model=args.judge_model,
                judge_reasoning_effort=args.judge_reasoning_effort,
                timeout_seconds=args.timeout_seconds,
                force=args.force,
            ): result_path
            for result_path in result_paths
        }
        completed_count = 0
        for future in as_completed(futures):
            item = future.result()
            evaluations.append(item)
            completed_count += 1
            ev = item["evaluation"]
            print_progress(
                f"[{completed_count}/{len(result_paths)}] pr_{item['pr_id']}: "
                f"matched_comments={ev['matched_real_comment_count']}/{ev['total_real_comment_count']}"
            )

    evaluations.sort(key=lambda item: item["pr_id"])
    summary = summarize(args.run_output_dir, evaluations, args)
    summary_path = args.run_output_dir / "comment_recall_summary.json"
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print_progress(f"wrote comment recall summary to {summary_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
