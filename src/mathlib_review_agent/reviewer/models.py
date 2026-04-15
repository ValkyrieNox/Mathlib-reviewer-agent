"""Core data models for the reviewer pipeline."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class PRComment:
    author: str
    body: str
    created_at: str | None = None
    updated_at: str | None = None
    database_id: int | None = None


@dataclass(slots=True)
class PRReview:
    author: str
    state: str
    body: str
    submitted_at: str | None = None
    database_id: int | None = None


@dataclass(slots=True)
class ReviewThreadComment:
    author: str
    body: str
    path: str | None = None
    line: int | None = None
    original_line: int | None = None
    created_at: str | None = None
    updated_at: str | None = None
    database_id: int | None = None


@dataclass(slots=True)
class HistoricalReviewThread:
    path: str
    line: int | None
    original_line: int | None
    is_resolved: bool
    is_outdated: bool
    comments: list[ReviewThreadComment] = field(default_factory=list)


@dataclass(slots=True)
class CommitSummary:
    oid: str
    message: str
    additions: int | None = None
    deletions: int | None = None
    changed_files: int | None = None
    authored_date: str | None = None
    committed_date: str | None = None


@dataclass(slots=True)
class DiffLine:
    kind: str
    text: str
    old_lineno: int | None
    new_lineno: int | None


@dataclass(slots=True)
class DiffHunk:
    header: str
    old_start: int
    old_count: int
    new_start: int
    new_count: int
    lines: list[DiffLine] = field(default_factory=list)

    @property
    def added_lines(self) -> list[DiffLine]:
        return [line for line in self.lines if line.kind == "add"]

    @property
    def deleted_lines(self) -> list[DiffLine]:
        return [line for line in self.lines if line.kind == "del"]

    @property
    def context_lines(self) -> list[DiffLine]:
        return [line for line in self.lines if line.kind == "ctx"]


@dataclass(slots=True)
class DiffFile:
    old_path: str
    new_path: str
    hunks: list[DiffHunk] = field(default_factory=list)
    additions: int = 0
    deletions: int = 0
    is_new_file: bool = False
    is_deleted_file: bool = False

    @property
    def path(self) -> str:
        return self.new_path if self.new_path != "/dev/null" else self.old_path

    @property
    def is_lean_file(self) -> bool:
        return self.path.endswith(".lean")

    def all_added_lines(self) -> list[DiffLine]:
        return [line for hunk in self.hunks for line in hunk.added_lines]

    def all_deleted_lines(self) -> list[DiffLine]:
        return [line for hunk in self.hunks for line in hunk.deleted_lines]

    def added_text(self) -> str:
        return "\n".join(line.text for line in self.all_added_lines())

    def deleted_text(self) -> str:
        return "\n".join(line.text for line in self.all_deleted_lines())

    def changed_text(self) -> str:
        return "\n".join(line.text for hunk in self.hunks for line in hunk.lines if line.kind != "ctx")


@dataclass(slots=True)
class DeclarationChange:
    kind: str
    name: str
    file_path: str
    line: int | None
    header: str
    signature_hint: str


@dataclass(slots=True)
class PRReviewCase:
    pr_id: int
    title: str
    body: str
    author: str
    base_ref: str
    head_ref: str
    state: str
    created_at: str | None
    updated_at: str | None
    merged_at: str | None
    is_draft: bool
    labels: list[str]
    comments: list[PRComment]
    reviews: list[PRReview]
    review_threads: list[HistoricalReviewThread]
    commits: list[CommitSummary]
    diff_raw: str
    diff_files: list[DiffFile]
    mode: str
    source_json_path: str | None = None
    source_diff_path: str | None = None


@dataclass(slots=True)
class RuntimeRule:
    rule_id: str
    cluster_id: str | None
    title: str
    canonical_statement: str
    object_kind: str
    primary_review_angle: str
    secondary_review_angles: list[str]
    primary_source_layer: str
    action_intent: str
    target_scope: str
    primary_domain_scope: str
    execution_class: str
    confidence_class: str
    severity_default: str
    official_basis: bool
    trigger_signals: list[str]
    exceptions: list[str]
    metadata: dict[str, Any]
    status: str
    source_variant_ids: list[str]
    conflicts_with: list[str]
    slot_key: str
    slot_display_name: str

    @property
    def combined_text(self) -> str:
        return f"{self.title}\n{self.canonical_statement}"


@dataclass(slots=True)
class RuntimeSlot:
    slot_key: str
    display_name: str
    slot_order: int
    angle_keys: list[str]
    rules: list[RuntimeRule]


@dataclass(slots=True)
class RuntimePack:
    pack_key: str
    pack_id: str
    display_name: str
    description: str
    consumer: str
    category: str
    slots: list[RuntimeSlot]


@dataclass(slots=True)
class ReviewerRuntimeBundle:
    reviewer_pack: RuntimePack
    support_pack: RuntimePack
    policy_pack: RuntimePack

    def slot_by_key(self) -> dict[str, RuntimeSlot]:
        return {slot.slot_key: slot for slot in self.reviewer_pack.slots}

    @property
    def support_rules(self) -> list[RuntimeRule]:
        return self.support_pack.slots[0].rules if self.support_pack.slots else []

    @property
    def policy_rules(self) -> list[RuntimeRule]:
        return self.policy_pack.slots[0].rules if self.policy_pack.slots else []


@dataclass(slots=True)
class ReviewSignals:
    declaration_changes: list[DeclarationChange]
    added_imports: list[str]
    removed_imports: list[str]
    file_paths: list[str]
    keywords: dict[str, int]
    file_metrics: dict[str, dict[str, int]]
    porting_markers: list[str]


@dataclass(slots=True)
class RouteDecision:
    slot_key: str
    skim: bool
    deep: bool
    score: int
    reasons: list[str] = field(default_factory=list)


@dataclass(slots=True)
class SemanticSearchHit:
    query: str
    full_name: str
    full_module_name: str
    kind: str
    signature: str
    type_signature: str
    informal_name: str
    informal_description: str
    distance: float
    source: str = "leansearch"


@dataclass(slots=True)
class SupportEvidence:
    slot_key: str
    query: str
    summary: str
    hits: list[SemanticSearchHit] = field(default_factory=list)
    uncertainty: str | None = None


@dataclass(slots=True)
class CandidateFinding:
    candidate_id: str
    slot_key: str
    severity: str
    confidence: str
    rule_ids: list[str]
    policy_rule_ids: list[str]
    file: str
    line_hint: int | None
    evidence_kind: str
    summary: str
    rationale: str
    suggested_action: str
    related_line_hints: list[int] = field(default_factory=list)
    support_evidence: list[SupportEvidence] = field(default_factory=list)
    historical_overlap: dict[str, Any] | None = None
    modifier_class_hint: str = "none"
    status: str = "draft"


@dataclass(slots=True)
class Finding:
    finding_id: str
    slot_key: str
    severity: str
    confidence: str
    rule_ids: list[str]
    policy_rule_ids: list[str]
    file: str
    line_hint: int | None
    title: str
    rationale: str
    suggested_action: str
    evidence_kind: str
    modifier_class_hint: str
    related_line_hints: list[int] = field(default_factory=list)
    support_evidence: list[SupportEvidence] = field(default_factory=list)


@dataclass(slots=True)
class ReviewResult:
    pr_id: int
    mode: str
    deep_review_mode: str
    routing: list[RouteDecision]
    candidates: list[CandidateFinding]
    findings: list[Finding]
    support_evidence: list[SupportEvidence]
    historical_thread_hits: list[dict[str, Any]]
