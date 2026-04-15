"""Structured and markdown rendering for reviewer outputs."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .models import Finding, PRReviewCase, ReviewResult, SupportEvidence


def _support_evidence_payload(evidence: SupportEvidence) -> dict[str, Any]:
    return {
        "slot_key": evidence.slot_key,
        "query": evidence.query,
        "summary": evidence.summary,
        "uncertainty": evidence.uncertainty,
        "hits": [
            {
                "full_name": hit.full_name,
                "full_module_name": hit.full_module_name,
                "kind": hit.kind,
                "signature": hit.signature,
                "type_signature": hit.type_signature,
                "informal_name": hit.informal_name,
                "informal_description": hit.informal_description,
                "distance": hit.distance,
                "source": hit.source,
            }
            for hit in evidence.hits
        ],
    }


def _finding_payload(finding: Finding) -> dict[str, Any]:
    return {
        "finding_id": finding.finding_id,
        "slot_key": finding.slot_key,
        "severity": finding.severity,
        "confidence": finding.confidence,
        "evidence_kind": finding.evidence_kind,
        "rule_ids": finding.rule_ids,
        "policy_rule_ids": finding.policy_rule_ids,
        "file": finding.file,
        "line_hint": finding.line_hint,
        "title": finding.title,
        "rationale": finding.rationale,
        "suggested_action": finding.suggested_action,
        "modifier_class_hint": finding.modifier_class_hint,
        "related_line_hints": finding.related_line_hints,
        "support_evidence": [_support_evidence_payload(item) for item in finding.support_evidence],
    }


def review_case_summary(case: PRReviewCase) -> dict[str, Any]:
    return {
        "pr_id": case.pr_id,
        "title": case.title,
        "author": case.author,
        "mode": case.mode,
        "base_ref": case.base_ref,
        "head_ref": case.head_ref,
        "is_draft": case.is_draft,
        "labels": case.labels,
        "file_count": len(case.diff_files),
        "files": [diff_file.path for diff_file in case.diff_files],
        "comment_count": len(case.comments),
        "review_count": len(case.reviews),
        "historical_thread_count": len(case.review_threads),
        "source_json_path": case.source_json_path,
        "source_diff_path": case.source_diff_path,
    }


def review_result_to_dict(
    case: PRReviewCase,
    result: ReviewResult,
    *,
    evaluation: dict[str, Any] | None = None,
) -> dict[str, Any]:
    return {
        "case": review_case_summary(case),
        "summary": {
            "deep_review_mode": result.deep_review_mode,
            "routing_count": len(result.routing),
            "candidate_count": len(result.candidates),
            "finding_count": len(result.findings),
            "support_evidence_count": len(result.support_evidence),
            "historical_thread_hit_count": len(result.historical_thread_hits),
        },
        "routing": [
            {
                "slot_key": decision.slot_key,
                "skim": decision.skim,
                "deep": decision.deep,
                "score": decision.score,
                "reasons": decision.reasons,
            }
            for decision in result.routing
        ],
        "findings": [_finding_payload(finding) for finding in result.findings],
        "support_evidence": [_support_evidence_payload(item) for item in result.support_evidence],
        "historical_thread_hits": result.historical_thread_hits,
        "evaluation": evaluation,
    }


def _location(finding: Finding) -> str:
    if finding.line_hint is None:
        return finding.file
    return f"{finding.file}:{finding.line_hint}"


def _render_support_block(finding: Finding) -> list[str]:
    lines: list[str] = []
    for evidence in finding.support_evidence[:2]:
        lines.append(f"  semantic support: {evidence.summary}")
        for hit in evidence.hits[:2]:
            lines.append(
                f"  nearby API: `{hit.full_name}` in `{hit.full_module_name}` "
                f"(distance {hit.distance:.3f})"
            )
        if evidence.uncertainty:
            lines.append(f"  retrieval note: {evidence.uncertainty}")
    return lines


def render_review_markdown(
    case: PRReviewCase,
    result: ReviewResult,
    *,
    evaluation: dict[str, Any] | None = None,
) -> str:
    lines = [
        f"# Reviewer Report: PR #{case.pr_id}",
        "",
        f"Title: {case.title}",
        f"Author: {case.author}",
        f"Mode: {case.mode}",
        f"Deep Review Mode: {result.deep_review_mode}",
        f"Files changed: {len(case.diff_files)}",
        f"Findings: {len(result.findings)}",
        "",
        "## Routed Slots",
    ]

    for decision in result.routing:
        level = "deep" if decision.deep else "skim"
        reason_text = "; ".join(decision.reasons[:3])
        lines.append(f"- `{decision.slot_key}`: {level} (score {decision.score})")
        if reason_text:
            lines.append(f"  reasons: {reason_text}")

    lines.append("")
    lines.append("## Findings")
    if not result.findings:
        lines.append("No findings were emitted for this PR.")
    else:
        for index, finding in enumerate(result.findings, start=1):
            lines.append(
                f"{index}. [{finding.severity}/{finding.confidence}] {finding.title}"
            )
            lines.append(f"   location: `{_location(finding)}`")
            lines.append(f"   slot: `{finding.slot_key}`")
            lines.append(f"   evidence: `{finding.evidence_kind}`")
            if len(finding.related_line_hints) > 1:
                preview = ", ".join(str(line_hint) for line_hint in finding.related_line_hints[:6])
                if len(finding.related_line_hints) > 6:
                    preview = f"{preview}, ..."
                lines.append(f"   nearby lines: {preview}")
            if finding.rule_ids:
                lines.append(f"   rule ids: {', '.join(f'`{rule_id}`' for rule_id in finding.rule_ids[:4])}")
            if finding.policy_rule_ids:
                lines.append(
                    f"   policy ids: {', '.join(f'`{rule_id}`' for rule_id in finding.policy_rule_ids[:4])}"
                )
            lines.append(f"   rationale: {finding.rationale}")
            lines.append(f"   suggested action: {finding.suggested_action}")
            lines.extend(_render_support_block(finding))

    if evaluation:
        summary = evaluation["summary"]
        lines.extend(
            [
                "",
                "## Historical Comparison",
                f"- evaluation mode: {summary['evaluation_mode']}",
                f"- historical threads: {summary['historical_thread_count']}",
                f"- matched historical threads: {summary['matched_thread_count']}",
                f"- partial-overlap threads: {summary.get('partial_thread_count', 0)}",
                f"- matched findings: {summary['matched_finding_count']}",
                f"- partial-overlap findings: {summary.get('partially_matched_finding_count', 0)}",
                f"- recall proxy: {summary['recall_proxy']}",
                f"- precision proxy: {summary['precision_proxy']}",
            ]
        )
        if summary.get("judge_model"):
            lines.append(f"- judge model: {summary['judge_model']}")

    return "\n".join(lines) + "\n"


def write_review_artifacts(
    output_dir: Path,
    case: PRReviewCase,
    result: ReviewResult,
    *,
    evaluation: dict[str, Any] | None = None,
) -> dict[str, Path]:
    """Write the standard reviewer output bundle for one PR."""
    output_dir.mkdir(parents=True, exist_ok=True)

    review_case_path = output_dir / "review_case.json"
    review_result_path = output_dir / "review_result.json"
    evaluation_path = output_dir / "evaluation.json"
    review_markdown_path = output_dir / "review.md"

    review_case_path.write_text(
        json.dumps(review_case_summary(case), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    review_result_path.write_text(
        json.dumps(review_result_to_dict(case, result, evaluation=evaluation), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    evaluation_path.write_text(
        json.dumps(evaluation or {}, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    review_markdown_path.write_text(
        render_review_markdown(case, result, evaluation=evaluation),
        encoding="utf-8",
    )

    return {
        "review_case": review_case_path,
        "review_result": review_result_path,
        "evaluation": evaluation_path,
        "review_markdown": review_markdown_path,
    }
