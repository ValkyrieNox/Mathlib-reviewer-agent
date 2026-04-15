"""LLM-backed deep slot review for high-signal reviewer findings."""

from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any

from .llm_client import DEFAULT_REASONING_EFFORT, LLMClientConfig, StreamingChatClient
from .models import (
    CandidateFinding,
    DeclarationChange,
    PRReviewCase,
    ReviewSignals,
    RouteDecision,
    SupportEvidence,
)
from .runtime import RetrievedRule, RuntimeSlot, tokenize


DEEP_LLM_SLOT_KEYS = {
    "file_import_namespace_home",
    "simp_rewrite_normal_form",
    "generalization_hypothesis_strength",
    "typeclass_instance_design",
    "existing_api_reuse_search",
    "public_api_shape",
    "abstraction_ownership_source_core_bridge",
    "performance_transparency",
}

SEVERITY_VALUES = {"high", "medium", "low"}
CONFIDENCE_VALUES = {"high", "medium", "low"}

SLOT_DECLARATION_KINDS: dict[str, set[str]] = {
    "proof_work": {"theorem", "lemma"},
    "simp_rewrite_normal_form": {"theorem", "lemma"},
    "generalization_hypothesis_strength": {"theorem", "lemma"},
    "typeclass_instance_design": {"instance", "class", "structure"},
    "existing_api_reuse_search": {"theorem", "lemma", "def", "abbrev"},
    "public_api_shape": {"theorem", "lemma", "def", "abbrev", "instance"},
    "performance_transparency": {"def", "abbrev", "instance", "theorem", "lemma"},
}

SLOT_EXTRA_INSTRUCTIONS = {
    "file_import_namespace_home": (
        "Only emit findings for concrete import placement, namespace ownership, or `_root_` issues. "
        "Do not emit generic 'check file organization' warnings."
    ),
    "proof_work": (
        "Focus on declaration-local proof structure. Emit only if the diff shows a concrete readability, "
        "fragility, or maintainability issue in the proof itself."
    ),
    "simp_rewrite_normal_form": (
        "Focus on rewrites, simp lemmas, unfolding, and normal-form choices. "
        "Do not emit generic 'look for a better lemma' warnings unless the diff itself shows a noncanonical rewrite pattern."
    ),
    "generalization_hypothesis_strength": (
        "Only emit if the theorem or lemma statement in the diff looks concretely over-specialized, under-generalized, "
        "or awkwardly parameterized based on the changed declaration."
    ),
    "typeclass_instance_design": (
        "Operate at declaration granularity. Avoid generic 'instance changes are risky' output. "
        "A valid finding should point to a specific instance/class/structure declaration or tightly grouped change "
        "and explain why it likely should not be an instance, should be scoped differently, or has problematic inference impact."
    ),
    "existing_api_reuse_search": (
        "Only emit if semantic retrieval or local evidence suggests a genuinely close existing Mathlib API. "
        "Name the likely reusable declaration when available."
    ),
    "public_api_shape": (
        "Focus on whether a new public declaration is a redundant wrapper, mis-shaped API surface, or should live under a different public entry point."
    ),
    "abstraction_ownership_source_core_bridge": (
        "This is a high-level policy slot. Only emit if the diff and PR metadata together show a real source/core/bridge or ownership mismatch."
    ),
    "performance_transparency": (
        "Only emit if the diff introduces concrete transparency, reducibility, `opaque`, or inference/performance-sensitive behavior."
    ),
    "compat_meta": (
        "Only emit if the diff contains concrete compatibility, porting, deprecation, or stale maintenance-note evidence."
    ),
}


@dataclass(slots=True)
class DeepSlotReviewConfig(LLMClientConfig):
    timeout_seconds: int = 90
    max_findings_per_slot: int = 3

    @classmethod
    def from_env(
        cls,
        *,
        model: str | None = None,
        api_key: str | None = None,
        base_url: str | None = None,
        reasoning_effort: str | None = None,
        timeout_seconds: int = 90,
        max_findings_per_slot: int = 3,
    ) -> "DeepSlotReviewConfig":
        config = LLMClientConfig.from_env(
            model=model,
            api_key=api_key,
            base_url=base_url,
            reasoning_effort=reasoning_effort or DEFAULT_REASONING_EFFORT,
            timeout_seconds=timeout_seconds,
        )
        return cls(
            model=config.model,
            api_key=config.api_key,
            base_url=config.base_url,
            timeout_seconds=config.timeout_seconds,
            reasoning_effort=config.reasoning_effort,
            max_findings_per_slot=max_findings_per_slot,
        )


