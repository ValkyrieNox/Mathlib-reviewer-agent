#!/usr/bin/env python3
"""Batch blind evaluation helper and lightweight reviewer service wrapper.

This helper stays outside reviewer core modules and supports two workflows:
1. Re-run a blinded PR batch evaluation from a redaction manifest.
2. Serve the reviewer behind a small HTTP JSON API for PR-file and raw-code inputs.
"""

from __future__ import annotations

import argparse
import json
import os
import statistics
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import asdict
from datetime import datetime, timezone
from hashlib import sha1
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import urlparse


REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from mathlib_review_agent.reviewer.evaluate import evaluate_review_result
from mathlib_review_agent.reviewer.input_adapter import load_review_case_from_paths
from mathlib_review_agent.reviewer.models import (
    CommitSummary,
    HistoricalReviewThread,
    PRComment,
    PRReview,
    PRReviewCase,
    ReviewThreadComment,
)
from mathlib_review_agent.reviewer.orchestrator import review_case
from mathlib_review_agent.reviewer.diff_parser import parse_unified_diff
from mathlib_review_agent.reviewer.render import write_review_artifacts


DEFAULT_REVIEW_MODEL = os.getenv("OPENAI_MODEL", "gpt-5.4")
DEFAULT_REVIEW_BASE_URL = os.getenv("OPENAI_BASE_URL")
DEFAULT_REVIEW_REASONING_EFFORT = os.getenv("OPENAI_REASONING_EFFORT", "high")


def _utc_now() -> str:
    return datetime.now(timezone.utc).isoformat()


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def _write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def _load_redaction_manifest(manifest_path: Path) -> list[dict[str, Any]]:
    payload = _read_json(manifest_path)
    samples = payload.get("samples", [])
    if not isinstance(samples, list):
        raise ValueError(f"invalid manifest samples in {manifest_path}")
    normalized: list[dict[str, Any]] = []
    for item in samples:
        if not isinstance(item, dict):
            continue
        normalized.append(item)
    return normalized


def _stable_case_id(text: str) -> int:
    digest = sha1(text.encode("utf-8")).hexdigest()[:12]
    return int(digest, 16) % 10**9


def _synthesize_unified_diff(file_path: str, code: str) -> str:
    lines = code.splitlines()
    if not lines:
        lines = [""]
    body = "\n".join(f"+{line}" for line in lines)
    return (
        f"diff --git a/{file_path} b/{file_path}\n"
        f"new file mode 100644\n"
        f"--- /dev/null\n"
        f"+++ b/{file_path}\n"
        f"@@ -0,0 +1,{len(lines)} @@\n"
        f"{body}\n"
    )


def _synthetic_case_from_code(
    *,
    code: str,
    file_path: str,
    title: str,
    body: str,
) -> PRReviewCase:
    diff_raw = _synthesize_unified_diff(file_path, code)
    diff_files = parse_unified_diff(diff_raw)
    synthetic_id = _stable_case_id(f"{file_path}\n{title}\n{body}\n{code}")
    return PRReviewCase(
        pr_id=synthetic_id,
        title=title,
        body=body,
        author="inline-code-user",
        base_ref="",
        head_ref="",
        state="OPEN",
        created_at=None,
        updated_at=None,
        merged_at=None,
        is_draft=False,
        labels=[],
        comments=[],
        reviews=[],
        review_threads=[],
        commits=[],
        diff_raw=diff_raw,
        diff_files=diff_files,
        mode="code",
        source_json_path=None,
        source_diff_path=None,
    )


def _sum_if_int(values: list[Any]) -> int:
    total = 0
    for value in values:
        if isinstance(value, int):
            total += value
    return total


def _median_or_zero(values: list[int]) -> float:
    return float(statistics.median(values)) if values else 0.0


