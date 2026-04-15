#!/usr/bin/env python3
"""Run a prompt-driven Codex reviewer over a batch of PR JSON + diff pairs."""

from __future__ import annotations

import argparse
import json
import subprocess
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Any


REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_PROMPT_FILE = Path("/volume/rhxie/tongwen-research/mathlib-prompt/agent_b_prompt.core.txt")
DEFAULT_IDS_FILE = REPO_ROOT / "outputs" / "batch_eval" / "random100_llm_parallel_20260415" / "sampled_pr_ids.txt"
DEFAULT_SAMPLED_PRS_JSON = REPO_ROOT / "outputs" / "batch_eval" / "random100_llm_parallel_20260415" / "sampled_prs.json"
DEFAULT_OUTPUT_DIR = REPO_ROOT / "outputs" / "agent_b_prompt_codex_exec_random100_20260415"
DEFAULT_BLIND_MANIFEST = (
    REPO_ROOT
    / "outputs"
    / "batch_eval"
    / "random100_blind_inputs_20260415"
    / "redaction_manifest.json"
)
DEFAULT_BLIND_OUTPUT_DIR = REPO_ROOT / "outputs" / "agent_b_prompt_codex_exec_random100_blind_20260415"
DEFAULT_CODEX_BIN = Path(
    "/usr/local/nvm/versions/node/v24.14.1/lib/node_modules/@openai/codex/"
    "node_modules/@openai/codex-linux-x64/vendor/x86_64-unknown-linux-musl/codex/codex"
)

PRINT_LOCK = threading.Lock()


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prompt-file", type=Path, default=DEFAULT_PROMPT_FILE)
    parser.add_argument("--pr-ids-file", type=Path, default=DEFAULT_IDS_FILE)
    parser.add_argument("--sampled-prs-json", type=Path, default=DEFAULT_SAMPLED_PRS_JSON)
    parser.add_argument("--manifest-file", type=Path)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT_DIR)
    parser.add_argument("--codex-bin", type=Path, default=DEFAULT_CODEX_BIN)
    parser.add_argument("--model", default="gpt-5.4")
    parser.add_argument("--reasoning-effort", default="high")
    parser.add_argument("--judge-model")
    parser.add_argument("--judge-reasoning-effort", default="medium")
    parser.add_argument("--max-workers", type=int, default=4)
    parser.add_argument("--timeout-seconds", type=int, default=900)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--force", action="store_true")
    return parser.parse_args()


def load_pr_ids(path: Path) -> list[int]:
    ids: list[int] = []
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        stripped = raw_line.strip()
        if stripped:
            ids.append(int(stripped))
    return ids


