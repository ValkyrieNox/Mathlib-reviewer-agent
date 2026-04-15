"""Evaluation against historical review threads."""

from __future__ import annotations

import re
from typing import Any

from .llm_judge import LLMJudgeConfig, ReviewSemanticJudge
from .models import Finding, HistoricalReviewThread, PRReviewCase, ReviewResult


TOKEN_RE = re.compile(r"[A-Za-z][A-Za-z0-9_']+")


def _tokenize(text: str) -> set[str]:
    return {
        token.lower()
        for token in TOKEN_RE.findall(text)
        if len(token) > 2 and token.lower() not in {"the", "and", "for", "with", "this", "that"}
    }


def _thread_body(thread: HistoricalReviewThread) -> str:
    return "\n".join(comment.body for comment in thread.comments)


def _infer_thread_slot(thread: HistoricalReviewThread) -> str | None:
    body = _thread_body(thread).lower()
    if "porting note" in body or "#align" in body or "deprecated" in body:
        return "compat_meta"
    if "instance" in body or "typeclass" in body:
        return "typeclass_instance_design"
    if "import" in body or "namespace" in body or "_root_" in body:
        return "file_import_namespace_home"
    if "simp" in body or "rewrite" in body or "rw" in body:
        return "simp_rewrite_normal_form"
    if "name" in body or "snake_case" in body or "camel" in body:
        return "naming"
    if "doc" in body or "comment" in body:
        return "documentation"
    if "abstraction" in body or "bridge" in body or "ownership" in body:
        return "abstraction_ownership_source_core_bridge"
    return None


def _line_distance(finding: Finding, thread: HistoricalReviewThread) -> int | None:
    anchor = thread.line if thread.line is not None else thread.original_line
    if anchor is None:
        return None
    candidate_lines = list(finding.related_line_hints)
    if finding.line_hint is not None:
        candidate_lines.append(finding.line_hint)
    candidate_lines = sorted(set(candidate_lines))
    if not candidate_lines:
        return None
    return min(abs(line_hint - anchor) for line_hint in candidate_lines)


def _match_score(finding: Finding, thread: HistoricalReviewThread, line_window: int) -> tuple[int, dict[str, Any]]:
    if finding.file != thread.path:
        return 0, {}

    score = 1
    diagnostics: dict[str, Any] = {"path_match": True}
    distance = _line_distance(finding, thread)
    if distance is not None:
        diagnostics["line_distance"] = distance
        if distance <= line_window:
            score += 3

    inferred_slot = _infer_thread_slot(thread)
    if inferred_slot:
        diagnostics["inferred_slot"] = inferred_slot
        if inferred_slot == finding.slot_key:
            score += 2

    body_tokens = _tokenize(_thread_body(thread))
    finding_tokens = _tokenize(finding.title + "\n" + finding.rationale)
    overlap = sorted(body_tokens.intersection(finding_tokens))
    diagnostics["token_overlap"] = overlap[:12]
    if len(overlap) >= 2:
        score += 1

    return score, diagnostics


def _finding_brief(finding: Finding) -> dict[str, Any]:
    return {
        "finding_id": finding.finding_id,
        "slot_key": finding.slot_key,
        "title": finding.title,
        "file": finding.file,
        "line_hint": finding.line_hint,
    }


def _build_summary(
    *,
    mode: str,
    thread_count: int,
    matched_threads: list[dict[str, Any]],
    partial_threads: list[dict[str, Any]],
    unmatched_threads: list[dict[str, Any]],
    matched_findings: list[dict[str, Any]],
    partially_matched_findings: list[dict[str, Any]],
    unmatched_findings: list[dict[str, Any]],
    line_window: int,
    judge_model: str | None = None,
) -> dict[str, Any]:
    finding_count = len(matched_findings) + len(partially_matched_findings) + len(unmatched_findings)
    matched_thread_count = len(matched_threads)
    matched_finding_count = len(matched_findings)
    recall_proxy = round(matched_thread_count / thread_count, 3) if thread_count else None
    precision_proxy = round(matched_finding_count / finding_count, 3) if finding_count else None
    summary: dict[str, Any] = {
        "evaluation_mode": mode,
        "historical_thread_count": thread_count,
        "matched_thread_count": matched_thread_count,
        "partial_thread_count": len(partial_threads),
        "matched_finding_count": matched_finding_count,
        "partially_matched_finding_count": len(partially_matched_findings),
        "unmatched_thread_count": len(unmatched_threads),
        "unmatched_finding_count": len(unmatched_findings),
        "line_window": line_window,
        "recall_proxy": recall_proxy,
        "precision_proxy": precision_proxy,
    }
    if judge_model:
        summary["judge_model"] = judge_model
    return summary