def _build_summary(
    *,
    run_name: str,
    manifest_path: Path,
    samples: list[dict[str, Any]],
    per_pr: list[dict[str, Any]],
    failures: list[dict[str, Any]],
    review_model: str | None,
    review_base_url: str | None,
    review_reasoning_effort: str | None,
    deep_review_mode: str,
    evaluation_mode: str,
    judge_model: str | None,
    judge_base_url: str | None,
    judge_reasoning_effort: str | None,
    line_window: int,
    enable_leansearch: bool,
    workers: int,
) -> dict[str, Any]:
    pr_hit_count = sum(1 for item in per_pr if item["matched_thread_count"] > 0)
    pr_partial_only_count = sum(
        1
        for item in per_pr
        if item["matched_thread_count"] == 0 and item["partial_thread_count"] > 0
    )
    total_historical_threads = _sum_if_int([item["historical_thread_count"] for item in per_pr])
    matched_historical_threads = _sum_if_int([item["matched_thread_count"] for item in per_pr])
    total_matched_findings = _sum_if_int([item["matched_finding_count"] for item in per_pr])
    total_findings = _sum_if_int([item["finding_count"] for item in per_pr])
    avg_findings_per_pr = round(total_findings / len(per_pr), 3) if per_pr else 0.0
    median_findings_per_pr = _median_or_zero([int(item["finding_count"]) for item in per_pr])
    threaded_prs = sum(1 for item in per_pr if item["historical_thread_count"] > 0)
    matched_thread_rate = round(matched_historical_threads / total_historical_threads, 3) if total_historical_threads else None
    matched_finding_rate = round(total_matched_findings / total_findings, 3) if total_findings else None

    return {
        "run_name": run_name,
        "generated_at": _utc_now(),
        "manifest_path": str(manifest_path),
        "sample_count": len(samples),
        "processed_pr_count": len(per_pr),
        "failed_pr_count": len(failures),
        "pr_hit_count": pr_hit_count,
        "pr_hit_rate": round(pr_hit_count / len(per_pr), 3) if per_pr else None,
        "pr_partial_only_count": pr_partial_only_count,
        "threaded_pr_count": threaded_prs,
        "total_historical_threads": total_historical_threads,
        "matched_historical_threads": matched_historical_threads,
        "correct_rate": matched_thread_rate,
        "historical_thread_correct_rate": matched_thread_rate,
        "thread_recall_proxy": matched_thread_rate,
        "total_matched_findings": total_matched_findings,
        "total_findings": total_findings,
        "matched_finding_rate": matched_finding_rate,
        "avg_findings_per_pr": avg_findings_per_pr,
        "median_findings_per_pr": median_findings_per_pr,
        "line_window": line_window,
        "enable_leansearch": enable_leansearch,
        "workers": workers,
        "review_model": review_model,
        "review_base_url": review_base_url,
        "review_reasoning_effort": review_reasoning_effort,
        "deep_review_mode": deep_review_mode,
        "evaluation_mode": evaluation_mode,
        "judge_model": judge_model,
        "judge_base_url": judge_base_url,
        "judge_reasoning_effort": judge_reasoning_effort,
        "failed_pr_ids": [item["pr_id"] for item in failures],
        "selected_pr_ids": [item["pr_id"] for item in samples],
    }


def _per_pr_summary(
    *,
    pr_id: int,
    review_input_json_path: Path,
    original_json_path: Path,
    diff_path: Path,
    result: Any,
    evaluation: dict[str, Any],
) -> dict[str, Any]:
    summary = evaluation["summary"]
    return {
        "pr_id": pr_id,
        "review_input_json_path": str(review_input_json_path),
        "original_json_path": str(original_json_path),
        "diff_path": str(diff_path),
        "finding_count": len(result.findings),
        "historical_thread_count": summary["historical_thread_count"],
        "matched_thread_count": summary["matched_thread_count"],
        "partial_thread_count": summary.get("partial_thread_count", 0),
        "unmatched_thread_count": summary["unmatched_thread_count"],
        "matched_finding_count": summary["matched_finding_count"],
        "unmatched_finding_count": summary["unmatched_finding_count"],
        "recall_proxy": summary["recall_proxy"],
        "precision_proxy": summary["precision_proxy"],
        "deep_review_mode": result.deep_review_mode,
        "evaluation_mode": summary["evaluation_mode"],
        "matched_threads": evaluation["matched_threads"],
        "partial_threads": evaluation["partial_threads"],
        "unmatched_threads": evaluation["unmatched_threads"],
    }


