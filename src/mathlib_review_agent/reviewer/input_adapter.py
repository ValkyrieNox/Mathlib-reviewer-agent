"""Input normalization for reviewer cases."""

from __future__ import annotations

import json
from pathlib import Path

from .diff_parser import parse_unified_diff
from .models import (
    CommitSummary,
    HistoricalReviewThread,
    PRComment,
    PRReview,
    PRReviewCase,
    ReviewThreadComment,
)


def _author_login(payload: dict[str, object] | None) -> str:
    if not isinstance(payload, dict):
        return "unknown"
    login = payload.get("login")
    return str(login) if isinstance(login, str) and login else "unknown"


def _parse_comments(raw_nodes: list[dict[str, object]]) -> list[PRComment]:
    comments: list[PRComment] = []
    for node in raw_nodes:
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


def load_review_case_from_paths(
    pr_json_path: Path,
    pr_diff_path: Path,
    *,
    mode: str = "dataset",
) -> PRReviewCase:
    """Load a PRReviewCase from dataset-style JSON and diff files."""
    payload = json.loads(pr_json_path.read_text(encoding="utf-8"))
    diff_raw = pr_diff_path.read_text(encoding="utf-8")
    diff_files = parse_unified_diff(diff_raw)

    labels_payload = payload.get("labels", {}).get("nodes", [])
    labels = [
        str(node.get("name"))
        for node in labels_payload
        if isinstance(node, dict) and isinstance(node.get("name"), str)
    ]
    comments = _parse_comments(payload.get("comments", {}).get("nodes", []))
    reviews = _parse_reviews(payload.get("reviews", {}).get("nodes", []))
    threads = _parse_review_threads(payload.get("reviewThreadsEnriched") or payload.get("reviewThreads", {}).get("nodes", []))
    commits = _parse_commits(payload.get("commits", {}).get("nodes", []))

    return PRReviewCase(
        pr_id=int(payload["number"]),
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
        diff_raw=diff_raw,
        diff_files=diff_files,
        mode=mode,
        source_json_path=str(pr_json_path),
        source_diff_path=str(pr_diff_path),
    )