@dataclass(slots=True)
class FocusRegion:
    file_path: str
    anchor_line: int | None
    label: str
    snippet: list[str]


def _stable_id(prefix: str, parts: list[str]) -> str:
    import hashlib

    digest = hashlib.sha1()
    for part in parts:
        digest.update(part.encode("utf-8"))
        digest.update(b"\0")
    return f"{prefix}-{digest.hexdigest()[:12]}"


def _normalize_severity(value: object) -> str:
    text = str(value or "").strip().lower()
    return text if text in SEVERITY_VALUES else "medium"


def _normalize_confidence(value: object) -> str:
    text = str(value or "").strip().lower()
    return text if text in CONFIDENCE_VALUES else "medium"


def _line_from_payload(value: object) -> int | None:
    if value is None or value == "":
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _declaration_payload(change: DeclarationChange) -> dict[str, object]:
    return {
        "kind": change.kind,
        "name": change.name,
        "file_path": change.file_path,
        "line": change.line,
        "header": change.header,
        "signature_hint": change.signature_hint,
    }


def _rule_payload(item: RetrievedRule) -> dict[str, object]:
    rule = item.rule
    return {
        "rule_id": rule.rule_id,
        "title": rule.title,
        "canonical_statement": rule.canonical_statement,
        "official_basis": rule.official_basis,
        "action_intent": rule.action_intent,
        "target_scope": rule.target_scope,
        "primary_domain_scope": rule.primary_domain_scope,
        "execution_class": rule.execution_class,
        "confidence_class": rule.confidence_class,
        "severity_default": rule.severity_default,
        "trigger_signals": rule.trigger_signals,
        "exceptions": rule.exceptions,
        "metadata": rule.metadata,
        "retrieval_score": round(item.score, 3),
        "overlap_terms": item.overlap_terms[:12],
    }


def _support_payload(evidence: SupportEvidence) -> dict[str, object]:
    return {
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
            for hit in evidence.hits[:3]
        ],
    }


def _format_hunk_lines(case: PRReviewCase, file_path: str, line_hint: int | None, *, radius: int = 5) -> list[str]:
    for diff_file in case.diff_files:
        if diff_file.path != file_path:
            continue
        if line_hint is None and diff_file.hunks:
            relevant = diff_file.hunks[0].lines[: min(12, len(diff_file.hunks[0].lines))]
            return [
                f"{'' if line.old_lineno is None else line.old_lineno:>4} "
                f"{'' if line.new_lineno is None else line.new_lineno:>4} "
                f"{ {'add': '+', 'del': '-', 'ctx': ' '}.get(line.kind, ' ') } {line.text}"
                for line in relevant
            ]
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
            return [
                f"{'' if line.old_lineno is None else line.old_lineno:>4} "
                f"{'' if line.new_lineno is None else line.new_lineno:>4} "
                f"{ {'add': '+', 'del': '-', 'ctx': ' '}.get(line.kind, ' ') } {line.text}"
                for line in relevant
            ]
    return []


def _slot_declarations(slot_key: str, signals: ReviewSignals) -> list[DeclarationChange]:
    kinds = SLOT_DECLARATION_KINDS.get(slot_key)
    if kinds is None:
        return signals.declaration_changes
    return [change for change in signals.declaration_changes if change.kind in kinds]


def _slot_anchor_lines(case: PRReviewCase, slot_key: str) -> list[tuple[str, int | None, str]]:
    anchors: list[tuple[str, int | None, str]] = []
    for diff_file in case.diff_files:
        for line in diff_file.all_added_lines():
            stripped = line.text.strip()
            if slot_key == "file_import_namespace_home" and (
                stripped.startswith("import ") or "_root_" in stripped or stripped.startswith("namespace ")
            ):
                anchors.append((diff_file.path, line.new_lineno, stripped))
            elif slot_key == "simp_rewrite_normal_form" and (
                any(token in stripped for token in ("simp", "rw", "erw", "change"))
            ):
                anchors.append((diff_file.path, line.new_lineno, stripped))
            elif slot_key == "performance_transparency" and (
                any(token in stripped for token in ("reducible", "irreducible", "opaque ", "set_option maxHeartbeats"))
            ):
                anchors.append((diff_file.path, line.new_lineno, stripped))
            elif slot_key == "compat_meta" and (
                "porting note" in stripped.lower()
                or "#align" in stripped
                or "deprecated" in stripped.lower()
            ):
                anchors.append((diff_file.path, line.new_lineno, stripped))
            elif slot_key == "typeclass_instance_design" and (
                stripped.startswith("instance ")
                or stripped.startswith("class ")
                or stripped.startswith("structure ")
            ):
                anchors.append((diff_file.path, line.new_lineno, stripped))
    return anchors[:10]