def _write_progress(
    *,
    path: Path,
    sample_count: int,
    completed_prs: list[dict[str, Any]],
    failures: list[dict[str, Any]],
) -> None:
    payload = {
        "generated_at": _utc_now(),
        "sample_count": sample_count,
        "completed_count": len(completed_prs),
        "failed_count": len(failures),
        "completed_pr_ids": [item["pr_id"] for item in completed_prs],
        "failed_pr_ids": [item["pr_id"] for item in failures if item.get("pr_id") is not None],
    }
    _write_json(path, payload)


def _run_blind_case(
    sample: dict[str, Any],
    *,
    repo_root: Path,
    output_dir: Path,
    max_findings: int,
    enable_leansearch: bool,
    deep_review_mode: str,
    review_model: str | None,
    review_base_url: str | None,
    review_reasoning_effort: str | None,
    evaluation_mode: str,
    judge_model: str | None,
    judge_base_url: str | None,
    judge_reasoning_effort: str | None,
    line_window: int,
    judge_shortlist_k: int,
    write_per_pr: bool,
) -> dict[str, Any]:
    pr_id = int(sample["pr_id"])
    redacted_json_path = Path(sample["redacted_json_path"])
    original_json_path = Path(sample["original_json_path"])
    diff_path = Path(sample["diff_path"])

    review_case_obj = load_review_case_from_paths(redacted_json_path, diff_path, mode="dataset")
    gold_case_obj = load_review_case_from_paths(original_json_path, diff_path, mode="dataset")
    result = review_case(
        review_case_obj,
        repo_root=repo_root,
        max_findings=max_findings,
        enable_leansearch=enable_leansearch,
        deep_review_mode=deep_review_mode,
        deep_review_model=review_model,
        deep_review_base_url=review_base_url,
        deep_review_reasoning_effort=review_reasoning_effort,
    )
    evaluation = evaluate_review_result(
        gold_case_obj,
        result,
        line_window=line_window,
        evaluation_mode=evaluation_mode,
        judge_model=judge_model,
        judge_base_url=judge_base_url,
        judge_reasoning_effort=judge_reasoning_effort,
        shortlist_k=judge_shortlist_k,
    )
    if write_per_pr:
        write_review_artifacts(output_dir / f"pr_{pr_id}", review_case_obj, result, evaluation=evaluation)
    return {
        "pr_id": pr_id,
        "review_case": review_case_obj,
        "gold_case": gold_case_obj,
        "result": result,
        "evaluation": evaluation,
        "sample": sample,
    }


