"""Batch reviewer execution and aggregate evaluation for dataset-mode PRs."""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .evaluate import evaluate_review_result
from .orchestrator import review_case_from_paths
from .render import write_review_artifacts


PR_JSON_RE = re.compile(r"pr_(\d+)\.json$")


@dataclass(slots=True)
class DatasetCasePaths:
    pr_id: int
    pr_json_path: Path
    pr_diff_path: Path


def _parse_pr_id(path: Path) -> int | None:
    match = PR_JSON_RE.fullmatch(path.name)
    if not match:
        return None
    return int(match.group(1))


def _historical_thread_count(pr_json_path: Path) -> int:
    payload = json.loads(pr_json_path.read_text(encoding="utf-8"))
    raw_threads = payload.get("reviewThreadsEnriched") or payload.get("reviewThreads", {}).get("nodes", [])
    return len(raw_threads) if isinstance(raw_threads, list) else 0


def discover_dataset_cases(
    dataset_root: Path,
    *,
    pr_ids: set[int] | None = None,
    start_pr: int | None = None,
    end_pr: int | None = None,
    limit: int | None = None,
    only_with_threads: bool = False,
) -> list[DatasetCasePaths]:
    """Discover dataset-mode PR JSON + diff pairs under a dataset root."""
    cases: list[DatasetCasePaths] = []

    for pr_json_path in sorted(dataset_root.rglob("pr_*.json")):
        pr_id = _parse_pr_id(pr_json_path)
        if pr_id is None:
            continue
        if pr_ids is not None and pr_id not in pr_ids:
            continue
        if start_pr is not None and pr_id < start_pr:
            continue
        if end_pr is not None and pr_id > end_pr:
            continue

        pr_diff_path = pr_json_path.with_suffix(".diff")
        if not pr_diff_path.exists():
            continue
        if only_with_threads and _historical_thread_count(pr_json_path) <= 0:
            continue

        cases.append(
            DatasetCasePaths(
                pr_id=pr_id,
                pr_json_path=pr_json_path,
                pr_diff_path=pr_diff_path,
            )
        )
        if limit is not None and len(cases) >= limit:
            break

    return cases


def _normalized_title(title: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9]+", " ", title.lower())).strip()


def _duplicate_pressure(findings: list[dict[str, Any]]) -> dict[str, Any]:
    groups: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    for finding in findings:
        key = (
            str(finding.get("slot_key") or ""),
            str(finding.get("file") or ""),
            _normalized_title(str(finding.get("title") or "")),
        )
        groups[key].append(finding)

    duplicate_groups: list[dict[str, Any]] = []
    duplicate_finding_count = 0
    for (slot_key, file_path, normalized_title), items in groups.items():
        if len(items) <= 1:
            continue
        duplicate_finding_count += len(items) - 1
        line_hints = sorted(
            line
            for line in (item.get("line_hint") for item in items)
            if isinstance(line, int)
        )
        duplicate_groups.append(
            {
                "slot_key": slot_key,
                "file": file_path,
                "normalized_title": normalized_title,
                "count": len(items),
                "line_hints": line_hints[:12],
            }
        )

    duplicate_groups.sort(
        key=lambda item: (
            -int(item["count"]),
            item["slot_key"],
            item["file"],
            item["normalized_title"],
        )
    )
    largest_group_size = duplicate_groups[0]["count"] if duplicate_groups else 1

    return {
        "duplicate_group_count": len(duplicate_groups),
        "duplicate_finding_count": duplicate_finding_count,
        "largest_group_size": largest_group_size,
        "groups": duplicate_groups[:10],
    }