def load_sampled_prs(path: Path) -> dict[int, dict[str, Any]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    return {
        int(Path(item["json_path"]).stem.split("_")[1]): item
        for item in payload
    }


def load_manifest_samples(path: Path) -> list[dict[str, Any]]:
    payload = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(payload, list):
        return [item for item in payload if isinstance(item, dict)]
    if isinstance(payload, dict):
        for key in ("samples", "items", "results"):
            raw_items = payload.get(key)
            if isinstance(raw_items, list):
                return [item for item in raw_items if isinstance(item, dict)]
    raise ValueError(f"unsupported manifest structure in {path}")


def normalize_default_samples(
    *,
    pr_ids: list[int],
    sampled_prs: dict[int, dict[str, Any]],
) -> list[dict[str, Any]]:
    normalized: list[dict[str, Any]] = []
    missing_ids: list[int] = []
    for pr_id in pr_ids:
        item = sampled_prs.get(pr_id)
        if item is None:
            missing_ids.append(pr_id)
            continue
        normalized.append(
            {
                "index": item.get("index"),
                "pr_id": pr_id,
                "review_json_path": item["json_path"],
                "judge_json_path": item["json_path"],
                "diff_path": item["diff_path"],
                "historical_thread_count": item.get("historical_thread_count"),
                "source_record": item,
            }
        )
    if missing_ids:
        raise KeyError(f"missing sampled PR metadata for ids: {missing_ids[:10]}")
    return normalized


def normalize_blind_samples(manifest_samples: list[dict[str, Any]]) -> list[dict[str, Any]]:
    normalized: list[dict[str, Any]] = []
    for item in manifest_samples:
        pr_id = item.get("pr_id")
        review_json_path = item.get("redacted_json_path")
        judge_json_path = item.get("original_json_path")
        diff_path = item.get("diff_path")
        if not isinstance(pr_id, int):
            continue
        if not all(isinstance(path, str) and path for path in (review_json_path, judge_json_path, diff_path)):
            continue
        normalized.append(
            {
                "index": item.get("index"),
                "pr_id": pr_id,
                "review_json_path": review_json_path,
                "judge_json_path": judge_json_path,
                "diff_path": diff_path,
                "historical_thread_count": None,
                "source_record": item,
            }
        )
    return normalized


def _copy_input(src: Path, dst: Path) -> None:
    dst.write_bytes(src.read_bytes())


def build_prompt(core_prompt: str, *, pr_id: int) -> str:
    instructions = [
        "You are acting as a mathlib PR reviewer.",
        "You must read both `./pr.json` and `./pr.diff` before deciding.",
        "Use `pr.diff` as the main evidence and `pr.json` for PR title/body/labels/review context.",
        "You only have these two artifacts, so do not claim to have compiled files or inspected post-change files outside the diff unless you can justify it from the provided artifacts.",
        "The prompt block below must be used in full exactly as provided.",
        "Interpret any `{{TARGET_FILE}}` placeholder in that prompt as the Lean code represented by this PR diff.",
        "Do not modify any files. This is a read-only review pass.",
        "Compress all concerns into one concise paragraph if you choose `REVISE:`.",
        f"This run is for PR #{pr_id}.",
        "",
        "Review policy:",
        core_prompt,
        "",
        "Return only the final review decision, exactly in one of these two forms:",
        "APPROVED",
        "REVISE: <one concise paragraph>",
    ]
    return "\n".join(instructions)


def parse_decision(message: str) -> dict[str, Any]:
    stripped = message.strip()
    if stripped == "APPROVED":
        return {"decision": "APPROVED", "reason": None, "format_ok": True}
    if stripped.startswith("REVISE:"):
        reason = stripped[len("REVISE:") :].strip() or None
        return {"decision": "REVISE", "reason": reason, "format_ok": True}
    return {"decision": "UNPARSEABLE", "reason": stripped or None, "format_ok": False}


def load_historical_threads(pr_json_path: Path) -> list[dict[str, Any]]:
    payload = json.loads(pr_json_path.read_text(encoding="utf-8"))
    raw_threads = payload.get("reviewThreadsEnriched") or payload.get("reviewThreads", {}).get("nodes", [])
    if not isinstance(raw_threads, list):
        return []

    threads: list[dict[str, Any]] = []
    for index, raw_thread in enumerate(raw_threads):
        if not isinstance(raw_thread, dict):
            continue
        comments = raw_thread.get("commentsFlat") or []
        bodies: list[str] = []
        if isinstance(comments, list):
            for comment in comments:
                if isinstance(comment, dict):
                    body = str(comment.get("body") or "").strip()
                    if body:
                        bodies.append(body)
        path = str(raw_thread.get("path") or "")
        line = raw_thread.get("line")
        original_line = raw_thread.get("originalLine")
        threads.append(
            {
                "thread_index": index,
                "path": path,
                "line": int(line) if isinstance(line, int) else None,
                "original_line": int(original_line) if isinstance(original_line, int) else None,
                "body": "\n".join(bodies).strip(),
            }
        )
    return threads


def judge_schema() -> dict[str, Any]:
    return {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "thread_results": {
                "type": "array",
                "items": {
                    "type": "object",
                    "additionalProperties": False,
                    "properties": {
                        "thread_index": {"type": "integer"},
                        "verdict": {
                            "type": "string",
                            "enum": ["same_issue", "partial_overlap", "no_match"],
                        },
                        "reason": {"type": "string"},
                    },
                    "required": ["thread_index", "verdict", "reason"],
                },
            },
            "judgment_summary": {"type": "string"},
        },
        "required": ["thread_results", "judgment_summary"],
    }


def build_judge_prompt(
    *,
    pr_id: int,
    title: str,
    review_text: str,
    threads: list[dict[str, Any]],
) -> str:
    payload = {
        "task": (
            "Judge whether the generated PR review captures the same underlying review issues as "
            "each historical GitHub review thread."
        ),
        "matching_standard": {
            "same_issue": "The generated review clearly captures essentially the same underlying concern.",
            "partial_overlap": "The generated review is related but materially broader, weaker, or only partially aligned.",
            "no_match": "The generated review does not capture the real concern of the historical thread.",
        },
        "instructions": [
            "Use semantics, not keyword overlap.",
            "A generated review may match multiple historical threads if it compresses related concerns.",
            "If the generated review is too vague to cover the thread's real issue, mark no_match.",
            "Do not reward generic negative wording unless it actually captures the thread's concern.",
            "Return strict JSON only.",
        ],
        "pr_context": {
            "pr_id": pr_id,
            "title": title,
        },
        "generated_review": review_text,
        "historical_threads": threads,
    }
    return json.dumps(payload, ensure_ascii=False, indent=2)