def _render_report(summary: dict[str, Any], per_pr: list[dict[str, Any]], failures: list[dict[str, Any]]) -> str:
    lines = [
        "# Blind Batch Evaluation Report",
        "",
        f"Run: `{summary['run_name']}`",
        f"Manifest: `{summary['manifest_path']}`",
        f"Processed PRs: {summary['processed_pr_count']} / {summary['sample_count']}",
        f"Failures: {summary['failed_pr_count']}",
        f"PR hits: {summary['pr_hit_count']} ({summary['pr_hit_rate']})",
        f"Partial-only PRs: {summary['pr_partial_only_count']}",
        f"Historical threads: {summary['total_historical_threads']}",
        f"Matched historical threads: {summary['matched_historical_threads']}",
        f"Thread recall proxy: {summary['thread_recall_proxy']}",
        f"Total findings: {summary['total_findings']}",
        f"Matched findings: {summary['total_matched_findings']}",
        f"Matched finding rate: {summary['matched_finding_rate']}",
        f"Average findings / PR: {summary['avg_findings_per_pr']}",
        f"Median findings / PR: {summary['median_findings_per_pr']}",
        "",
        "## Top PRs",
    ]
    ranked = sorted(
        per_pr,
        key=lambda item: (
            -int(item["matched_thread_count"]),
            -int(item["partial_thread_count"]),
            -int(item["finding_count"]),
            item["pr_id"],
        ),
    )
    for item in ranked[:15]:
        lines.append(
            f"- PR #{item['pr_id']}: threads {item['matched_thread_count']}/{item['historical_thread_count']}, "
            f"partial {item['partial_thread_count']}, findings {item['finding_count']}"
        )
    if failures:
        lines.extend(["", "## Failures"])
        for item in failures[:20]:
            lines.append(f"- PR #{item['pr_id']}: {item['error']}")
    return "\n".join(lines) + "\n"


def run_blind_batch_eval(
    *,
    repo_root: Path,
    manifest_path: Path,
    output_dir: Path,
    max_findings: int,
    enable_leansearch: bool,
    deep_review_mode: str,
    review_model: str | None,
    review_base_url: str | None,
    review_reasoning_effort: str | None,
    evaluation_mode: str,
    judge_model: str | None,
    judge_base_url: str | None,
    judge_reasoning_effort: str | None,
    judge_shortlist_k: int,
    line_window: int,
    workers: int,
    write_per_pr: bool,
) -> dict[str, Any]:
    samples = _load_redaction_manifest(manifest_path)
    output_dir.mkdir(parents=True, exist_ok=True)
    _write_text(output_dir / "sampled_pr_ids.txt", "\n".join(str(item["pr_id"]) for item in samples) + "\n")
    _write_json(output_dir / "run_manifest.json", {
        "manifest_path": str(manifest_path),
        "generated_at": _utc_now(),
        "sample_count": len(samples),
        "samples": samples,
        "review_model": review_model,
        "review_base_url": review_base_url,
        "review_reasoning_effort": review_reasoning_effort,
        "deep_review_mode": deep_review_mode,
        "evaluation_mode": evaluation_mode,
        "judge_model": judge_model,
        "judge_base_url": judge_base_url,
        "judge_reasoning_effort": judge_reasoning_effort,
        "judge_shortlist_k": judge_shortlist_k,
        "line_window": line_window,
        "enable_leansearch": enable_leansearch,
        "workers": workers,
    })

    per_pr: list[dict[str, Any]] = []
    failures: list[dict[str, Any]] = []
    per_pr_dir = output_dir / "per_pr"
    per_pr_dir.mkdir(parents=True, exist_ok=True)
    progress_path = output_dir / "progress.json"
    per_pr_summary_path = output_dir / "per_pr_summary.jsonl"
    if per_pr_summary_path.exists():
        per_pr_summary_path.unlink()

    futures = []
    with ThreadPoolExecutor(max_workers=max(1, workers)) as executor:
        for sample in samples:
            futures.append(
                executor.submit(
                    _run_blind_case,
                    sample,
                    repo_root=repo_root,
                    output_dir=per_pr_dir,
                    max_findings=max_findings,
                    enable_leansearch=enable_leansearch,
                    deep_review_mode=deep_review_mode,
                    review_model=review_model,
                    review_base_url=review_base_url,
                    review_reasoning_effort=review_reasoning_effort,
                    evaluation_mode=evaluation_mode,
                    judge_model=judge_model,
                    judge_base_url=judge_base_url,
                    judge_reasoning_effort=judge_reasoning_effort,
                    line_window=line_window,
                    judge_shortlist_k=judge_shortlist_k,
                    write_per_pr=write_per_pr,
                )
            )
        for future in as_completed(futures):
            try:
                payload = future.result()
            except Exception as exc:  # pragma: no cover - batch execution dependent
                failures.append({"pr_id": None, "error": str(exc)})
                _write_progress(
                    path=progress_path,
                    sample_count=len(samples),
                    completed_prs=per_pr,
                    failures=failures,
                )
                continue
            item = _per_pr_summary(
                pr_id=payload["pr_id"],
                review_input_json_path=Path(payload["sample"]["redacted_json_path"]),
                original_json_path=Path(payload["sample"]["original_json_path"]),
                diff_path=Path(payload["sample"]["diff_path"]),
                result=payload["result"],
                evaluation=payload["evaluation"],
            )
            per_pr.append(item)
            with per_pr_summary_path.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(item, ensure_ascii=False) + "\n")
            if len(per_pr) % 5 == 0 or len(per_pr) == len(samples):
                _write_progress(
                    path=progress_path,
                    sample_count=len(samples),
                    completed_prs=per_pr,
                    failures=failures,
                )

    per_pr.sort(key=lambda item: item["pr_id"])
    with per_pr_summary_path.open("w", encoding="utf-8") as fh:
        for item in per_pr:
            fh.write(json.dumps(item, ensure_ascii=False) + "\n")
    _write_progress(
        path=progress_path,
        sample_count=len(samples),
        completed_prs=per_pr,
        failures=failures,
    )

    summary = _build_summary(
        run_name=output_dir.name,
        manifest_path=manifest_path,
        samples=samples,
        per_pr=per_pr,
        failures=failures,
        review_model=review_model,
        review_base_url=review_base_url,
        review_reasoning_effort=review_reasoning_effort,
        deep_review_mode=deep_review_mode,
        evaluation_mode=evaluation_mode,
        judge_model=judge_model,
        judge_base_url=judge_base_url,
        judge_reasoning_effort=judge_reasoning_effort,
        line_window=line_window,
        enable_leansearch=enable_leansearch,
        workers=workers,
    )
    _write_json(output_dir / "summary.json", summary)
    _write_text(output_dir / "report.md", _render_report(summary, per_pr, failures))
    return {
        "summary": summary,
        "per_pr": per_pr,
        "failures": failures,
    }


