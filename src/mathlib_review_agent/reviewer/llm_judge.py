"""LLM-backed semantic judge for reviewer evaluation."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from .llm_client import DEFAULT_REASONING_EFFORT, LLMClientConfig, StreamingChatClient
from .models import Finding, HistoricalReviewThread, PRReviewCase


DEFAULT_JUDGE_MODEL = "gpt-5.4"


@dataclass(slots=True)
class LLMJudgeConfig(LLMClientConfig):
    timeout_seconds: int = 60

    @classmethod
    def from_env(
        cls,
        *,
        model: str | None = None,
        api_key: str | None = None,
        base_url: str | None = None,
        reasoning_effort: str | None = None,
    ) -> "LLMJudgeConfig":
        config = LLMClientConfig.from_env(
            model=model or DEFAULT_JUDGE_MODEL,
            api_key=api_key,
            base_url=base_url,
            reasoning_effort=reasoning_effort or DEFAULT_REASONING_EFFORT,
            timeout_seconds=60,
        )
        return cls(
            model=config.model,
            api_key=config.api_key,
            base_url=config.base_url,
            timeout_seconds=config.timeout_seconds,
            reasoning_effort=config.reasoning_effort,
        )


def _thread_body(thread: HistoricalReviewThread) -> str:
    return "\n".join(comment.body for comment in thread.comments)


def _finding_payload(finding: Finding) -> dict[str, Any]:
    return {
        "finding_id": finding.finding_id,
        "slot_key": finding.slot_key,
        "severity": finding.severity,
        "confidence": finding.confidence,
        "file": finding.file,
        "line_hint": finding.line_hint,
        "title": finding.title,
        "rationale": finding.rationale,
        "suggested_action": finding.suggested_action,
        "rule_ids": finding.rule_ids,
        "policy_rule_ids": finding.policy_rule_ids,
    }


def _snippet_for_line(case: PRReviewCase, file_path: str, line_hint: int | None, *, radius: int = 3) -> list[str]:
    if line_hint is None:
        return []
    for diff_file in case.diff_files:
        if diff_file.path != file_path:
            continue
        for hunk in diff_file.hunks:
            relevant = [
                line
                for line in hunk.lines
                if (
                    line.new_lineno is not None
                    and abs(line.new_lineno - line_hint) <= radius
                )
                or (
                    line.old_lineno is not None
                    and abs(line.old_lineno - line_hint) <= radius
                )
            ]
            if not relevant:
                continue
            snippet: list[str] = []
            for line in relevant:
                prefix = {"add": "+", "del": "-", "ctx": " "}.get(line.kind, " ")
                left = "" if line.old_lineno is None else str(line.old_lineno)
                right = "" if line.new_lineno is None else str(line.new_lineno)
                snippet.append(f"{left:>4} {right:>4} {prefix} {line.text}")
            return snippet
    return []


class ReviewSemanticJudge:
    """Use an external LLM to semantically judge thread-to-finding matches."""

    def __init__(self, config: LLMJudgeConfig) -> None:
        self.config = config
        self.client = StreamingChatClient(config)

    def judge_thread(
        self,
        *,
        case: PRReviewCase,
        thread: HistoricalReviewThread,
        candidates: list[Finding],
    ) -> dict[str, Any]:
        prompt_payload = {
            "task": (
                "Decide whether any candidate reviewer finding is semantically the same review issue "
                "as the historical GitHub review thread. Use semantics, not keyword overlap."
            ),
            "matching_standard": {
                "same_issue": "The finding captures essentially the same underlying review concern.",
                "partial_overlap": "The finding is related but materially broader, weaker, or different.",
                "no_match": "None of the findings captures the thread's real concern.",
            },
            "instructions": [
                "Prefer semantic meaning over shared words.",
                "Line numbers are helpful but not decisive.",
                "A location near the thread is not enough by itself.",
                "Choose at most one candidate finding.",
                "If no candidate truly matches, return no_match and null finding_id.",
            ],
            "pr_context": {
                "pr_id": case.pr_id,
                "title": case.title,
                "body": case.body,
            },
            "historical_thread": {
                "path": thread.path,
                "line": thread.line,
                "original_line": thread.original_line,
                "body": _thread_body(thread),
                "diff_snippet": _snippet_for_line(
                    case,
                    thread.path,
                    thread.line if thread.line is not None else thread.original_line,
                ),
            },
            "candidate_findings": [
                {
                    **_finding_payload(finding),
                    "diff_snippet": _snippet_for_line(case, finding.file, finding.line_hint),
                }
                for finding in candidates
            ],
            "response_schema": {
                "selected_finding_id": "string or null",
                "verdict": "same_issue | partial_overlap | no_match",
                "confidence": "high | medium | low",
                "reason": "short explanation",
            },
        }

        system_message = (
            "You are judging semantic equivalence between a historical GitHub review thread and reviewer findings "
            "for a Lean/Mathlib pull request. Return strict JSON only."
        )
        payload = self.client.complete_json(
            system_message=system_message,
            user_message=json.dumps(prompt_payload, ensure_ascii=False),
        ) or {}
        return {
            "selected_finding_id": payload.get("selected_finding_id"),
            "verdict": payload.get("verdict", "no_match"),
            "confidence": payload.get("confidence", "low"),
            "reason": payload.get("reason", ""),
            "model": self.config.model,
            "reasoning_effort": self.config.reasoning_effort,
        }
