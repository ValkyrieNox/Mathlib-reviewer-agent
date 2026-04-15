"""Runtime bundle loading and rule retrieval."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

from .models import ReviewerRuntimeBundle, RuntimePack, RuntimeRule, RuntimeSlot


REPO_ROOT_SENTINEL = "pyproject.toml"
TOKEN_RE = re.compile(r"[A-Za-z][A-Za-z0-9_']+")


@dataclass(slots=True)
class RetrievedRule:
    rule: RuntimeRule
    score: float
    overlap_terms: list[str]


def locate_repo_root(start: Path) -> Path:
    """Find the mathlib-review-agent repo root from a path inside the repo."""
    current = start.resolve()
    if current.is_file():
        current = current.parent
    for candidate in [current, *current.parents]:
        if (candidate / REPO_ROOT_SENTINEL).exists():
            return candidate
    raise FileNotFoundError(f"could not find {REPO_ROOT_SENTINEL} above {start}")


def _read_json(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))


def _rule_from_payload(payload: dict[str, object], slot_key: str, slot_display_name: str) -> RuntimeRule:
    return RuntimeRule(
        rule_id=str(payload["rule_id"]),
        cluster_id=str(payload.get("cluster_id")) if payload.get("cluster_id") else None,
        title=str(payload["title"]),
        canonical_statement=str(payload["canonical_statement"]),
        object_kind=str(payload["object_kind"]),
        primary_review_angle=str(payload["primary_review_angle"]),
        secondary_review_angles=[str(item) for item in payload.get("secondary_review_angles", [])],
        primary_source_layer=str(payload["primary_source_layer"]),
        action_intent=str(payload["action_intent"]),
        target_scope=str(payload["target_scope"]),
        primary_domain_scope=str(payload["primary_domain_scope"]),
        execution_class=str(payload["execution_class"]),
        confidence_class=str(payload["confidence_class"]),
        severity_default=str(payload["severity_default"]),
        official_basis=bool(payload["official_basis"]),
        trigger_signals=[str(item) for item in payload.get("trigger_signals", [])],
        exceptions=[str(item) for item in payload.get("exceptions", [])],
        metadata=dict(payload.get("metadata", {})),
        status=str(payload["status"]),
        source_variant_ids=[str(item) for item in payload.get("source_variant_ids", [])],
        conflicts_with=[str(item) for item in payload.get("conflicts_with", [])],
        slot_key=slot_key,
        slot_display_name=slot_display_name,
    )


def _pack_from_payload(payload: dict[str, object]) -> RuntimePack:
    slots: list[RuntimeSlot] = []
    for slot_payload in payload.get("slots", []):
        slot_key = str(slot_payload["slot_key"])
        slot_display_name = str(slot_payload["display_name"])
        rules = [
            _rule_from_payload(rule_payload, slot_key, slot_display_name)
            for rule_payload in slot_payload.get("rules", [])
        ]
        slots.append(
            RuntimeSlot(
                slot_key=slot_key,
                display_name=slot_display_name,
                slot_order=int(slot_payload["slot_order"]),
                angle_keys=[str(item) for item in slot_payload.get("angle_keys", [])],
                rules=rules,
            )
        )
    return RuntimePack(
        pack_key=str(payload["pack_key"]),
        pack_id=str(payload["pack_id"]),
        display_name=str(payload["display_name"]),
        description=str(payload["description"]),
        consumer=str(payload["consumer"]),
        category=str(payload["category"]),
        slots=slots,
    )


def load_reviewer_runtime_bundle(repo_root: Path) -> ReviewerRuntimeBundle:
    """Load the fixed reviewer runtime bundle from the rulelib outputs."""
    repo_root = locate_repo_root(repo_root)
    runtime_root = repo_root / "rulelib" / "40_runtime" / "reviewer"
    reviewer_pack = _pack_from_payload(
        _read_json(runtime_root / "scalpels" / "scalpel_13_default.json")
    )
    support_pack = _pack_from_payload(
        _read_json(runtime_root / "support" / "reviewer_support_default.json")
    )
    policy_pack = _pack_from_payload(
        _read_json(runtime_root / "policy" / "reviewer_policy_default.json")
    )
    return ReviewerRuntimeBundle(
        reviewer_pack=reviewer_pack,
        support_pack=support_pack,
        policy_pack=policy_pack,
    )


def tokenize(text: str) -> set[str]:
    return {
        token.lower()
        for token in TOKEN_RE.findall(text)
        if len(token) > 2 and token.lower() not in {"the", "and", "with", "from", "that", "this"}
    }


def _severity_weight(severity: str) -> float:
    return {"high": 3.0, "medium": 2.0, "low": 1.0}.get(severity, 0.5)


def _confidence_weight(confidence: str) -> float:
    return {"hard": 2.0, "soft": 1.2, "taste": 0.6}.get(confidence, 0.3)


def score_rule(rule: RuntimeRule, query_terms: set[str], *, extra_terms: Iterable[str] = ()) -> RetrievedRule:
    """Score a runtime rule against a slot-local query context."""
    metadata_terms = tokenize(
        " ".join(
            str(value)
            for key, value in rule.metadata.items()
            if key in {"topic_key", "source_layers_present", "relation_type"}
        )
    )
    rule_terms = tokenize(
        "\n".join(
            [
                rule.title,
                rule.canonical_statement,
                " ".join(rule.exceptions),
                " ".join(rule.secondary_review_angles),
                rule.target_scope,
                rule.primary_domain_scope,
            ]
        )
    )
    signal_terms = {str(item).lower() for item in rule.trigger_signals}
    overlap = sorted((rule_terms | signal_terms).intersection(query_terms))
    score = 0.0
    score += _severity_weight(rule.severity_default)
    score += _confidence_weight(rule.confidence_class)
    score += 2.0 if rule.official_basis else 0.0
    score += min(4.0, 0.6 * len(overlap))
    score += min(1.2, 0.3 * len(metadata_terms.intersection(query_terms)))
    if rule.primary_source_layer == "official":
        score += 1.0
    if rule.primary_source_layer == "official_supplement":
        score += 0.5
    if rule.action_intent in {"avoid", "require"}:
        score += 0.5
    if rule.target_scope.lower() in query_terms:
        score += 0.4
    for term in extra_terms:
        lowered = term.lower()
        if lowered and (lowered in rule.canonical_statement.lower() or lowered in rule.title.lower()):
            score += 0.4
            overlap.append(lowered)
    return RetrievedRule(rule=rule, score=score, overlap_terms=sorted(set(overlap)))


def retrieve_slot_rules(
    slot: RuntimeSlot,
    query_text: str,
    *,
    top_k: int,
    extra_terms: Iterable[str] = (),
) -> list[RetrievedRule]:
    """Retrieve top-ranked runtime rules for a specific reviewer slot."""
    query_terms = tokenize(query_text)
    ranked = [score_rule(rule, query_terms, extra_terms=extra_terms) for rule in slot.rules]
    ranked.sort(
        key=lambda item: (
            -item.score,
            item.rule.severity_default,
            item.rule.title.lower(),
            item.rule.rule_id,
        )
    )
    return ranked[:top_k]


def retrieve_policy_rules(
    bundle: ReviewerRuntimeBundle,
    query_text: str,
    *,
    top_k: int,
) -> list[RetrievedRule]:
    """Retrieve top-ranked policy rules for a reviewer pass."""
    query_terms = tokenize(query_text)
    ranked = [score_rule(rule, query_terms) for rule in bundle.policy_rules]
    ranked.sort(key=lambda item: (-item.score, item.rule.title.lower(), item.rule.rule_id))
    return ranked[:top_k]


def retrieve_support_rules(
    bundle: ReviewerRuntimeBundle,
    query_text: str,
    *,
    top_k: int,
) -> list[RetrievedRule]:
    """Retrieve top-ranked support rules for a reviewer pass."""
    query_terms = tokenize(query_text)
    ranked = [score_rule(rule, query_terms) for rule in bundle.support_rules]
    ranked.sort(key=lambda item: (-item.score, item.rule.title.lower(), item.rule.rule_id))
    return ranked[:top_k]