def _response_json(handler: BaseHTTPRequestHandler, status: int, payload: dict[str, Any]) -> None:
    body = json.dumps(payload, indent=2, ensure_ascii=False).encode("utf-8")
    handler.send_response(status)
    handler.send_header("Content-Type", "application/json; charset=utf-8")
    handler.send_header("Content-Length", str(len(body)))
    handler.end_headers()
    handler.wfile.write(body)


def _read_request_json(handler: BaseHTTPRequestHandler) -> dict[str, Any]:
    content_length = int(handler.headers.get("Content-Length", "0"))
    raw = handler.rfile.read(content_length) if content_length > 0 else b"{}"
    return json.loads(raw.decode("utf-8"))


def _review_pr_payload(payload: dict[str, Any], *, repo_root: Path) -> dict[str, Any]:
    pr_json_path = Path(payload["pr_json_path"])
    pr_diff_path = Path(payload["pr_diff_path"])
    gold_json_path = Path(payload.get("gold_json_path") or pr_json_path)
    max_findings = int(payload.get("max_findings", 12))
    enable_leansearch = bool(payload.get("enable_leansearch", True))
    deep_review_mode = str(payload.get("deep_review_mode", "hybrid"))
    review_model = payload.get("review_model")
    review_base_url = payload.get("review_base_url")
    review_reasoning_effort = payload.get("review_reasoning_effort")
    evaluation_mode = str(payload.get("evaluation_mode", "llm"))
    judge_model = payload.get("judge_model")
    judge_base_url = payload.get("judge_base_url")
    judge_reasoning_effort = payload.get("judge_reasoning_effort")
    line_window = int(payload.get("line_window", 25))
    judge_shortlist_k = int(payload.get("judge_shortlist_k", 4))

    review_case_obj = load_review_case_from_paths(pr_json_path, pr_diff_path, mode="dataset")
    gold_case_obj = load_review_case_from_paths(gold_json_path, pr_diff_path, mode="dataset")
    result = review_case(
        review_case_obj,
        repo_root=repo_root,
        max_findings=max_findings,
        enable_leansearch=enable_leansearch,
        deep_review_mode=deep_review_mode,
        deep_review_model=review_model,
        deep_review_base_url=review_base_url,
        deep_review_reasoning_effort=review_reasoning_effort,
    )
    evaluation = evaluate_review_result(
        gold_case_obj,
        result,
        line_window=line_window,
        evaluation_mode=evaluation_mode,
        judge_model=judge_model,
        judge_base_url=judge_base_url,
        judge_reasoning_effort=judge_reasoning_effort,
        shortlist_k=judge_shortlist_k,
    )
    return {
        "case": {
            "pr_id": review_case_obj.pr_id,
            "title": review_case_obj.title,
            "source_json_path": review_case_obj.source_json_path,
            "source_diff_path": review_case_obj.source_diff_path,
        },
        "review_result": json.loads(json.dumps(asdict(result), ensure_ascii=False)),
        "evaluation": evaluation,
    }