def run_judge(
    *,
    per_pr_dir: Path,
    pr_id: int,
    title: str,
    review_text: str,
    threads: list[dict[str, Any]],
    codex_bin: Path,
    judge_model: str,
    judge_reasoning_effort: str,
    timeout_seconds: int,
) -> dict[str, Any]:
    schema_path = per_pr_dir / "judge_output_schema.json"
    judge_prompt_path = per_pr_dir / "judge_prompt.txt"
    judge_last_message_path = per_pr_dir / "judge_last_message.json"
    judge_stdout_path = per_pr_dir / "judge_stdout.txt"
    judge_stderr_path = per_pr_dir / "judge_stderr.txt"

    schema_path.write_text(json.dumps(judge_schema(), ensure_ascii=False, indent=2), encoding="utf-8")
    judge_prompt = build_judge_prompt(
        pr_id=pr_id,
        title=title,
        review_text=review_text,
        threads=threads,
    )
    judge_prompt_path.write_text(judge_prompt, encoding="utf-8")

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
        str(judge_last_message_path),
    ]

    started_at = time.time()
    timed_out = False
    try:
        completed = subprocess.run(
            command,
            input=judge_prompt,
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

    judge_stdout_path.write_text(stdout, encoding="utf-8")
    judge_stderr_path.write_text(stderr, encoding="utf-8")
    elapsed_seconds = round(time.time() - started_at, 3)

    payload: dict[str, Any] = {}
    if judge_last_message_path.exists():
        try:
            payload = json.loads(judge_last_message_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            payload = {}

    thread_results = payload.get("thread_results")
    if not isinstance(thread_results, list):
        thread_results = []
    normalized_results: list[dict[str, Any]] = []
    for item in thread_results:
        if not isinstance(item, dict):
            continue
        thread_index = item.get("thread_index")
        verdict = item.get("verdict")
        reason = item.get("reason")
        if not isinstance(thread_index, int):
            continue
        if verdict not in {"same_issue", "partial_overlap", "no_match"}:
            continue
        normalized_results.append(
            {
                "thread_index": thread_index,
                "verdict": verdict,
                "reason": str(reason or ""),
            }
        )

    matched_thread_count = sum(1 for item in normalized_results if item["verdict"] == "same_issue")
    partial_thread_count = sum(1 for item in normalized_results if item["verdict"] == "partial_overlap")
    thread_count = len(threads)
    return {
        "status": "timeout" if timed_out else ("ok" if return_code == 0 else "error"),
        "return_code": return_code,
        "timed_out": timed_out,
        "elapsed_seconds": elapsed_seconds,
        "judge_model": judge_model,
        "judge_reasoning_effort": judge_reasoning_effort,
        "thread_count": thread_count,
        "matched_thread_count": matched_thread_count,
        "partial_thread_count": partial_thread_count,
        "thread_recall_proxy": round(matched_thread_count / thread_count, 4) if thread_count else None,
        "pr_hit": matched_thread_count > 0,
        "pr_partial_only": matched_thread_count == 0 and partial_thread_count > 0,
        "judgment_summary": str(payload.get("judgment_summary") or ""),
        "thread_results": normalized_results,
        "judge_prompt_path": str(judge_prompt_path),
        "judge_output_schema_path": str(schema_path),
        "judge_last_message_path": str(judge_last_message_path),
        "judge_stdout_path": str(judge_stdout_path),
        "judge_stderr_path": str(judge_stderr_path),
        "judge_stdout_tail": stdout[-4000:],
        "judge_stderr_tail": stderr[-4000:],
    }


def run_one(
    *,
    sample_item: dict[str, Any],
    output_dir: Path,
    codex_bin: Path,
    model: str,
    reasoning_effort: str,
    judge_model: str,
    judge_reasoning_effort: str,
    timeout_seconds: int,
    core_prompt: str,
    force: bool,
) -> dict[str, Any]:
    pr_id = int(sample_item["pr_id"])
    per_pr_dir = output_dir / "per_pr" / f"pr_{pr_id}"
    per_pr_dir.mkdir(parents=True, exist_ok=True)

    result_path = per_pr_dir / "result.json"
    if result_path.exists() and not force:
        return json.loads(result_path.read_text(encoding="utf-8"))

    review_json = Path(sample_item["review_json_path"])
    judge_json = Path(sample_item["judge_json_path"])
    source_diff = Path(sample_item["diff_path"])
    review_payload = json.loads(review_json.read_text(encoding="utf-8"))
    local_json = per_pr_dir / "pr.json"
    local_diff = per_pr_dir / "pr.diff"
    prompt_path = per_pr_dir / "prompt_used.txt"
    last_message_path = per_pr_dir / "last_message.txt"
    stdout_path = per_pr_dir / "stdout.txt"
    stderr_path = per_pr_dir / "stderr.txt"

    _copy_input(review_json, local_json)
    _copy_input(source_diff, local_diff)

    prompt_text = build_prompt(core_prompt, pr_id=pr_id)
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
        model,
        "-c",
        'approval_policy="never"',
        "-c",
        f'model_reasoning_effort="{reasoning_effort}"',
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

    elapsed_seconds = round(time.time() - started_at, 3)
    stdout_path.write_text(stdout, encoding="utf-8")
    stderr_path.write_text(stderr, encoding="utf-8")

    last_message = last_message_path.read_text(encoding="utf-8") if last_message_path.exists() else ""
    parsed = parse_decision(last_message)
    historical_threads = load_historical_threads(judge_json)
    evaluation_path = per_pr_dir / "evaluation.json"
    if not last_message.strip():
        evaluation = {
            "status": "skipped",
            "reason": "empty_review",
            "thread_count": len(historical_threads),
            "matched_thread_count": 0,
            "partial_thread_count": 0,
            "thread_recall_proxy": 0.0 if historical_threads else None,
            "pr_hit": False,
            "pr_partial_only": False,
            "thread_results": [],
        }
    else:
        evaluation = run_judge(
            per_pr_dir=per_pr_dir,
            pr_id=pr_id,
            title=str(review_payload.get("title") or ""),
            review_text=last_message,
            threads=historical_threads,
            codex_bin=codex_bin,
            judge_model=judge_model,
            judge_reasoning_effort=judge_reasoning_effort,
            timeout_seconds=timeout_seconds,
        )
    evaluation_path.write_text(json.dumps(evaluation, ensure_ascii=False, indent=2), encoding="utf-8")

    result = {
        "pr_id": pr_id,
        "status": "timeout" if timed_out else ("ok" if return_code == 0 else "error"),
        "return_code": return_code,
        "timed_out": timed_out,
        "elapsed_seconds": elapsed_seconds,
        "decision": parsed["decision"],
        "decision_reason": parsed["reason"],
        "format_ok": parsed["format_ok"],
        "historical_thread_count": len(historical_threads),
        "matched_thread_count": evaluation.get("matched_thread_count"),
        "partial_thread_count": evaluation.get("partial_thread_count"),
        "thread_recall_proxy": evaluation.get("thread_recall_proxy"),
        "pr_hit": evaluation.get("pr_hit"),
        "pr_partial_only": evaluation.get("pr_partial_only"),
        "review_input_json_path": str(review_json),
        "judge_original_json_path": str(judge_json),
        "source_diff_path": str(source_diff),
        "local_json_path": str(local_json),
        "local_diff_path": str(local_diff),
        "prompt_path": str(prompt_path),
        "last_message_path": str(last_message_path),
        "stdout_path": str(stdout_path),
        "stderr_path": str(stderr_path),
        "evaluation_path": str(evaluation_path),
        "last_message": last_message,
        "stdout_tail": stdout[-4000:],
        "stderr_tail": stderr[-4000:],
        "model": model,
        "reasoning_effort": reasoning_effort,
        "judge_model": judge_model,
        "judge_reasoning_effort": judge_reasoning_effort,
        "evaluation": evaluation,
        "source_record": sample_item.get("source_record"),
    }
    result_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


def print_progress(message: str) -> None:
    with PRINT_LOCK:
        print(message, flush=True)


def summarize(results: list[dict[str, Any]], *, args: argparse.Namespace, sampled_items: list[dict[str, Any]]) -> dict[str, Any]:
    total_historical_threads = sum(int(item.get("historical_thread_count") or 0) for item in results)
    matched_historical_threads = sum(int(item.get("matched_thread_count") or 0) for item in results)
    partial_historical_threads = sum(int(item.get("partial_thread_count") or 0) for item in results)
    summary = {
        "generated_at_epoch": time.time(),
        "prompt_file": str(args.prompt_file),
        "pr_ids_file": str(args.pr_ids_file),
        "sampled_prs_json": str(args.sampled_prs_json),
        "output_dir": str(args.output_dir),
        "codex_bin": str(args.codex_bin),
        "model": args.model,
        "reasoning_effort": args.reasoning_effort,
        "judge_model": args.judge_model or args.model,
        "judge_reasoning_effort": args.judge_reasoning_effort,
        "max_workers": args.max_workers,
        "timeout_seconds": args.timeout_seconds,
        "requested_pr_count": len(sampled_items),
        "completed_pr_count": len(results),
        "ok_count": sum(1 for item in results if item["status"] == "ok"),
        "error_count": sum(1 for item in results if item["status"] == "error"),
        "timeout_count": sum(1 for item in results if item["status"] == "timeout"),
        "approved_count": sum(1 for item in results if item["decision"] == "APPROVED"),
        "revise_count": sum(1 for item in results if item["decision"] == "REVISE"),
        "unparseable_count": sum(1 for item in results if item["decision"] == "UNPARSEABLE"),
        "format_ok_count": sum(1 for item in results if item["format_ok"]),
        "pr_hit_count": sum(1 for item in results if item.get("pr_hit")),
        "correct_count": sum(1 for item in results if item.get("pr_hit")),
        "pr_hit_rate": round(
            sum(1 for item in results if item.get("pr_hit")) / len(results),
            4,
        ) if results else None,
        "correct_rate": round(
            sum(1 for item in results if item.get("pr_hit")) / len(results),
            4,
        ) if results else None,
        "pr_partial_only_count": sum(1 for item in results if item.get("pr_partial_only")),
        "total_historical_threads": total_historical_threads,
        "matched_historical_threads": matched_historical_threads,
        "partial_historical_threads": partial_historical_threads,
        "thread_recall_proxy": round(
            matched_historical_threads / total_historical_threads,
            4,
        ) if total_historical_threads else None,
        "decision_revise_rate": round(
            sum(1 for item in results if item["decision"] == "REVISE") / len(results),
            4,
        ) if results else None,
        "avg_elapsed_seconds": round(
            sum(item["elapsed_seconds"] for item in results) / len(results),
            3,
        ) if results else None,
        "results": results,
    }
    return summary


def main() -> int:
    args = parse_args()
    if args.manifest_file and args.output_dir == DEFAULT_OUTPUT_DIR:
        args.output_dir = DEFAULT_BLIND_OUTPUT_DIR
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "per_pr").mkdir(parents=True, exist_ok=True)

    if not args.codex_bin.exists():
        raise FileNotFoundError(f"codex binary not found: {args.codex_bin}")

    core_prompt = args.prompt_file.read_text(encoding="utf-8")
    if args.manifest_file:
        sampled_items = normalize_blind_samples(load_manifest_samples(args.manifest_file))
    else:
        pr_ids = load_pr_ids(args.pr_ids_file)
        sampled_prs = load_sampled_prs(args.sampled_prs_json)
        sampled_items = normalize_default_samples(pr_ids=pr_ids, sampled_prs=sampled_prs)
    if args.limit is not None:
        sampled_items = sampled_items[: args.limit]

    manifest_path = args.output_dir / "selected_prs.json"
    manifest_path.write_text(json.dumps(sampled_items, ensure_ascii=False, indent=2), encoding="utf-8")

    print_progress(f"starting codex batch for {len(sampled_items)} PRs")
    results: list[dict[str, Any]] = []

    with ThreadPoolExecutor(max_workers=args.max_workers) as executor:
        futures = {
            executor.submit(
                run_one,
                sample_item=item,
                output_dir=args.output_dir,
                codex_bin=args.codex_bin,
                model=args.model,
                reasoning_effort=args.reasoning_effort,
                judge_model=args.judge_model or args.model,
                judge_reasoning_effort=args.judge_reasoning_effort,
                timeout_seconds=args.timeout_seconds,
                core_prompt=core_prompt,
                force=args.force,
            ): int(item["pr_id"])
            for item in sampled_items
        }

        completed_count = 0
        for future in as_completed(futures):
            pr_id = futures[future]
            result = future.result()
            results.append(result)
            completed_count += 1
            print_progress(
                f"[{completed_count}/{len(sampled_items)}] "
                f"pr_{pr_id}: status={result['status']} decision={result['decision']} "
                f"hit={result.get('pr_hit')} elapsed={result['elapsed_seconds']}s"
            )

    results.sort(key=lambda item: item["pr_id"])
    summary = summarize(results, args=args, sampled_items=sampled_items)
    summary_path = args.output_dir / "summary.json"
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print_progress(f"wrote summary to {summary_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