def _heuristic_thread_candidates(
    thread: HistoricalReviewThread,
    findings: list[Finding],
    *,
    line_window: int,
    shortlist_k: int,
) -> list[tuple[int, Finding, dict[str, Any]]]:
    scored: list[tuple[int, Finding, dict[str, Any]]] = []
    for finding in findings:
        score, diagnostics = _match_score(finding, thread, line_window)
        if finding.file == thread.path and score == 0:
            score = 1
            diagnostics = {"path_match": True, "line_distance": _line_distance(finding, thread)}
        if score > 0:
            scored.append((score, finding, diagnostics))
    scored.sort(
        key=lambda item: (
            -item[0],
            item[2].get("line_distance", 10**9),
            item[1].slot_key,
            item[1].finding_id,
        )
    )
    return scored[:shortlist_k]


def _evaluate_heuristic(
    case: PRReviewCase,
    result: ReviewResult,
    *,
    line_window: int,
) -> dict[str, Any]:
    threads = case.review_threads
    used_findings: set[str] = set()
    matched_threads: list[dict[str, Any]] = []
    partial_threads: list[dict[str, Any]] = []
    unmatched_threads: list[dict[str, Any]] = []

    for index, thread in enumerate(threads):
        scored = _heuristic_thread_candidates(
            thread,
            result.findings,
            line_window=line_window,
            shortlist_k=max(1, len(result.findings)),
        )
        if scored and scored[0][0] >= 4:
            best_score, best_finding, diagnostics = scored[0]
            used_findings.add(best_finding.finding_id)
            matched_threads.append(
                {
                    "thread_index": index,
                    "path": thread.path,
                    "line": thread.line,
                    "original_line": thread.original_line,
                    "body": _thread_body(thread),
                    "matched_finding_id": best_finding.finding_id,
                    "matched_finding_title": best_finding.title,
                    "matched_slot": best_finding.slot_key,
                    "score": best_score,
                    "diagnostics": diagnostics,
                }
            )
        else:
            unmatched_threads.append(
                {
                    "thread_index": index,
                    "path": thread.path,
                    "line": thread.line,
                    "original_line": thread.original_line,
                    "body": _thread_body(thread),
                    "inferred_slot": _infer_thread_slot(thread),
                }
            )

    matched_findings = [_finding_brief(finding) for finding in result.findings if finding.finding_id in used_findings]
    partially_matched_findings: list[dict[str, Any]] = []
    unmatched_findings = [_finding_brief(finding) for finding in result.findings if finding.finding_id not in used_findings]

    return {
        "summary": _build_summary(
            mode="heuristic",
            thread_count=len(threads),
            matched_threads=matched_threads,
            partial_threads=partial_threads,
            unmatched_threads=unmatched_threads,
            matched_findings=matched_findings,
            partially_matched_findings=partially_matched_findings,
            unmatched_findings=unmatched_findings,
            line_window=line_window,
        ),
        "matched_threads": matched_threads,
        "partial_threads": partial_threads,
        "unmatched_threads": unmatched_threads,
        "matched_findings": matched_findings,
        "partially_matched_findings": partially_matched_findings,
        "unmatched_findings": unmatched_findings,
    }