def _review_code_payload(payload: dict[str, Any], *, repo_root: Path) -> dict[str, Any]:
    code = str(payload["code"])
    file_path = str(payload.get("file_path") or "Scratch.lean")
    title = str(payload.get("title") or f"Code review for {file_path}")
    body = str(payload.get("body") or "Inline code review request.")
    max_findings = int(payload.get("max_findings", 12))
    enable_leansearch = bool(payload.get("enable_leansearch", True))
    deep_review_mode = str(payload.get("deep_review_mode", "hybrid"))
    review_model = payload.get("review_model")
    review_base_url = payload.get("review_base_url")
    review_reasoning_effort = payload.get("review_reasoning_effort")

    case = _synthetic_case_from_code(code=code, file_path=file_path, title=title, body=body)
    result = review_case(
        case,
        repo_root=repo_root,
        max_findings=max_findings,
        enable_leansearch=enable_leansearch,
        deep_review_mode=deep_review_mode,
        deep_review_model=review_model,
        deep_review_base_url=review_base_url,
        deep_review_reasoning_effort=review_reasoning_effort,
    )
    return {
        "case": {
            "pr_id": case.pr_id,
            "title": case.title,
            "mode": case.mode,
            "source_json_path": case.source_json_path,
        },
        "review_result": json.loads(json.dumps(asdict(result), ensure_ascii=False)),
    }