def _per_pr_summary(case: Any, result: Any, evaluation: dict[str, Any]) -> dict[str, Any]:
    summary = evaluation["summary"]
    duplicate_pressure = _duplicate_pressure(
        [
            {
                "slot_key": finding.slot_key,
                "file": finding.file,
                "line_hint": finding.line_hint,
                "title": finding.title,
            }
            for finding in result.findings
        ]
    )

    deep_slots = [decision.slot_key for decision in result.routing if decision.deep]
    matched_slots = Counter(item["matched_slot"] for item in evaluation["matched_threads"] if item.get("matched_slot"))
    matched_finding_slots = Counter(item["slot_key"] for item in evaluation["matched_findings"] if item.get("slot_key"))
    unmatched_thread_slots = Counter(
        item["inferred_slot"] for item in evaluation["unmatched_threads"] if item.get("inferred_slot")
    )
    finding_slots = Counter(finding.slot_key for finding in result.findings)

    return {
        "pr_id": case.pr_id,
        "title": case.title,
        "labels": case.labels,
        "files": [diff_file.path for diff_file in case.diff_files],
        "file_count": len(case.diff_files),
        "historical_thread_count": summary["historical_thread_count"],
        "matched_thread_count": summary["matched_thread_count"],
        "unmatched_thread_count": summary["unmatched_thread_count"],
        "finding_count": len(result.findings),
        "matched_finding_count": summary["matched_finding_count"],
        "unmatched_finding_count": summary["unmatched_finding_count"],
        "recall_proxy": summary["recall_proxy"],
        "precision_proxy": summary["precision_proxy"],
        "deep_slots": deep_slots,
        "finding_slots": dict(sorted(finding_slots.items())),
        "matched_slots": dict(sorted(matched_slots.items())),
        "matched_finding_slots": dict(sorted(matched_finding_slots.items())),
        "unmatched_thread_slots": dict(sorted(unmatched_thread_slots.items())),
        "duplicate_pressure": duplicate_pressure,
        "top_unmatched_findings": [
            {
                "slot_key": item["slot_key"],
                "title": item["title"],
                "file": item["file"],
                "line_hint": item["line_hint"],
            }
            for item in evaluation["unmatched_findings"][:6]
        ],
        "top_unmatched_threads": [
            {
                "path": item["path"],
                "line": item["line"],
                "original_line": item["original_line"],
                "inferred_slot": item["inferred_slot"],
                "body": item["body"],
            }
            for item in evaluation["unmatched_threads"][:6]
        ],
    }


def _rank_false_negative_cases(per_pr: list[dict[str, Any]]) -> list[dict[str, Any]]:
    ranked = [
        item
        for item in per_pr
        if item["historical_thread_count"] > 0 and item["unmatched_thread_count"] > 0
    ]
    ranked.sort(
        key=lambda item: (
            -int(item["unmatched_thread_count"]),
            item["recall_proxy"] if item["recall_proxy"] is not None else -1.0,
            -int(item["historical_thread_count"]),
            item["pr_id"],
        )
    )
    return ranked[:20]


def _rank_false_positive_cases(per_pr: list[dict[str, Any]]) -> list[dict[str, Any]]:
    ranked = [
        item
        for item in per_pr
        if item["historical_thread_count"] > 0
        and item["finding_count"] > 0
        and item["unmatched_finding_count"] > 0
    ]
    ranked.sort(
        key=lambda item: (
            -int(item["unmatched_finding_count"]),
            item["precision_proxy"] if item["precision_proxy"] is not None else -1.0,
            -int(item["finding_count"]),
            item["pr_id"],
        )
    )
    return ranked[:20]


def _rank_duplicate_pressure_cases(per_pr: list[dict[str, Any]]) -> list[dict[str, Any]]:
    ranked = [item for item in per_pr if item["duplicate_pressure"]["duplicate_group_count"] > 0]
    ranked.sort(
        key=lambda item: (
            -int(item["duplicate_pressure"]["duplicate_finding_count"]),
            -int(item["duplicate_pressure"]["largest_group_size"]),
            -int(item["finding_count"]),
            item["pr_id"],
        )
    )
    return ranked[:20]


def _rank_novel_finding_cases(per_pr: list[dict[str, Any]]) -> list[dict[str, Any]]:
    ranked = [
        item
        for item in per_pr
        if item["historical_thread_count"] == 0 and item["finding_count"] > 0
    ]
    ranked.sort(
        key=lambda item: (-int(item["finding_count"]), item["pr_id"])
    )
    return ranked[:20]


def _slot_metrics(per_pr: list[dict[str, Any]]) -> list[dict[str, Any]]:
    finding_counts: Counter[str] = Counter()
    matched_counts: Counter[str] = Counter()
    matched_finding_counts: Counter[str] = Counter()
    unmatched_thread_counts: Counter[str] = Counter()
    deep_slot_counts: Counter[str] = Counter()

    for item in per_pr:
        finding_counts.update(item["finding_slots"])
        matched_counts.update(item["matched_slots"])
        matched_finding_counts.update(item["matched_finding_slots"])
        unmatched_thread_counts.update(item["unmatched_thread_slots"])
        deep_slot_counts.update(item["deep_slots"])

    slot_keys = sorted(
        set(finding_counts)
        | set(matched_counts)
        | set(matched_finding_counts)
        | set(unmatched_thread_counts)
        | set(deep_slot_counts)
    )
    metrics: list[dict[str, Any]] = []
    for slot_key in slot_keys:
        finding_count = finding_counts[slot_key]
        matched_count = matched_counts[slot_key]
        matched_finding_count = matched_finding_counts[slot_key]
        metrics.append(
            {
                "slot_key": slot_key,
                "deep_pr_count": deep_slot_counts[slot_key],
                "finding_count": finding_count,
                "matched_thread_count": matched_count,
                "matched_finding_count": matched_finding_count,
                "unmatched_thread_count": unmatched_thread_counts[slot_key],
                "matched_finding_ratio": round(matched_finding_count / finding_count, 3) if finding_count else None,
            }
        )
    metrics.sort(
        key=lambda item: (
            -int(item["finding_count"]),
            -int(item["deep_pr_count"]),
            item["slot_key"],
        )
    )
    return metrics


