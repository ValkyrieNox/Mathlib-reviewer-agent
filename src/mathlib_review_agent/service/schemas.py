"""Pydantic schemas for the reviewer HTTP service."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field


class ReviewOptions(BaseModel):
    model_config = ConfigDict(extra="forbid")

    repo_root: str | None = None
    max_findings: int = Field(default=12, ge=1, le=50)
    enable_leansearch: bool = True
    deep_review_mode: Literal["heuristic", "hybrid", "llm"] = "hybrid"
    review_model: str | None = None
    review_base_url: str | None = None
    review_reasoning_effort: str | None = None
    include_evaluation: bool = False
    evaluation_mode: Literal["heuristic", "llm"] = "heuristic"
    line_window: int = Field(default=25, ge=1, le=500)
    judge_model: str | None = None
    judge_base_url: str | None = None
    judge_reasoning_effort: str | None = None
    judge_shortlist_k: int = Field(default=4, ge=1, le=20)


class PRPathsReviewRequest(ReviewOptions):
    model_config = ConfigDict(extra="forbid")

    pr_json_path: str
    pr_diff_path: str
    mode: str = "dataset"


class CodeReviewRequest(ReviewOptions):
    model_config = ConfigDict(extra="forbid")

    code: str
    file_path: str = "InlineReview.lean"
    title: str = "Inline Lean code review"
    body: str = ""
    imports: list[str] = Field(default_factory=list)
    prefix: str = ""
    suffix: str = ""
    mode: str = "inline"


class ReviewResponse(BaseModel):
    model_config = ConfigDict(extra="allow")

    input_kind: str
    request: dict[str, Any]
    case: dict[str, Any]
    summary: dict[str, Any]
    routing: list[dict[str, Any]]
    findings: list[dict[str, Any]]
    support_evidence: list[dict[str, Any]]
    historical_thread_hits: list[dict[str, Any]]
    evaluation: dict[str, Any] | None = None


class HealthResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    status: Literal["ok"] = "ok"
    service: str
    reviewer_pack: str
    support_pack: str
    policy_pack: str