class ReviewerAPIHandler(BaseHTTPRequestHandler):
    repo_root: Path = REPO_ROOT

    def log_message(self, format: str, *args: Any) -> None:  # pragma: no cover - server logging
        sys.stderr.write("%s - - [%s] %s\n" % (self.client_address[0], self.log_date_time_string(), format % args))

    def do_GET(self) -> None:  # pragma: no cover - server endpoint
        path = urlparse(self.path).path
        if path == "/healthz":
            _response_json(self, HTTPStatus.OK, {"ok": True, "repo_root": str(self.repo_root)})
            return
        _response_json(self, HTTPStatus.NOT_FOUND, {"error": "not found"})

    def do_POST(self) -> None:  # pragma: no cover - server endpoint
        path = urlparse(self.path).path
        try:
            payload = _read_request_json(self)
        except Exception as exc:
            _response_json(self, HTTPStatus.BAD_REQUEST, {"error": f"invalid JSON body: {exc}"})
            return
        try:
            if path == "/v1/review/pr":
                result = _review_pr_payload(payload, repo_root=self.repo_root)
            elif path == "/v1/review/code":
                result = _review_code_payload(payload, repo_root=self.repo_root)
            else:
                _response_json(self, HTTPStatus.NOT_FOUND, {"error": "not found"})
                return
        except Exception as exc:  # pragma: no cover - server endpoint
            _response_json(self, HTTPStatus.INTERNAL_SERVER_ERROR, {"error": str(exc)})
            return
        _response_json(self, HTTPStatus.OK, result)


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    subparsers = parser.add_subparsers(dest="command", required=True)

    blind = subparsers.add_parser("blind-eval", help="rerun the blinded random-100 evaluation")
    blind.add_argument("--repo-root", type=Path, default=REPO_ROOT)
    blind.add_argument("--manifest", type=Path, required=True)
    blind.add_argument("--output-dir", type=Path, required=True)
    blind.add_argument("--workers", type=int, default=4)
    blind.add_argument("--max-findings", type=int, default=12)
    blind.add_argument("--line-window", type=int, default=25)
    blind.add_argument("--disable-leansearch", action="store_true")
    blind.add_argument("--deep-review-mode", choices=["heuristic", "hybrid", "llm"], default="hybrid")
    blind.add_argument("--review-model", default=DEFAULT_REVIEW_MODEL)
    blind.add_argument("--review-base-url", default=DEFAULT_REVIEW_BASE_URL)
    blind.add_argument("--review-reasoning-effort", default=DEFAULT_REVIEW_REASONING_EFFORT)
    blind.add_argument("--evaluation-mode", choices=["heuristic", "llm"], default="llm")
    blind.add_argument("--judge-model", default=DEFAULT_REVIEW_MODEL)
    blind.add_argument("--judge-base-url", default=DEFAULT_REVIEW_BASE_URL)
    blind.add_argument("--judge-reasoning-effort", default=DEFAULT_REVIEW_REASONING_EFFORT)
    blind.add_argument("--judge-shortlist-k", type=int, default=4)
    blind.add_argument("--write-per-pr", action="store_true", default=True)
    blind.add_argument("--no-write-per-pr", dest="write_per_pr", action="store_false")

    serve = subparsers.add_parser("serve", help="serve the reviewer as a simple HTTP API")
    serve.add_argument("--repo-root", type=Path, default=REPO_ROOT)
    serve.add_argument("--host", default="0.0.0.0")
    serve.add_argument("--port", type=int, default=8008)

    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    if args.command == "blind-eval":
        payload = run_blind_batch_eval(
            repo_root=args.repo_root,
            manifest_path=args.manifest,
            output_dir=args.output_dir,
            max_findings=args.max_findings,
            enable_leansearch=not args.disable_leansearch,
            deep_review_mode=args.deep_review_mode,
            review_model=args.review_model,
            review_base_url=args.review_base_url,
            review_reasoning_effort=args.review_reasoning_effort,
            evaluation_mode=args.evaluation_mode,
            judge_model=args.judge_model,
            judge_base_url=args.judge_base_url,
            judge_reasoning_effort=args.judge_reasoning_effort,
            judge_shortlist_k=args.judge_shortlist_k,
            line_window=args.line_window,
            workers=args.workers,
            write_per_pr=args.write_per_pr,
        )
        summary = payload["summary"]
        print(f"blind batch eval completed: {summary['processed_pr_count']} PRs")
        print(f"PR hit count: {summary['pr_hit_count']}")
        print(f"Thread recall proxy: {summary['thread_recall_proxy']}")
        print(f"Total findings: {summary['total_findings']}")
        print(f"Output dir: {args.output_dir}")
        return 0

    if args.command == "serve":
        handler = ReviewerAPIHandler
        handler.repo_root = args.repo_root
        server = ThreadingHTTPServer((args.host, args.port), handler)
        print(f"reviewer API listening on http://{args.host}:{args.port}")
        print(f"repo_root: {args.repo_root}")
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        finally:
            server.server_close()
        return 0

    raise AssertionError("unreachable")


if __name__ == "__main__":
    raise SystemExit(main())
