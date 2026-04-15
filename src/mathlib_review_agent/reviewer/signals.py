"""Signal extraction and slot routing for reviewer cases."""

from __future__ import annotations

import re
from collections import Counter

from .diff_parser import detect_added_declarations
from .models import PRReviewCase, ReviewSignals, RouteDecision


SLOT_KEYS = [
    "surface_style",
    "naming",
    "documentation",
    "file_import_namespace_home",
    "proof_work",
    "simp_rewrite_normal_form",
    "generalization_hypothesis_strength",
    "typeclass_instance_design",
    "existing_api_reuse_search",
    "public_api_shape",
    "abstraction_ownership_source_core_bridge",
    "performance_transparency",
    "compat_meta",
]

KEYWORDS = [
    "simp",
    "rw",
    "erw",
    "change",
    "rfl",
    "instance",
    "class",
    "theorem",
    "lemma",
    "def",
    "abbrev",
    "namespace",
    "_root_",
    "import",
    "#align",
    "deprecated",
    "coee",
    "coe",
    "notation",
    "reducible",
    "irreducible",
    "opaque",
]

DECL_PROOF_RE = re.compile(r"\b(by|match|cases|induction|obtain|have|let|calc)\b")


def _count_keywords(text: str) -> Counter[str]:
    lowered = text.lower()
    counts: Counter[str] = Counter()
    for keyword in KEYWORDS:
        counts[keyword] = lowered.count(keyword.lower())
    return counts


def extract_review_signals(case: PRReviewCase) -> ReviewSignals:
    """Extract reviewer signals from a PR case."""
    declaration_changes = detect_added_declarations(case.diff_files)
    added_imports: list[str] = []
    removed_imports: list[str] = []
    file_paths: list[str] = []
    file_metrics: dict[str, dict[str, int]] = {}
    keyword_counter: Counter[str] = Counter()
    porting_markers: list[str] = []

    for diff_file in case.diff_files:
        file_paths.append(diff_file.path)
        added_text = diff_file.added_text()
        deleted_text = diff_file.deleted_text()
        keyword_counter.update(_count_keywords(added_text))
        if "#align" in added_text:
            porting_markers.append(diff_file.path)
        for line in diff_file.all_added_lines():
            stripped = line.text.strip()
            if stripped.startswith("import "):
                added_imports.append(stripped.split(" ", 1)[1])
            if "porting note:" in stripped.lower():
                porting_markers.append(stripped)
        for line in diff_file.all_deleted_lines():
            stripped = line.text.strip()
            if stripped.startswith("import "):
                removed_imports.append(stripped.split(" ", 1)[1])
        file_metrics[diff_file.path] = {
            "additions": diff_file.additions,
            "deletions": diff_file.deletions,
            "hunks": len(diff_file.hunks),
            "declaration_changes": sum(1 for item in declaration_changes if item.file_path == diff_file.path),
            "long_added_lines": sum(1 for line in diff_file.all_added_lines() if len(line.text) > 100),
            "proof_markers": len(DECL_PROOF_RE.findall(added_text)),
            "instance_lines": sum(1 for line in diff_file.all_added_lines() if "instance" in line.text),
        }

    return ReviewSignals(
        declaration_changes=declaration_changes,
        added_imports=sorted(set(added_imports)),
        removed_imports=sorted(set(removed_imports)),
        file_paths=file_paths,
        keywords=dict(keyword_counter),
        file_metrics=file_metrics,
        porting_markers=porting_markers,
    )


def route_slots(case: PRReviewCase, signals: ReviewSignals) -> list[RouteDecision]:
    """Route the 13 reviewer slots into skim/deep passes."""
    title_body = f"{case.title}\n{case.body}".lower()
    declarations = signals.declaration_changes
    has_public_decl = bool(declarations)
    has_import_change = bool(signals.added_imports or signals.removed_imports)
    keyword_counts = signals.keywords

    decisions: dict[str, RouteDecision] = {
        slot_key: RouteDecision(slot_key=slot_key, skim=True, deep=False, score=1, reasons=["always-on skim"])
        for slot_key in SLOT_KEYS
    }

    def deepen(slot_key: str, reason: str, score_delta: int = 2) -> None:
        decision = decisions[slot_key]
        decision.deep = True
        decision.score += score_delta
        if reason not in decision.reasons:
            decision.reasons.append(reason)

    def note(slot_key: str, reason: str, score_delta: int = 1) -> None:
        decision = decisions[slot_key]
        decision.score += score_delta
        if reason not in decision.reasons:
            decision.reasons.append(reason)

    for always_on in ("surface_style", "documentation", "proof_work", "compat_meta"):
        note(always_on, "default skim slot")

    if has_public_decl:
        for slot_key in (
            "naming",
            "documentation",
            "existing_api_reuse_search",
            "public_api_shape",
        ):
            deepen(slot_key, "new or changed declaration headers")

    if any(change.kind in {"theorem", "lemma"} for change in declarations):
        deepen("generalization_hypothesis_strength", "theorem or lemma statement changes")
        deepen("proof_work", "proof-bearing declarations changed")

    if any(change.kind in {"instance", "class", "structure"} for change in declarations) or keyword_counts.get("instance", 0) > 0:
        deepen("typeclass_instance_design", "instance or class related changes")
        note("performance_transparency", "instance/class changes may affect inference cost")

    if has_import_change or keyword_counts.get("namespace", 0) > 0 or keyword_counts.get("_root_", 0) > 0:
        deepen("file_import_namespace_home", "import or namespace level changes")

    if keyword_counts.get("simp", 0) or keyword_counts.get("rw", 0) or keyword_counts.get("erw", 0) or keyword_counts.get("change", 0):
        deepen("simp_rewrite_normal_form", "rewrite or simp markers found")

    if keyword_counts.get("theorem", 0) or keyword_counts.get("lemma", 0) or any(
        metrics["proof_markers"] > 0 for metrics in signals.file_metrics.values()
    ):
        deepen("proof_work", "proof structure changes")

    if "port" in title_body or "mathlib-port" in [label.lower() for label in case.labels] or signals.porting_markers:
        deepen("compat_meta", "porting or alignment markers found")

    if any(change.kind in {"def", "abbrev"} for change in declarations):
        note("performance_transparency", "new definitions or abbreviations added")
        deepen("existing_api_reuse_search", "new definitions may overlap with existing API")

    if "wrapper" in title_body or "bridge" in title_body or "abstraction" in title_body:
        deepen("abstraction_ownership_source_core_bridge", "explicit abstraction-related PR metadata")

    if "reducible" in title_body or keyword_counts.get("reducible", 0) or keyword_counts.get("irreducible", 0):
        deepen("performance_transparency", "reducibility/transparency markers found")

    return sorted(decisions.values(), key=lambda item: (-int(item.deep), -item.score, item.slot_key))