def aggregate_batch_results(
    *,
    dataset_root: Path,
    selected_cases: list[DatasetCasePaths],
    per_pr: list[dict[str, Any]],
    failures: list[dict[str, Any]],
    line_window: int,
    enable_leansearch: bool,
    evaluation_mode: str,
    judge_model: str | None,
) -> dict[str, Any]:
    processed_pr_count = len(per_pr)
    threaded_pr_count = sum(1 for item in per_pr if item["historical_thread_count"] > 0)
    finding_pr_count = sum(1 for item in per_pr if item["finding_count"] > 0)
    threaded_finding_count = sum(
        item["finding_count"] for item in per_pr if item["historical_thread_count"] > 0
    )
    total_threads = sum(item["historical_thread_count"] for item in per_pr)
    matched_threads = sum(item["matched_thread_count"] for item in per_pr)
    total_findings = sum(item["finding_count"] for item in per_pr)
    matched_findings = sum(item["matched_finding_count"] for item in per_pr)
    unmatched_findings = sum(item["unmatched_finding_count"] for item in per_pr)
    duplicate_finding_count = sum(item["duplicate_pressure"]["duplicate_finding_count"] for item in per_pr)

    summary = {
        "dataset_root": str(dataset_root),
        "selected_case_count": len(selected_cases),
        "processed_pr_count": processed_pr_count,
        "failed_pr_count": len(failures),
        "threaded_pr_count": threaded_pr_count,
        "finding_pr_count": finding_pr_count,
        "total_historical_thread_count": total_threads,
        "matched_thread_count": matched_threads,
        "correct_rate": round(matched_threads / total_threads, 3) if total_threads else None,
        "historical_thread_correct_rate": round(matched_threads / total_threads, 3) if total_threads else None,
        "unmatched_thread_count": total_threads - matched_threads,
        "total_finding_count": total_findings,
        "matched_finding_count": matched_findings,
        "unmatched_finding_count": unmatched_findings,
        "micro_recall_proxy": round(matched_threads / total_threads, 3) if total_threads else None,
        "micro_precision_proxy": round(matched_findings / total_findings, 3) if total_findings else None,
        "avg_findings_per_pr": round(total_findings / processed_pr_count, 3) if processed_pr_count else 0.0,
        "avg_findings_per_threaded_pr": round(threaded_finding_count / threaded_pr_count, 3) if threaded_pr_count else 0.0,
        "duplicate_finding_count": duplicate_finding_count,
        "line_window": line_window,
        "leansearch_enabled": enable_leansearch,
        "evaluation_mode": evaluation_mode,
    }
    if judge_model:
        summary["judge_model"] = judge_model

    return {
        "summary": summary,
        "selection": {
            "pr_ids": [case.pr_id for case in selected_cases],
        },
        "slot_metrics": _slot_metrics(per_pr),
        "audit": {
            "false_negative_priority": _rank_false_negative_cases(per_pr),
            "false_positive_priority": _rank_false_positive_cases(per_pr),
            "duplicate_pressure_priority": _rank_duplicate_pressure_cases(per_pr),
            "novel_finding_priority": _rank_novel_finding_cases(per_pr),
        },
        "per_pr": per_pr,
        "failures": failures,
    }