def _collect_focus_regions(
    case: PRReviewCase,
    signals: ReviewSignals,
    slot_key: str,
    heuristic_candidates: list[CandidateFinding],
) -> list[FocusRegion]:
    raw_anchors: list[tuple[str, int | None, str]] = []
    for change in _slot_declarations(slot_key, signals)[:6]:
        raw_anchors.append((change.file_path, change.line, change.header))
    for candidate in heuristic_candidates[:5]:
        raw_anchors.append((candidate.file, candidate.line_hint, candidate.summary))
    raw_anchors.extend(_slot_anchor_lines(case, slot_key))

    if not raw_anchors:
        for diff_file in case.diff_files[:3]:
            raw_anchors.append((diff_file.path, diff_file.hunks[0].new_start if diff_file.hunks else None, "changed hunk"))

    deduped: list[tuple[str, int | None, str]] = []
    for file_path, line_hint, label in raw_anchors:
        duplicate = False
        for existing_file, existing_line, _ in deduped:
            if file_path != existing_file:
                continue
            if line_hint is None and existing_line is None:
                duplicate = True
                break
            if line_hint is not None and existing_line is not None and abs(line_hint - existing_line) <= 6:
                duplicate = True
                break
        if not duplicate:
            deduped.append((file_path, line_hint, label))

    regions: list[FocusRegion] = []
    for file_path, line_hint, label in deduped[:6]:
        snippet = _format_hunk_lines(case, file_path, line_hint)
        if not snippet:
            continue
        regions.append(
            FocusRegion(
                file_path=file_path,
                anchor_line=line_hint,
                label=label,
                snippet=snippet,
            )
        )
    return regions


def _heuristic_hint_payload(candidate: CandidateFinding) -> dict[str, object]:
    return {
        "summary": candidate.summary,
        "file": candidate.file,
        "line_hint": candidate.line_hint,
        "severity": candidate.severity,
        "confidence": candidate.confidence,
        "rationale": candidate.rationale,
    }


def _rule_search_terms(item: RetrievedRule) -> set[str]:
    rule = item.rule
    return tokenize(
        "\n".join(
            [
                rule.title,
                rule.canonical_statement,
                " ".join(rule.trigger_signals),
                " ".join(rule.exceptions),
                " ".join(rule.secondary_review_angles),
                rule.target_scope,
                rule.primary_domain_scope,
                " ".join(str(value) for value in rule.metadata.values()),
            ]
        )
    )


def _score_rule_grounding(search_terms: set[str], item: RetrievedRule) -> tuple[int, list[str]]:
    overlap = sorted(search_terms.intersection(_rule_search_terms(item)))
    return len(overlap), overlap


def _find_best_grounded_rule(
    search_terms: set[str],
    rules: list[RetrievedRule],
) -> tuple[RetrievedRule | None, int, list[str]]:
    best_item: RetrievedRule | None = None
    best_score = -1
    best_overlap: list[str] = []
    for item in rules:
        score, overlap = _score_rule_grounding(search_terms, item)
        if score > best_score or (score == best_score and item.score > (best_item.score if best_item else -1.0)):
            best_item = item
            best_score = score
            best_overlap = overlap
    return best_item, best_score, best_overlap


def _choose_grounded_rule_ids(
    raw_rule_ids: list[str],
    *,
    search_text: str,
    retrieved_rules: list[RetrievedRule],
) -> list[str]:
    search_terms = tokenize(search_text)
    if not search_terms or not retrieved_rules:
        return [rule_id for rule_id in raw_rule_ids if rule_id]

    rule_by_id = {item.rule.rule_id: item for item in retrieved_rules}
    grounded_ids: list[str] = []

    for rule_id in raw_rule_ids:
        item = rule_by_id.get(rule_id)
        if item is None:
            continue
        score, _ = _score_rule_grounding(search_terms, item)
        if score >= 1:
            grounded_ids.append(rule_id)

    if grounded_ids:
        return grounded_ids

    best_item, best_score, _ = _find_best_grounded_rule(search_terms, retrieved_rules)
    if best_item is not None and best_score >= 2:
        return [best_item.rule.rule_id]
    return []


def _candidate_anchor_lines(
    *,
    file_path: str,
    focus_regions: list[FocusRegion],
    heuristic_candidates: list[CandidateFinding],
) -> list[int]:
    anchors: set[int] = set()
    for region in focus_regions:
        if region.file_path == file_path and region.anchor_line is not None:
            anchors.add(region.anchor_line)
    for candidate in heuristic_candidates:
        if candidate.file == file_path and candidate.line_hint is not None:
            anchors.add(candidate.line_hint)
    return sorted(anchors)


