"""Execution helpers for the reviewer HTTP service."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from mathlib_review_agent.reviewer.evaluate import evaluate_review_result
from mathlib_review_agent.reviewer.input_adapter import load_review_case_from_paths
from mathlib_review_agent.reviewer.models import PRReviewCase
from mathlib_review_agent.reviewer.orchestrator import review_case
from mathlib_review_agent.reviewer.render import review_result_to_dict
from mathlib_review_agent.reviewer.runtime import locate_repo_root, load_reviewer_runtime_bundle
from mathlib_review_agent.reviewer.diff_parser import parse_unified_diff
from mathlib_review_agent.reviewer.models import (
    CommitSummary,
    HistoricalReviewThread,
    PRComment,
    PRReview,
    ReviewThreadComment,
)


SERVICE_NAME = "mathlib-review-agent"


def _author_login(payload: dict[str, object] | None) -> str:
    if not isinstance(payload, dict):
        return "unknown"
    login = payload.get("login")
    return str(login) if isinstance(login, str) and login else "unknown"


def _parse_comments(raw_nodes: list[dict[str, object]]) -> list[PRComment]:
    comments: list[PRComment] = []
    for node in raw_nodes:
        if not isinstance(node, dict):
            continue
        comments.append(
            PRComment(
                author=_author_login(node.get("author")),
                body=str(node.get("body") or ""),
                created_at=str(node.get("createdAt")) if node.get("createdAt") else None,
                updated_at=str(node.get("updatedAt")) if node.get("updatedAt") else None,
                database_id=int(node["databaseId"]) if isinstance(node.get("databaseId"), int) else None,
            )
        )
    return comments


def _parse_reviews(raw_nodes: list[dict[str, object]]) -> list[PRReview]:
    reviews: list[PRReview] = []
    for node in raw_nodes:
        if not isinstance(node, dict):
            continue
        reviews.append(
            PRReview(
                author=_author_login(node.get("author")),
                state=str(node.get("state") or ""),
                body=str(node.get("body") or ""),
                submitted_at=str(node.get("submittedAt")) if node.get("submittedAt") else None,
                database_id=int(node["databaseId"]) if isinstance(node.get("databaseId"), int) else None,
            )
        )
    return reviews


def _parse_review_threads(raw_threads: list[dict[str, object]]) -> list[HistoricalReviewThread]:
    threads: list[HistoricalReviewThread] = []
    for raw_thread in raw_threads:
        if not isinstance(raw_thread, dict):
            continue
        comments_flat = raw_thread.get("commentsFlat") or []
        comments: list[ReviewThreadComment] = []
        if isinstance(comments_flat, list):
            for node in comments_flat:
                if not isinstance(node, dict):
                    continue
                comments.append(
                    ReviewThreadComment(
                        author=_author_login(node.get("author")),
                        body=str(node.get("body") or ""),
                        path=str(node.get("path")) if node.get("path") else None,
                        line=int(node["line"]) if isinstance(node.get("line"), int) else None,
                        original_line=int(node["originalLine"]) if isinstance(node.get("originalLine"), int) else None,
                        created_at=str(node.get("createdAt")) if node.get("createdAt") else None,
                        updated_at=str(node.get("updatedAt")) if node.get("updatedAt") else None,
                        database_id=int(node["databaseId"]) if isinstance(node.get("databaseId"), int) else None,
                    )
                )
        path = str(raw_thread.get("path") or comments[0].path or "") if comments else str(raw_thread.get("path") or "")
        if not path:
            continue
        threads.append(
            HistoricalReviewThread(
                path=path,
                line=int(raw_thread["line"]) if isinstance(raw_thread.get("line"), int) else None,
                original_line=int(raw_thread["originalLine"]) if isinstance(raw_thread.get("originalLine"), int) else None,
                is_resolved=bool(raw_thread.get("isResolved")),
                is_outdated=bool(raw_thread.get("isOutdated")),
                comments=comments,
            )
        )
    return threads


def _parse_commits(raw_nodes: list[dict[str, object]]) -> list[CommitSummary]:
    commits: list[CommitSummary] = []
    for node in raw_nodes:
        if not isinstance(node, dict):
            continue
        commit = node.get("commit")
        if not isinstance(commit, dict):
            continue
        commits.append(
            CommitSummary(
                oid=str(commit.get("oid") or ""),
                message=str(commit.get("message") or ""),
                additions=int(commit["additions"]) if isinstance(commit.get("additions"), int) else None,
                deletions=int(commit["deletions"]) if isinstance(commit.get("deletions"), int) else None,
                changed_files=int(commit["changedFilesIfAvailable"]) if isinstance(commit.get("changedFilesIfAvailable"), int) else None,
                authored_date=str(commit.get("authoredDate")) if commit.get("authoredDate") else None,
                committed_date=str(commit.get("committedDate")) if commit.get("committedDate") else None,
            )
        )
    return commits


def _stable_pr_id(*parts: str) -> int:
    digest = hashlib.sha1()
    for part in parts:
        digest.update(part.encode("utf-8"))
        digest.update(b"\0")
    return int(digest.hexdigest()[:8], 16)


def _build_synthetic_diff(file_path: str, code: str) -> str:
    code_lines = code.splitlines()
    if not code_lines:
        raise ValueError("code input is empty")
    diff_lines = [
        f"diff --git a/{file_path} b/{file_path}",
        "new file mode 100644",
        f"--- /dev/null",
        f"+++ b/{file_path}",
        f"@@ -0,0 +1,{len(code_lines)} @@",
    ]
    diff_lines.extend(f"+{line}" for line in code_lines)
    return "\n".join(diff_lines) + "\n"


def load_review_case_from_payload(
    payload: dict[str, Any],
    diff_text: str,
    *,
    mode: str,
    source_json_path: str | None = None,
    source_diff_path: str | None = None,
) -> PRReviewCase:
    diff_files = parse_unified_diff(diff_text)

    labels_payload = payload.get("labels", {}).get("nodes", [])
    labels = [
        str(node.get("name"))
        for node in labels_payload
        if isinstance(node, dict) and isinstance(node.get("name"), str)
    ]
    comments = _parse_comments(payload.get("comments", {}).get("nodes", []))
    reviews = _parse_reviews(payload.get("reviews", {}).get("nodes", []))
    threads_payload = payload.get("reviewThreadsEnriched") or payload.get("reviewThreads", {}).get("nodes", [])
    threads = _parse_review_threads(threads_payload if isinstance(threads_payload, list) else [])
    commits = _parse_commits(payload.get("commits", {}).get("nodes", []))

    number = payload.get("number")
    pr_id = int(number) if isinstance(number, int) else _stable_pr_id(str(source_json_path or ""), diff_text, str(payload.get("title") or ""))

    return PRReviewCase(
        pr_id=pr_id,
        title=str(payload.get("title") or ""),
        body=str(payload.get("body") or ""),
        author=_author_login(payload.get("author")),
        base_ref=str(payload.get("baseRefName") or ""),
        head_ref=str(payload.get("headRefName") or ""),
        state=str(payload.get("state") or ""),
        created_at=str(payload.get("createdAt")) if payload.get("createdAt") else None,
        updated_at=str(payload.get("updatedAt")) if payload.get("updatedAt") else None,
        merged_at=str(payload.get("mergedAt")) if payload.get("mergedAt") else None,
        is_draft=bool(payload.get("isDraft")),
        labels=labels,
        comments=comments,
        reviews=reviews,
        review_threads=threads,
        commits=commits,
        diff_raw=diff_text,
        diff_files=diff_files,
        mode=mode,
        source_json_path=source_json_path,
        source_diff_path=source_diff_path,
    )


def build_inline_review_case(
    *,
    code: str,
    file_path: str,
    title: str,
    body: str,
    imports: list[str],
    prefix: str = "",
    suffix: str = "",
    mode: str = "inline",
) -> PRReviewCase:
    sections: list[str] = []
    if imports:
        sections.extend(f"import {item}" for item in imports)
        sections.append("")
    if prefix:
        sections.append(prefix.rstrip())
    sections.append(code.rstrip())
    if suffix:
        sections.append(suffix.lstrip())
    rendered_code = "\n".join(sections).strip("\n")
    diff_text = _build_synthetic_diff(file_path, rendered_code)
    payload = {
        "number": _stable_pr_id(file_path, title, rendered_code),
        "title": title,
        "body": body,
        "author": {"login": "inline-review-service"},
        "baseRefName": "inline-base",
        "headRefName": "inline-head",
        "state": "OPEN",
        "createdAt": None,
        "updatedAt": None,
        "mergedAt": None,
        "isDraft": False,
        "labels": {"nodes": []},
        "comments": {"nodes": []},
        "reviews": {"nodes": []},
        "reviewThreadsEnriched": [],
        "commits": {"nodes": []},
    }
    return load_review_case_from_payload(
        payload,
        diff_text,
        mode=mode,
        source_json_path="inline://code",
        source_diff_path="inline://synthetic.diff",
    )


def run_review_case(
    case: PRReviewCase,
    *,
    repo_root: Path,
    max_findings: int = 12,
    enable_leansearch: bool = True,
    deep_review_mode: str = "hybrid",
    deep_review_model: str | None = None,
    deep_review_base_url: str | None = None,
    deep_review_reasoning_effort: str | None = None,
    include_evaluation: bool = False,
    evaluation_mode: str = "heuristic",
    line_window: int = 25,
    judge_model: str | None = None,
    judge_base_url: str | None = None,
    judge_reasoning_effort: str | None = None,
    judge_shortlist_k: int = 4,
) -> dict[str, Any]:
    repo_root = locate_repo_root(repo_root)
    result = review_case(
        case,
        repo_root=repo_root,
        max_findings=max_findings,
        enable_leansearch=enable_leansearch,
        deep_review_mode=deep_review_mode,
        deep_review_model=deep_review_model,
        deep_review_base_url=deep_review_base_url,
        deep_review_reasoning_effort=deep_review_reasoning_effort,
    )
    evaluation: dict[str, Any] | None = None
    if include_evaluation:
        evaluation = evaluate_review_result(
            case,
            result,
            line_window=line_window,
            evaluation_mode=evaluation_mode,
            judge_model=judge_model,
            judge_base_url=judge_base_url,
            judge_reasoning_effort=judge_reasoning_effort,
            shortlist_k=judge_shortlist_k,
        )
    return review_result_to_dict(case, result, evaluation=evaluation)


def run_review_from_paths(
    *,
    repo_root: Path,
    pr_json_path: Path,
    pr_diff_path: Path,
    mode: str = "dataset",
    max_findings: int = 12,
    enable_leansearch: bool = True,
    deep_review_mode: str = "hybrid",
    deep_review_model: str | None = None,
    deep_review_base_url: str | None = None,
    deep_review_reasoning_effort: str | None = None,
    include_evaluation: bool = False,
    evaluation_mode: str = "heuristic",
    line_window: int = 25,
    judge_model: str | None = None,
    judge_base_url: str | None = None,
    judge_reasoning_effort: str | None = None,
    judge_shortlist_k: int = 4,
) -> dict[str, Any]:
    case = load_review_case_from_paths(pr_json_path, pr_diff_path, mode=mode)
    result = review_case(
        case,
        repo_root=repo_root,
        max_findings=max_findings,
        enable_leansearch=enable_leansearch,
        deep_review_mode=deep_review_mode,
        deep_review_model=deep_review_model,
        deep_review_base_url=deep_review_base_url,
        deep_review_reasoning_effort=deep_review_reasoning_effort,
    )
    evaluation: dict[str, Any] | None = None
    if include_evaluation:
        evaluation = evaluate_review_result(
            case,
            result,
            line_window=line_window,
            evaluation_mode=evaluation_mode,
            judge_model=judge_model,
            judge_base_url=judge_base_url,
            judge_reasoning_effort=judge_reasoning_effort,
            shortlist_k=judge_shortlist_k,
        )
    return review_result_to_dict(case, result, evaluation=evaluation)