def render_batch_report(batch_payload: dict[str, Any]) -> str:
    summary = batch_payload["summary"]
    lines = [
        "# Reviewer Batch Evaluation Report",
        "",
        f"Dataset root: `{summary['dataset_root']}`",
        f"Processed PRs: {summary['processed_pr_count']} / {summary['selected_case_count']}",
        f"Threaded PRs: {summary['threaded_pr_count']}",
        f"Total findings: {summary['total_finding_count']}",
        f"Historical threads: {summary['total_historical_thread_count']}",
        f"Micro recall proxy: {summary['micro_recall_proxy']}",
        f"Micro precision proxy: {summary['micro_precision_proxy']}",
        f"Duplicate finding count: {summary['duplicate_finding_count']}",
        "",
        "## Slot Metrics",
    ]

    for item in batch_payload["slot_metrics"][:12]:
        lines.append(
            f"- `{item['slot_key']}`: deep PRs {item['deep_pr_count']}, findings {item['finding_count']}, "
            f"matched threads {item['matched_thread_count']}, matched findings {item['matched_finding_count']}, "
            f"unmatched historical threads {item['unmatched_thread_count']}, "
            f"matched/finding ratio {item['matched_finding_ratio']}"
        )

    def render_case_block(title: str, cases: list[dict[str, Any]], *, duplicate_mode: bool = False) -> None:
        lines.append("")
        lines.append(f"## {title}")
        if not cases:
            lines.append("No cases in this bucket.")
            return
        for item in cases[:10]:
            lines.append(
                f"- PR #{item['pr_id']}: threads {item['matched_thread_count']}/{item['historical_thread_count']}, "
                f"findings {item['finding_count']}, unmatched findings {item['unmatched_finding_count']}"
            )
            if duplicate_mode:
                groups = item["duplicate_pressure"]["groups"]
                if groups:
                    top_group = groups[0]
                    lines.append(
                        f"  top duplicate group: `{top_group['slot_key']}` in `{top_group['file']}` "
                        f"x{top_group['count']} at lines {top_group['line_hints']}"
                    )
            else:
                if item["top_unmatched_threads"]:
                    thread = item["top_unmatched_threads"][0]
                    lines.append(
                        f"  top unmatched thread: `{thread['path']}` "
                        f"(slot {thread['inferred_slot']})"
                    )
                if item["top_unmatched_findings"]:
                    finding = item["top_unmatched_findings"][0]
                    lines.append(
                        f"  top unmatched finding: `{finding['slot_key']}` at `{finding['file']}`:{finding['line_hint']}"
                    )

    render_case_block("False-Negative Priority", batch_payload["audit"]["false_negative_priority"])
    render_case_block("False-Positive Priority", batch_payload["audit"]["false_positive_priority"])
    render_case_block(
        "Duplicate-Pressure Priority",
        batch_payload["audit"]["duplicate_pressure_priority"],
        duplicate_mode=True,
    )
    render_case_block("Novel-Finding Priority", batch_payload["audit"]["novel_finding_priority"])

    if batch_payload["failures"]:
        lines.extend(["", "## Failures"])
        for item in batch_payload["failures"][:20]:
            lines.append(f"- PR #{item['pr_id']}: {item['error']}")

    return "\n".join(lines) + "\n"


def run_batch_review_eval(
    *,
    repo_root: Path,
    dataset_root: Path,
    selected_cases: list[DatasetCasePaths],
    output_dir: Path,
    max_findings: int = 12,
    enable_leansearch: bool = True,
    deep_review_mode: str = "hybrid",
    deep_review_model: str | None = None,
    deep_review_base_url: str | None = None,
    deep_review_reasoning_effort: str | None = None,
    line_window: int = 25,
    evaluation_mode: str = "heuristic",
    judge_model: str | None = None,
    judge_base_url: str | None = None,
    judge_reasoning_effort: str | None = None,
    judge_shortlist_k: int = 4,
    write_per_pr: bool = False,
    fail_fast: bool = False,
) -> dict[str, Any]:
    """Run the reviewer over a batch of dataset PRs and aggregate eval signals."""
    per_pr: list[dict[str, Any]] = []
    failures: list[dict[str, Any]] = []

    per_pr_root = output_dir / "per_pr"
    for case_paths in selected_cases:
        try:
            case, result = review_case_from_paths(
                repo_root=repo_root,
                pr_json_path=case_paths.pr_json_path,
                pr_diff_path=case_paths.pr_diff_path,
                mode="dataset",
                max_findings=max_findings,
                enable_leansearch=enable_leansearch,
                deep_review_mode=deep_review_mode,
                deep_review_model=deep_review_model,
                deep_review_base_url=deep_review_base_url,
                deep_review_reasoning_effort=deep_review_reasoning_effort,
            )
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
            per_pr.append(_per_pr_summary(case, result, evaluation))
            if write_per_pr:
                write_review_artifacts(
                    per_pr_root / f"pr_{case.pr_id}",
                    case,
                    result,
                    evaluation=evaluation,
                )
        except Exception as exc:
            failure = {
                "pr_id": case_paths.pr_id,
                "pr_json_path": str(case_paths.pr_json_path),
                "pr_diff_path": str(case_paths.pr_diff_path),
                "error": str(exc),
            }
            failures.append(failure)
            if fail_fast:
                raise

    batch_payload = aggregate_batch_results(
        dataset_root=dataset_root,
        selected_cases=selected_cases,
        per_pr=per_pr,
        failures=failures,
        line_window=line_window,
        enable_leansearch=enable_leansearch,
        evaluation_mode=evaluation_mode,
        judge_model=judge_model,
    )

    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "aggregate.json").write_text(
        json.dumps(batch_payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (output_dir / "report.md").write_text(
        render_batch_report(batch_payload),
        encoding="utf-8",
    )

    return batch_payload