def _snap_line_hint(
    *,
    file_path: str,
    requested_line: int | None,
    focus_regions: list[FocusRegion],
    heuristic_candidates: list[CandidateFinding],
) -> tuple[int | None, list[int]]:
    anchors = _candidate_anchor_lines(
        file_path=file_path,
        focus_regions=focus_regions,
        heuristic_candidates=heuristic_candidates,
    )
    if not anchors:
        return requested_line, []
    if requested_line is None:
        return anchors[0], anchors
    nearest = min(anchors, key=lambda anchor: abs(anchor - requested_line))
    if abs(nearest - requested_line) <= 24:
        return nearest, anchors
    return nearest, anchors


class DeepSlotReviewer:
    """LLM-backed slot reviewer for deep-review passes."""

    def __init__(self, config: DeepSlotReviewConfig) -> None:
        self.config = config
        self.client = StreamingChatClient(config)

    def supports_slot(self, slot_key: str) -> bool:
        return slot_key in DEEP_LLM_SLOT_KEYS

    def _slot_prompt_payload(
        self,
        *,
        case: PRReviewCase,
        signals: ReviewSignals,
        decision: RouteDecision,
        slot: RuntimeSlot,
        retrieved_rules: list[RetrievedRule],
        policy_rules: list[RetrievedRule],
        support_evidence: list[SupportEvidence],
        heuristic_candidates: list[CandidateFinding],
    ) -> dict[str, object]:
        focus_regions = _collect_focus_regions(case, signals, slot.slot_key, heuristic_candidates)
        declarations = _slot_declarations(slot.slot_key, signals)
        relevant_files = {
            region.file_path for region in focus_regions
        } | {change.file_path for change in declarations[:6]}
        filtered_metrics = {
            file_path: metrics
            for file_path, metrics in signals.file_metrics.items()
            if file_path in relevant_files
        }
        return {
            "task": "Produce high-signal Mathlib review findings for one reviewer slot.",
            "slot": {
                "slot_key": slot.slot_key,
                "display_name": slot.display_name,
                "routing_reasons": decision.reasons,
                "deep": decision.deep,
                "score": decision.score,
            },
            "review_standard": [
                "Stay strictly inside Lean/Mathlib/style review. Do not introduce unrelated software-engineering advice.",
                "Use the canonical rules as the main norm source.",
                "Use the diff and support evidence as the factual basis.",
                "Cite only rules that are genuinely relevant to the specific finding; do not reuse a rule id unless the finding is grounded in that rule.",
                "Anchor each finding to the closest concrete declaration or hunk when the issue is local.",
                "Emit zero findings if the evidence is too weak.",
                "Do not emit vague warnings such as 'needs scrutiny' or 'consider reviewing this'.",
                "Each finding must be independently actionable and tied to a concrete declaration or diff hunk.",
                "Prefer fewer precise findings over many generic ones, but do emit multiple findings when they are genuinely distinct.",
                SLOT_EXTRA_INSTRUCTIONS.get(slot.slot_key, ""),
            ],
            "pr": {
                "pr_id": case.pr_id,
                "title": case.title,
                "body": case.body,
                "labels": case.labels,
                "files": [diff_file.path for diff_file in case.diff_files],
            },
            "declaration_changes": [_declaration_payload(change) for change in declarations[:8]],
            "file_metrics": filtered_metrics,
            "focus_regions": [
                {
                    "file_path": region.file_path,
                    "anchor_line": region.anchor_line,
                    "label": region.label,
                    "snippet": region.snippet,
                }
                for region in focus_regions
            ],
            "retrieved_rules": [_rule_payload(item) for item in retrieved_rules[:8]],
            "policy_rules": [_rule_payload(item) for item in policy_rules[:4]],
            "support_evidence": [_support_payload(item) for item in support_evidence[:2]],
            "heuristic_hints": [_heuristic_hint_payload(item) for item in heuristic_candidates[:4]],
            "response_schema": {
                "findings": [
                    {
                        "title": "short finding title",
                        "file": "changed file path or null",
                        "line_hint": "integer line number or null",
                        "severity": "high | medium | low",
                        "confidence": "high | medium | low",
                        "rationale": "2-4 sentences grounded in rules and diff evidence",
                        "suggested_action": "specific change request",
                        "rule_ids": ["one or more applicable retrieved rule ids"],
                        "policy_rule_ids": ["optional policy rule ids"],
                    }
                ]
            },
        }

    def review_slot(
        self,
        *,
        case: PRReviewCase,
        signals: ReviewSignals,
        decision: RouteDecision,
        slot: RuntimeSlot,
        retrieved_rules: list[RetrievedRule],
        policy_rules: list[RetrievedRule],
        support_evidence: list[SupportEvidence],
        heuristic_candidates: list[CandidateFinding],
    ) -> list[CandidateFinding]:
        payload = self._slot_prompt_payload(
            case=case,
            signals=signals,
            decision=decision,
            slot=slot,
            retrieved_rules=retrieved_rules,
            policy_rules=policy_rules,
            support_evidence=support_evidence,
            heuristic_candidates=heuristic_candidates,
        )
        system_message = (
            "You are a strict Mathlib reviewer. Apply the supplied canonical rules deeply and conservatively. "
            "Return strict JSON only."
        )
        response = self.client.complete_json(
            system_message=system_message,
            user_message=json.dumps(payload, ensure_ascii=False),
        )
        if isinstance(response, list):
            response = {"findings": response}
        raw_findings = response.get("findings") if isinstance(response, dict) else None
        if not isinstance(raw_findings, list):
            return []

        valid_files = {diff_file.path for diff_file in case.diff_files}
        valid_rule_ids = {item.rule.rule_id for item in retrieved_rules}
        valid_policy_ids = {item.rule.rule_id for item in policy_rules}
        focus_regions = _collect_focus_regions(case, signals, slot.slot_key, heuristic_candidates)

        findings: list[CandidateFinding] = []
        for raw in raw_findings[: self.config.max_findings_per_slot]:
            if not isinstance(raw, dict):
                continue
            title = str(raw.get("title") or "").strip()
            rationale = str(raw.get("rationale") or "").strip()
            suggested_action = str(raw.get("suggested_action") or "").strip()
            if not title or not rationale or not suggested_action:
                continue
            file_path = str(raw.get("file") or "").strip()
            if file_path and file_path not in valid_files:
                continue
            line_hint = _line_from_payload(raw.get("line_hint"))
            search_text = "\n".join([title, rationale, suggested_action, file_path, str(line_hint or "")])
            rule_ids = _choose_grounded_rule_ids(
                [
                    str(rule_id)
                    for rule_id in raw.get("rule_ids", [])
                    if isinstance(rule_id, str) and rule_id in valid_rule_ids
                ],
                search_text=search_text,
                retrieved_rules=retrieved_rules,
            )
            policy_rule_ids = [
                str(rule_id)
                for rule_id in raw.get("policy_rule_ids", [])
                if isinstance(rule_id, str) and rule_id in valid_policy_ids
            ]
            if not rule_ids and retrieved_rules:
                rule_ids = _choose_grounded_rule_ids(
                    [],
                    search_text=search_text,
                    retrieved_rules=retrieved_rules,
                )
            if not rule_ids:
                continue
            if not file_path and heuristic_candidates:
                file_path = heuristic_candidates[0].file
            if not file_path and case.diff_files:
                file_path = case.diff_files[0].path
            if not file_path:
                continue
            snapped_line_hint, anchor_lines = _snap_line_hint(
                file_path=file_path,
                requested_line=line_hint,
                focus_regions=focus_regions,
                heuristic_candidates=heuristic_candidates,
            )
            if snapped_line_hint is not None:
                line_hint = snapped_line_hint
            related_line_hints = [line_hint] if line_hint is not None else []
            for anchor in anchor_lines[:4]:
                if anchor not in related_line_hints:
                    related_line_hints.append(anchor)

            findings.append(
                CandidateFinding(
                    candidate_id=_stable_id(
                        "CF",
                        [slot.slot_key, file_path, str(line_hint), title],
                    ),
                    slot_key=slot.slot_key,
                    severity=_normalize_severity(raw.get("severity")),
                    confidence=_normalize_confidence(raw.get("confidence")),
                    rule_ids=rule_ids,
                    policy_rule_ids=policy_rule_ids,
                    file=file_path,
                    line_hint=line_hint,
                    evidence_kind="llm_rule_grounded",
                    summary=title,
                    rationale=rationale,
                    suggested_action=suggested_action,
                    related_line_hints=related_line_hints,
                    support_evidence=support_evidence[:2],
                    historical_overlap=None,
                    modifier_class_hint=(
                        retrieved_rules[0].rule.execution_class
                        if retrieved_rules
                        and retrieved_rules[0].rule.execution_class in {"safe_fix", "guarded_fix", "manual_only"}
                        else "none"
                    ),
                    status="validated",
                )
            )
        return findings