def _evaluate_with_llm(
    case: PRReviewCase,
    result: ReviewResult,
    *,
    line_window: int,
    judge_model: str | None,
    judge_base_url: str | None,
    judge_reasoning_effort: str | None,
    shortlist_k: int,
) -> dict[str, Any]:
    config = LLMJudgeConfig.from_env(
        model=judge_model,
        base_url=judge_base_url,
        reasoning_effort=judge_reasoning_effort,
    )
    judge = ReviewSemanticJudge(config)

    used_findings_same: set[str] = set()
    used_findings_partial: set[str] = set()
    matched_threads: list[dict[str, Any]] = []
    partial_threads: list[dict[str, Any]] = []
    unmatched_threads: list[dict[str, Any]] = []

    for index, thread in enumerate(case.review_threads):
        shortlist = _heuristic_thread_candidates(
            thread,
            result.findings,
            line_window=line_window,
            shortlist_k=shortlist_k,
        )
        candidates = [finding for _, finding, _ in shortlist]
        shortlist_meta = [
            {
                "finding_id": finding.finding_id,
                "title": finding.title,
                "slot_key": finding.slot_key,
                "heuristic_score": score,
                "diagnostics": diagnostics,
            }
            for score, finding, diagnostics in shortlist
        ]

        if not candidates:
            unmatched_threads.append(
                {
                    "thread_index": index,
                    "path": thread.path,
                    "line": thread.line,
                    "original_line": thread.original_line,
                    "body": _thread_body(thread),
                    "inferred_slot": _infer_thread_slot(thread),
                    "llm_judge": {
                        "selected_finding_id": None,
                        "verdict": "no_match",
                        "confidence": "low",
                        "reason": "No same-file heuristic shortlist candidates were available.",
                        "model": config.model,
                    },
                    "shortlist": shortlist_meta,
                }
            )
            continue

        decision = judge.judge_thread(case=case, thread=thread, candidates=candidates)
        selected_finding = next(
            (finding for finding in candidates if finding.finding_id == decision["selected_finding_id"]),
            None,
        )

        entry = {
            "thread_index": index,
            "path": thread.path,
            "line": thread.line,
            "original_line": thread.original_line,
            "body": _thread_body(thread),
            "inferred_slot": _infer_thread_slot(thread),
            "llm_judge": decision,
            "shortlist": shortlist_meta,
        }
        if selected_finding is not None:
            entry["selected_finding_title"] = selected_finding.title
            entry["selected_slot"] = selected_finding.slot_key

        verdict = decision["verdict"]
        if verdict == "same_issue" and selected_finding is not None:
            used_findings_same.add(selected_finding.finding_id)
            entry["matched_finding_id"] = selected_finding.finding_id
            matched_threads.append(entry)
        elif verdict == "partial_overlap" and selected_finding is not None:
            used_findings_partial.add(selected_finding.finding_id)
            entry["matched_finding_id"] = selected_finding.finding_id
            partial_threads.append(entry)
        else:
            unmatched_threads.append(entry)

    matched_findings = [_finding_brief(finding) for finding in result.findings if finding.finding_id in used_findings_same]
    partially_matched_findings = [
        _finding_brief(finding)
        for finding in result.findings
        if finding.finding_id in used_findings_partial and finding.finding_id not in used_findings_same
    ]
    unmatched_findings = [
        _finding_brief(finding)
        for finding in result.findings
        if finding.finding_id not in used_findings_same and finding.finding_id not in used_findings_partial
    ]

    return {
        "summary": _build_summary(
            mode="llm",
            thread_count=len(case.review_threads),
            matched_threads=matched_threads,
            partial_threads=partial_threads,
            unmatched_threads=unmatched_threads,
            matched_findings=matched_findings,
            partially_matched_findings=partially_matched_findings,
            unmatched_findings=unmatched_findings,
            line_window=line_window,
            judge_model=config.model,
        ),
        "matched_threads": matched_threads,
        "partial_threads": partial_threads,
        "unmatched_threads": unmatched_threads,
        "matched_findings": matched_findings,
        "partially_matched_findings": partially_matched_findings,
        "unmatched_findings": unmatched_findings,
    }


def evaluate_review_result(
    case: PRReviewCase,
    result: ReviewResult,
    *,
    line_window: int = 25,
    evaluation_mode: str = "heuristic",
    judge_model: str | None = None,
    judge_base_url: str | None = None,
    judge_reasoning_effort: str | None = None,
    shortlist_k: int = 4,
) -> dict[str, Any]:
    """Evaluate reviewer findings against historical review threads."""
    if evaluation_mode == "heuristic":
        return _evaluate_heuristic(case, result, line_window=line_window)
    if evaluation_mode == "llm":
        return _evaluate_with_llm(
            case,
            result,
            line_window=line_window,
            judge_model=judge_model,
            judge_base_url=judge_base_url,
            judge_reasoning_effort=judge_reasoning_effort,
            shortlist_k=shortlist_k,
        )
    raise ValueError(f"unsupported evaluation_mode: {evaluation_mode}")
