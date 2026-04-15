"""Build the initial Mathlib rule library from the six direct sources."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path
from typing import Iterable

from .bootstrap import bootstrap_rulelib_with_options
from .manifests import (
    PACK_TEMPLATES,
    REVIEW_ANGLES,
    SOURCE_DOCUMENTS,
)


REPO_ROOT_SENTINEL = "pyproject.toml"

LAYER_PRIORITY = {
    "official": 0,
    "official_supplement": 1,
    "mined": 2,
    "curated": 3,
    "workflow": 4,
    "policy": 5,
}

ANGLE_KEYS = {item["angle_key"] for item in REVIEW_ANGLES}
SOURCE_BY_KEY = {item["source_key"]: item for item in SOURCE_DOCUMENTS}


@dataclass
class SourceAtom:
    source_key: str
    source_path: str
    title: str
    raw_text: str
    object_kind: str
    source_layer: str
    primary_review_angle: str
    action_intent: str
    target_scope: str
    primary_domain_scope: str
    start_line: int | None = None
    end_line: int | None = None
    metadata: dict[str, object] = field(default_factory=dict)
    atom_id: str | None = None


@dataclass
class MergeCluster:
    cluster_id: str
    object_kind: str
    primary_review_angle: str
    title: str
    summary: str
    member_atom_ids: list[str]
    relation_type: str


@dataclass
class CanonicalRule:
    rule_id: str
    cluster_id: str
    title: str
    canonical_statement: str
    object_kind: str
    primary_review_angle: str
    primary_source_layer: str
    action_intent: str
    target_scope: str
    primary_domain_scope: str
    execution_class: str
    confidence_class: str
    severity_default: str
    official_basis: int
    trigger_signals: list[str]
    exceptions: list[str]
    metadata: dict[str, object]
    status: str
    source_variant_ids: list[str]
    secondary_angles: list[str]
    conflicts_with: list[str]


def _repo_root_from_input(repo_root: Path) -> Path:
    repo_root = repo_root.resolve()
    if not (repo_root / REPO_ROOT_SENTINEL).exists():
        raise FileNotFoundError(f"{repo_root} does not look like a mathlib-review-agent repo root")
    return repo_root


def _normalize_text(text: str) -> str:
    text = text.replace("\u2014", "-").replace("\u2013", "-")
    text = text.replace("`", "")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def _slugify(text: str) -> str:
    text = _normalize_text(text).lower()
    text = re.sub(r"[^a-z0-9]+", "_", text).strip("_")
    return text[:80] or "item"


def _stable_hash(parts: Iterable[str]) -> str:
    h = hashlib.sha1()
    for part in parts:
        h.update(part.encode("utf-8"))
        h.update(b"\0")
    return h.hexdigest()[:12]


def _strip_code_fences(text: str) -> str:
    lines = text.splitlines()
    out: list[str] = []
    in_fence = False
    for line in lines:
        if line.strip().startswith("```"):
            in_fence = not in_fence
            continue
        if not in_fence:
            out.append(line)
    return "\n".join(out)


def _extract_markdown_sections(
    path: Path,
    *,
    include_h2: bool = True,
    include_h3: bool = True,
    min_heading_level: int = 2,
) -> list[tuple[str, str, int, int, list[str]]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    sections: list[tuple[str, str, int, int, list[str]]] = []
    current_heading: str | None = None
    current_level: int | None = None
    current_start: int | None = None
    current_lines: list[str] = []
    heading_stack: list[str] = []

    def flush(end_line: int) -> None:
        nonlocal current_heading, current_level, current_start, current_lines
        if current_heading is None or current_start is None:
            return
        text = _strip_code_fences("\n".join(current_lines)).strip()
        if text:
            sections.append(
                (
                    current_heading,
                    text,
                    current_start,
                    end_line,
                    heading_stack.copy(),
                )
            )
        current_heading = None
        current_level = None
        current_start = None
        current_lines = []

    heading_pattern = re.compile(r"^(#{2,4})\s+(.*)$")
    for idx, line in enumerate(lines, start=1):
        match = heading_pattern.match(line)
        if match:
            hashes, heading_text = match.groups()
            level = len(hashes)
            allowed = (
                (level == 2 and include_h2)
                or (level == 3 and include_h3)
                or (level > 3 and level >= min_heading_level)
            )
            if allowed:
                flush(idx - 1)
                if level - 1 <= len(heading_stack):
                    heading_stack[:] = heading_stack[: level - 2]
                heading_stack.append(heading_text.strip())
                current_heading = heading_text.strip()
                current_level = level
                current_start = idx
                current_lines = []
                continue
        if current_heading is not None:
            current_lines.append(line)

    flush(len(lines))
    return sections


def _extract_bold_rules(text: str) -> list[tuple[str, str]]:
    rules: list[tuple[str, str]] = []
    lines = text.splitlines()
    current_title: str | None = None
    current_buffer: list[str] = []

    def flush() -> None:
        nonlocal current_title, current_buffer
        if current_title:
            body = "\n".join(current_buffer).strip()
            rules.append((current_title, body))
        current_title = None
        current_buffer = []

    bold_pattern = re.compile(r"^\*\*(.+?)\*\*(.*)$")
    for line in lines:
        stripped = line.strip()
        match = bold_pattern.match(stripped)
        if match:
            flush()
            title = _normalize_text(match.group(1))
            suffix = match.group(2).strip(" :")
            current_title = title
            if suffix:
                current_buffer.append(suffix)
            continue
        if current_title is not None:
            if stripped.startswith("### ") or stripped.startswith("## "):
                flush()
                continue
            current_buffer.append(line)
    flush()
    return [(title, body) for title, body in rules if title]


def _infer_domain_scope(text: str) -> str:
    lowered = text.lower()
    checks = [
        ("category theory", "category_theory"),
        ("measure", "measure_theory"),
        ("probability", "probability"),
        ("topolog", "topology"),
        ("analysis", "analysis"),
        ("algebra", "algebra"),
        ("order", "order"),
        ("meta", "metaprogramming"),
        ("porting", "porting"),
        ("automation", "automation"),
    ]
    for needle, scope in checks:
        if needle in lowered:
            return scope
    return "general"


def _infer_action_intent(text: str) -> str:
    lowered = _normalize_text(text).lower()
    if lowered.startswith(("do not", "don't", "avoid", "never", "keep new declarations out")):
        return "avoid"
    if lowered.startswith(("use ", "put ", "state ", "name ", "declare ", "make ", "add ", "prefer ", "keep ")):
        if lowered.startswith("prefer "):
            return "prefer"
        if lowered.startswith("keep ") and "separate" in lowered:
            return "separate"
        return "require" if lowered.startswith(("put ", "state ", "declare ", "make ")) else "prefer"
    if "search before prove" in lowered or "search for existing" in lowered:
        return "search_before"
    if "preserve" in lowered or "must remain" in lowered or "semantics preserved" in lowered:
        return "preserve"
    if "when " in lowered or "only if" in lowered:
        return "use_when"
    if "verify" in lowered or "check " in lowered or "validate" in lowered:
        return "validate"
    return "prefer"


def _infer_target_scope(text: str, angle: str) -> str:
    lowered = text.lower()
    if angle == "file_import_namespace_home":
        if "import" in lowered:
            return "import_block"
        if "namespace" in lowered or "_root_" in lowered:
            return "namespace_block"
        return "file"
    if angle == "documentation":
        if "module docstring" in lowered or "header" in lowered:
            return "file"
        return "declaration_header"
    if angle in {"proof_structure", "tactic_choice", "simp_rewrite_normal_form"}:
        return "proof_block"
    if angle == "typeclass_instance_design":
        return "instance_decl"
    if angle in {"public_api_shape", "abstraction_ownership_source_core_bridge"}:
        return "public_api_surface"
    if angle == "meta_automation_pr_hygiene" and ("pr " in lowered or "pull request" in lowered):
        return "pr_level"
    if angle == "surface_style":
        if "import" in lowered:
            return "import_block"
        return "file"
    return "declaration_header"


def _infer_primary_angle(text: str, fallback: str | None = None) -> str:
    lowered = text.lower()
    rules = [
        (("source-facing", "core/canonical", "bridge/view", "owner abstraction", "packaging", "recursive"), "abstraction_ownership_source_core_bridge"),
        (("canonical home", "#find_home", "specific namespace", "imports", "transitive import", "_root_"), "file_import_namespace_home"),
        (("docstring", "references", "notation", "copyright header", "module docstring", "documentation"), "documentation"),
        (("snake_case", "uppercamelcase", "lowercamelcase", "naming", "token order", "protected"), "naming"),
        (("simp only", "simp?", "rewrite", "normal form", "erw", "unfold", "rw "), "simp_rewrite_normal_form"),
        (("typeclass", "instance", "inferinstance", "priority", "funlike"), "typeclass_instance_design"),
        (("weakest assumptions", "generalize", "generalization", "hypotheses", "hypothesis"), "generalization_hypothesis_strength"),
        (("search before prove", "existing api", "loogle", "search strategy", "reproving", "reuse existing"), "existing_api_reuse_search"),
        (("public api", "_apply", "_iff", "companion lemmas", "coercion", "notation"), "public_api_shape"),
        (("performance", "profiling", "transparency", "abbrev", "reducible"), "performance_transparency"),
        (("deprecated", "deprecation", "#align", "porting", "compatibility"), "deprecation_porting_compatibility"),
        (("proof structure", "helper lemmas", "suffices", "obtain", "cases", "induction", "have "), "proof_structure"),
        (("omega", "linarith", "ring", "tactic", "refine", "apply", "exact", "rfl"), "tactic_choice"),
        (("pr hygiene", "review hygiene", "meta code", "automation", "mechanical cleanup"), "meta_automation_pr_hygiene"),
        (("line length", "whitespace", "calc", "by ", "fun ", "<|", "$"), "surface_style"),
    ]
    for needles, angle in rules:
        if any(needle in lowered for needle in needles):
            return angle
    return fallback or "public_api_shape"


def _infer_execution_class(angle: str, text: str, object_kind: str) -> str:
    if object_kind == "support_rule":
        return "support_only"
    if object_kind == "policy_rule":
        return "policy_only"

    lowered = text.lower()
    if angle == "surface_style":
        return "safe_fix"
    if angle == "documentation":
        if any(token in lowered for token in ("docstring", "header", "period", "module docstring", "references")):
            return "safe_fix"
        return "guarded_fix"
    if angle == "file_import_namespace_home":
        if "import" in lowered:
            return "safe_fix"
        return "manual_only"
    if angle == "naming":
        return "guarded_fix"
    if angle == "deprecation_porting_compatibility":
        if "deprecated" in lowered or "alias" in lowered or "rename" in lowered:
            return "guarded_fix"
        return "manual_only"
    if angle in {
        "proof_structure",
        "tactic_choice",
        "simp_rewrite_normal_form",
        "generalization_hypothesis_strength",
        "typeclass_instance_design",
        "existing_api_reuse_search",
        "public_api_shape",
        "abstraction_ownership_source_core_bridge",
    }:
        return "manual_only"
    if angle in {"performance_transparency", "meta_automation_pr_hygiene"}:
        return "reviewer_only"
    return "reviewer_only"


def _infer_severity(angle: str, action_intent: str, layer: str) -> str:
    if layer == "official" and angle in {"surface_style", "documentation", "file_import_namespace_home"}:
        return "high"
    if angle in {
        "generalization_hypothesis_strength",
        "typeclass_instance_design",
        "public_api_shape",
        "abstraction_ownership_source_core_bridge",
    }:
        return "high"
    if action_intent in {"avoid", "require", "preserve"}:
        return "medium"
    return "low"


def _infer_confidence(layer: str, metadata: dict[str, object], object_kind: str) -> str:
    if object_kind == "policy_rule":
        return "hard"
    if object_kind == "support_rule":
        return "soft"
    if layer in {"official", "official_supplement"}:
        return "hard"
    if layer == "curated":
        return "soft" if metadata.get("section_kind") == "official" else "taste"
    if layer == "mined":
        freq = int(metadata.get("frequency_total", 0) or 0)
        if freq >= 300:
            return "soft"
        if freq >= 100:
            return "soft"
        return "taste"
    return "taste"


def _topic_key(text: str, angle: str) -> str:
    lowered = text.lower()
    explicit_topics = [
        (("line length", "100 character"), "line_length"),
        (("module docstring",), "module_docstring"),
        (("copyright header",), "copyright_header"),
        (("snake_case", "uppercamelcase", "lowercamelcase"), "case_conventions"),
        (("calc", "calculation proofs"), "calc_blocks"),
        (("by on its own line", "by placement", "by at end"), "by_placement"),
        (("weakest assumptions",), "weakest_assumptions"),
        (("weakest sufficient typeclass",), "weakest_typeclass"),
        (("canonical home", "#find_home"), "canonical_home"),
        (("reuse existing", "existing theorem", "search before prove"), "reuse_existing_api"),
        (("simp only",), "simp_only"),
        (("helper lemmas",), "helper_lemmas"),
        (("public api", "companion lemmas", "_apply", "_iff"), "public_api_companions"),
        (("owner abstraction", "source-facing", "bridge/view"), "source_core_bridge"),
        (("recursive", "packaging", "wrapper"), "recursive_vs_packaging"),
        (("deprecated", "deprecation"), "deprecation"),
        (("import", "transitive imports"), "imports"),
        (("protected",), "protected_names"),
        (("docstring",), "docstrings"),
        (("rfl",), "rfl_usage"),
    ]
    for needles, key in explicit_topics:
        if any(needle in lowered for needle in needles):
            return f"{angle}:{key}"
    titleish = lowered.split("\n", 1)[0]
    titleish = re.sub(r"[^a-z0-9]+", "_", titleish).strip("_")
    titleish = "_".join(titleish.split("_")[:8])
    return f"{angle}:{titleish or 'misc'}"


def _clean_paragraphs(text: str) -> list[str]:
    text = _strip_code_fences(text)
    chunks = re.split(r"\n\s*\n", text)
    out: list[str] = []
    for chunk in chunks:
        cleaned = "\n".join(
            line for line in chunk.splitlines() if not line.strip().startswith(("```",))
        ).strip()
        if cleaned:
            out.append(cleaned)
    return out


def ingest_conventions() -> list[SourceAtom]:
    source = SOURCE_BY_KEY["mathlib_conventions"]
    path = Path(source["path"]) / "conventions.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    category_map = {
        "proof style": "proof_structure",
        "simp usage": "simp_rewrite_normal_form",
        "tactic usage": "tactic_choice",
        "code style": "surface_style",
        "naming": "naming",
        "documentation": "documentation",
        "module structure": "file_import_namespace_home",
        "generalization": "generalization_hypothesis_strength",
        "typeclass design": "typeclass_instance_design",
        "api design": "public_api_shape",
        "existing api": "existing_api_reuse_search",
        "file organization": "file_import_namespace_home",
        "performance": "performance_transparency",
        "other": "public_api_shape",
    }
    atoms: list[SourceAtom] = []
    for item in data:
        title = item["title"].strip()
        body = item["body"].strip()
        raw_text = f"{title}\n\n{body}"
        angle = _infer_primary_angle(raw_text, category_map.get(item["category"], "public_api_shape"))
        metadata = {
            "source_type": "convention_json",
            "convention_id": item["id"],
            "category": item["category"],
            "doc_status": item["doc_status"],
            "source": item["source"],
            "frequency_total": item["frequency_total"],
            "frequency_pr_reviews": item["frequency_pr_reviews"],
            "frequency_mathlib4": item["frequency_mathlib4"],
        }
        atoms.append(
            SourceAtom(
                source_key="mathlib_conventions",
                source_path=str(path),
                title=title,
                raw_text=raw_text,
                object_kind="review_rule",
                source_layer="mined",
                primary_review_angle=angle,
                action_intent=_infer_action_intent(title),
                target_scope=_infer_target_scope(raw_text, angle),
                primary_domain_scope=_infer_domain_scope(raw_text),
                metadata=metadata,
            )
        )
    return atoms


def ingest_taste() -> list[SourceAtom]:
    source = SOURCE_BY_KEY["mathlib_taste"]
    root = Path(source["path"])
    files: list[Path] = [root / "SKILL.md"]
    files.extend(sorted((root / "09-official").glob("*.md")))
    for prefix in ("01-naming", "02-proofs", "03-generalization", "04-api-design", "05-documentation", "06-deprecation-and-notes", "07-common-patterns", "08-pr-process"):
        files.extend(sorted((root / prefix).glob("*.md")))

    atoms: list[SourceAtom] = []
    section_angle_map = {
        "naming": "naming",
        "proof": "proof_structure",
        "generalization": "generalization_hypothesis_strength",
        "api": "public_api_shape",
        "documentation": "documentation",
        "deprecation": "deprecation_porting_compatibility",
        "common pattern": "public_api_shape",
        "pr": "meta_automation_pr_hygiene",
        "review": "meta_automation_pr_hygiene",
        "official": "surface_style",
    }
    for path in files:
        rel = path.relative_to(root)
        sections = _extract_markdown_sections(path, include_h2=True, include_h3=True)
        for heading, text, start_line, end_line, heading_path in sections:
            bold_rules = _extract_bold_rules(text)
            if bold_rules:
                for idx, (title, body) in enumerate(bold_rules, start=1):
                    raw_text = f"{title}\n\n{body}".strip()
                    heading_blob = " ".join(heading_path).lower()
                    fallback = "public_api_shape"
                    for needle, angle in section_angle_map.items():
                        if needle in heading_blob or needle in str(rel).lower():
                            fallback = angle
                            break
                    angle = _infer_primary_angle(raw_text, fallback)
                    section_kind = "official" if "official" in heading_blob or "official" in str(rel).lower() else "empirical"
                    layer = "official" if rel.parts[:1] == ("09-official",) else "curated"
                    atoms.append(
                        SourceAtom(
                            source_key="mathlib_taste",
                            source_path=str(path),
                            title=title,
                            raw_text=raw_text,
                            object_kind="review_rule",
                            source_layer=layer,
                            primary_review_angle=angle,
                            action_intent=_infer_action_intent(title),
                            target_scope=_infer_target_scope(raw_text, angle),
                            primary_domain_scope=_infer_domain_scope(raw_text),
                            start_line=start_line,
                            end_line=end_line,
                            metadata={
                                "relative_path": str(rel),
                                "section_heading": heading,
                                "heading_path": heading_path,
                                "section_kind": section_kind,
                                "rule_index_in_section": idx,
                            },
                        )
                    )
            else:
                # Fallback: create one section-level atom for official markdown files and key process docs.
                if rel.parts[:1] == ("09-official",) or rel.name in {"review-hygiene.md"}:
                    cleaned = _clean_paragraphs(text)
                    if not cleaned:
                        continue
                    title = heading
                    raw_text = f"{heading}\n\n{cleaned[0]}"
                    angle = _infer_primary_angle(raw_text, "documentation" if "doc" in heading.lower() else "surface_style")
                    atoms.append(
                        SourceAtom(
                            source_key="mathlib_taste",
                            source_path=str(path),
                            title=title,
                            raw_text=raw_text,
                            object_kind="review_rule",
                            source_layer="official" if rel.parts[:1] == ("09-official",) else "curated",
                            primary_review_angle=angle,
                            action_intent=_infer_action_intent(raw_text),
                            target_scope=_infer_target_scope(raw_text, angle),
                            primary_domain_scope=_infer_domain_scope(raw_text),
                            start_line=start_line,
                            end_line=end_line,
                            metadata={
                                "relative_path": str(rel),
                                "section_heading": heading,
                                "heading_path": heading_path,
                                "section_kind": "official" if rel.parts[:1] == ("09-official",) else "empirical",
                            },
                        )
                    )
    return atoms


def ingest_mathlib_style_quickref() -> list[SourceAtom]:
    source = SOURCE_BY_KEY["mathlib_style_quickref"]
    path = Path(source["path"])
    sections = _extract_markdown_sections(path, include_h2=True, include_h3=True)
    atoms: list[SourceAtom] = []
    for heading, text, start_line, end_line, heading_path in sections:
        cleaned = _clean_paragraphs(text)
        if not cleaned:
            continue
        raw_text = f"{heading}\n\n" + "\n\n".join(cleaned[:2])
        angle = _infer_primary_angle(raw_text, "surface_style")
        atoms.append(
            SourceAtom(
                source_key="mathlib_style_quickref",
                source_path=str(path),
                title=heading,
                raw_text=raw_text,
                object_kind="review_rule",
                source_layer="official_supplement",
                primary_review_angle=angle,
                action_intent=_infer_action_intent(raw_text),
                target_scope=_infer_target_scope(raw_text, angle),
                primary_domain_scope=_infer_domain_scope(raw_text),
                start_line=start_line,
                end_line=end_line,
                metadata={"heading_path": heading_path, "section_heading": heading},
            )
        )
    return atoms


def ingest_mathlib_guide() -> list[SourceAtom]:
    source = SOURCE_BY_KEY["mathlib_guide"]
    path = Path(source["path"])
    sections = _extract_markdown_sections(path, include_h2=True, include_h3=True)
    atoms: list[SourceAtom] = []
    for heading, text, start_line, end_line, heading_path in sections:
        cleaned = _clean_paragraphs(text)
        if not cleaned:
            continue
        raw_text = f"{heading}\n\n" + "\n\n".join(cleaned[:2])
        angle = _infer_primary_angle(raw_text, "existing_api_reuse_search")
        atoms.append(
            SourceAtom(
                source_key="mathlib_guide",
                source_path=str(path),
                title=heading,
                raw_text=raw_text,
                object_kind="support_rule",
                source_layer="workflow",
                primary_review_angle=angle,
                action_intent=_infer_action_intent(raw_text),
                target_scope=_infer_target_scope(raw_text, angle),
                primary_domain_scope=_infer_domain_scope(raw_text),
                start_line=start_line,
                end_line=end_line,
                metadata={"heading_path": heading_path, "section_heading": heading},
            )
        )
    return atoms


def ingest_official_style() -> list[SourceAtom]:
    source = SOURCE_BY_KEY["mathlib_official_style"]
    path = Path(source["path"])
    sections = _extract_markdown_sections(path, include_h2=False, include_h3=True, min_heading_level=3)
    atoms: list[SourceAtom] = []
    for heading, text, start_line, end_line, heading_path in sections:
        cleaned = _clean_paragraphs(text)
        if not cleaned:
            continue
        raw_text = f"{heading}\n\n" + "\n\n".join(cleaned[:3])
        angle = _infer_primary_angle(raw_text)
        atoms.append(
            SourceAtom(
                source_key="mathlib_official_style",
                source_path=str(path),
                title=heading,
                raw_text=raw_text,
                object_kind="review_rule",
                source_layer="official",
                primary_review_angle=angle,
                action_intent=_infer_action_intent(raw_text),
                target_scope=_infer_target_scope(raw_text, angle),
                primary_domain_scope=_infer_domain_scope(raw_text),
                start_line=start_line,
                end_line=end_line,
                metadata={"heading_path": heading_path, "section_heading": heading},
            )
        )
    return atoms


def ingest_agent_b_prompt() -> list[SourceAtom]:
    source = SOURCE_BY_KEY["agent_b_prompt"]
    path = Path(source["path"])
    lines = path.read_text(encoding="utf-8").splitlines()
    atoms: list[SourceAtom] = []
    heading = "General Policy"
    section_path = [heading]
    start_line = 1
    bullet_buffer: list[str] = []
    bullet_start: int | None = None

    def flush_bullet() -> None:
        nonlocal bullet_buffer, bullet_start
        if not bullet_buffer or bullet_start is None:
            bullet_buffer = []
            bullet_start = None
            return
        text = "\n".join(bullet_buffer).strip()
        title = _normalize_text(text.split("\n", 1)[0].lstrip("- ").strip())
        raw_text = f"{heading}\n\n{text}"
        angle = _infer_primary_angle(raw_text, "abstraction_ownership_source_core_bridge")
        atoms.append(
            SourceAtom(
                source_key="agent_b_prompt",
                source_path=str(path),
                title=title or heading,
                raw_text=raw_text,
                object_kind="policy_rule",
                source_layer="policy",
                primary_review_angle=angle,
                action_intent=_infer_action_intent(raw_text),
                target_scope=_infer_target_scope(raw_text, angle),
                primary_domain_scope=_infer_domain_scope(raw_text),
                start_line=bullet_start,
                end_line=bullet_start + len(bullet_buffer) - 1,
                metadata={"heading_path": section_path.copy(), "section_heading": heading},
            )
        )
        bullet_buffer = []
        bullet_start = None

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if stripped.startswith("## "):
            flush_bullet()
            heading = stripped[3:].strip()
            section_path = [heading]
            start_line = idx
            continue
        if stripped.startswith("- "):
            flush_bullet()
            bullet_buffer = [stripped]
            bullet_start = idx
            continue
        if bullet_buffer:
            if stripped:
                bullet_buffer.append(stripped)
            else:
                flush_bullet()
    flush_bullet()
    return atoms


def gather_all_atoms() -> list[SourceAtom]:
    atoms = []
    atoms.extend(ingest_official_style())
    atoms.extend(ingest_mathlib_style_quickref())
    atoms.extend(ingest_conventions())
    atoms.extend(ingest_taste())
    atoms.extend(ingest_mathlib_guide())
    atoms.extend(ingest_agent_b_prompt())

    seen_ids: dict[str, int] = {}
    for index, atom in enumerate(atoms, start=1):
        base_id = "SA-" + _stable_hash(
            [
                atom.source_key,
                atom.source_path,
                atom.title,
                atom.raw_text[:400],
            ]
        )
        seen_ids[base_id] = seen_ids.get(base_id, 0) + 1
        suffix = seen_ids[base_id]
        atom.atom_id = f"{base_id}-{suffix:03d}" if suffix > 1 else f"{base_id}-{index:06d}"
    return atoms


def _taste_source_files(root: Path) -> list[Path]:
    files: list[Path] = [root / "SKILL.md"]
    files.extend(sorted((root / "09-official").glob("*.md")))
    for prefix in (
        "01-naming",
        "02-proofs",
        "03-generalization",
        "04-api-design",
        "05-documentation",
        "06-deprecation-and-notes",
        "07-common-patterns",
        "08-pr-process",
    ):
        files.extend(sorted((root / prefix).glob("*.md")))
    return [file_path for file_path in files if file_path.exists()]


def _source_files_for_document(source_key: str, source_path: Path) -> list[Path]:
    if source_key == "mathlib_conventions":
        return [source_path / "conventions.json"]
    if source_key == "mathlib_taste":
        return _taste_source_files(source_path)
    return [source_path]


def _mirror_raw_sources(repo_root: Path) -> list[dict[str, object]]:
    rulelib_root = repo_root / "rulelib" / "10_sources" / "raw"
    manifest_rows: list[dict[str, object]] = []
    for source in SOURCE_DOCUMENTS:
        source_key = source["source_key"]
        source_layer = source["source_layer"]
        source_path = Path(source["path"])
        destination_root = rulelib_root / source_layer / source_key
        for file_path in _source_files_for_document(source_key, source_path):
            if not file_path.exists():
                raise FileNotFoundError(f"missing source file for {source_key}: {file_path}")
            relative_path = file_path.relative_to(source_path) if source_path.is_dir() else Path(file_path.name)
            destination_path = destination_root / relative_path
            destination_path.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(file_path, destination_path)
            manifest_rows.append(
                {
                    "source_key": source_key,
                    "source_layer": source_layer,
                    "source_path": str(file_path),
                    "relative_path": str(relative_path),
                    "mirrored_path": str(destination_path),
                    "bytes": file_path.stat().st_size,
                    "sha1": hashlib.sha1(file_path.read_bytes()).hexdigest(),
                }
            )
    manifest_rows.sort(key=lambda row: (row["source_layer"], row["source_key"], row["relative_path"]))
    return manifest_rows


def build_clusters(atoms: list[SourceAtom]) -> list[MergeCluster]:
    grouped: dict[str, list[SourceAtom]] = {}
    for atom in atoms:
        cluster_key = "|".join(
            [
                atom.object_kind,
                atom.primary_review_angle,
                _topic_key(atom.title + "\n" + atom.raw_text, atom.primary_review_angle),
            ]
        )
        grouped.setdefault(cluster_key, []).append(atom)

    clusters: list[MergeCluster] = []
    for cluster_key, members in sorted(grouped.items()):
        members = sorted(
            members,
            key=lambda atom: (
                LAYER_PRIORITY.get(atom.source_layer, 99),
                atom.title.lower(),
                atom.atom_id or "",
            ),
        )
        representative = members[0]
        relation_type = "singleton" if len(members) == 1 else "merged"
        summary = representative.raw_text.split("\n", 1)[0]
        cluster_id = "MC-" + _stable_hash([cluster_key, *(member.atom_id or "" for member in members)])
        clusters.append(
            MergeCluster(
                cluster_id=cluster_id,
                object_kind=representative.object_kind,
                primary_review_angle=representative.primary_review_angle,
                title=representative.title,
                summary=summary,
                member_atom_ids=[member.atom_id or "" for member in members],
                relation_type=relation_type,
            )
        )
    return clusters


def _choose_representative(members: list[SourceAtom]) -> SourceAtom:
    return sorted(
        members,
        key=lambda atom: (
            LAYER_PRIORITY.get(atom.source_layer, 99),
            len(_normalize_text(atom.raw_text)),
            atom.title.lower(),
        ),
    )[0]


def _collect_secondary_angles(members: list[SourceAtom], primary_angle: str) -> list[str]:
    seen: list[str] = []
    for member in members:
        angle = member.primary_review_angle
        if angle != primary_angle and angle not in seen:
            seen.append(angle)

    combined_text = "\n".join(f"{member.title}\n{member.raw_text}" for member in members).lower()
    secondary_hints = [
        (("source-facing", "core/canonical", "bridge/view", "owner abstraction", "packaging", "recursive"), "abstraction_ownership_source_core_bridge"),
        (("canonical home", "#find_home", "specific namespace", "imports", "transitive import", "_root_"), "file_import_namespace_home"),
        (("docstring", "references", "notation", "copyright header", "module docstring", "documentation"), "documentation"),
        (("snake_case", "uppercamelcase", "lowercamelcase", "naming", "token order", "protected"), "naming"),
        (("simp only", "simp?", "rewrite", "normal form", "erw", "unfold", "rw "), "simp_rewrite_normal_form"),
        (("typeclass", "instance", "inferinstance", "priority", "funlike"), "typeclass_instance_design"),
        (("weakest assumptions", "generalize", "generalization", "hypotheses", "hypothesis"), "generalization_hypothesis_strength"),
        (("search before prove", "existing api", "loogle", "search strategy", "reproving", "reuse existing"), "existing_api_reuse_search"),
        (("public api", "_apply", "_iff", "companion lemmas", "coercion", "notation"), "public_api_shape"),
        (("performance", "profiling", "transparency", "abbrev", "reducible"), "performance_transparency"),
        (("deprecated", "deprecation", "#align", "porting", "compatibility"), "deprecation_porting_compatibility"),
        (("proof structure", "helper lemmas", "suffices", "obtain", "cases", "induction", "have "), "proof_structure"),
        (("omega", "linarith", "ring", "tactic", "refine", "apply", "exact", "rfl"), "tactic_choice"),
        (("pr hygiene", "review hygiene", "meta code", "automation", "mechanical cleanup"), "meta_automation_pr_hygiene"),
        (("line length", "whitespace", "calc", "by ", "fun ", "<|", "$"), "surface_style"),
    ]
    for needles, angle in secondary_hints:
        if angle == primary_angle or angle in seen:
            continue
        if any(needle in combined_text for needle in needles):
            seen.append(angle)
        if len(seen) >= 3:
            return seen[:3]

    adjacency_hints = {
        "surface_style": ["documentation", "file_import_namespace_home"],
        "naming": ["public_api_shape", "documentation"],
        "documentation": ["naming", "public_api_shape"],
        "file_import_namespace_home": ["surface_style", "documentation"],
        "proof_structure": ["tactic_choice", "simp_rewrite_normal_form"],
        "tactic_choice": ["proof_structure", "simp_rewrite_normal_form"],
        "simp_rewrite_normal_form": ["tactic_choice", "proof_structure"],
        "generalization_hypothesis_strength": ["typeclass_instance_design", "public_api_shape"],
        "typeclass_instance_design": ["generalization_hypothesis_strength", "performance_transparency"],
        "existing_api_reuse_search": ["proof_structure", "public_api_shape"],
        "public_api_shape": ["abstraction_ownership_source_core_bridge", "naming", "documentation"],
        "abstraction_ownership_source_core_bridge": ["public_api_shape", "file_import_namespace_home"],
        "performance_transparency": ["typeclass_instance_design", "public_api_shape"],
        "deprecation_porting_compatibility": ["public_api_shape", "naming"],
        "meta_automation_pr_hygiene": ["existing_api_reuse_search", "deprecation_porting_compatibility"],
    }
    for angle in adjacency_hints.get(primary_angle, []):
        if angle != primary_angle and angle not in seen:
            seen.append(angle)
        if len(seen) >= 3:
            break
    return seen[:3]


def _canonical_statement(representative: SourceAtom, members: list[SourceAtom]) -> str:
    primary = _normalize_text(representative.raw_text)
    if len(members) == 1:
        return primary
    titles = [member.title for member in members if member.title != representative.title]
    if titles:
        variant_note = "; variants include: " + ", ".join(sorted({title for title in titles})[:4])
        if variant_note not in primary:
            combined = primary
            if not combined.endswith("."):
                combined += "."
            combined += variant_note
            return combined
    return primary


def build_canonical_rules(atoms: list[SourceAtom], clusters: list[MergeCluster]) -> list[CanonicalRule]:
    atom_by_id = {atom.atom_id: atom for atom in atoms}
    rules: list[CanonicalRule] = []
    for cluster in clusters:
        members = [atom_by_id[atom_id] for atom_id in cluster.member_atom_ids if atom_id in atom_by_id]
        representative = _choose_representative(members)
        primary_layer = min((member.source_layer for member in members), key=lambda item: LAYER_PRIORITY.get(item, 99))
        official_basis = int(any(member.source_layer in {"official", "official_supplement"} for member in members))
        combined_frequency = sum(int(member.metadata.get("frequency_total", 0) or 0) for member in members)
        confidence = _infer_confidence(primary_layer, representative.metadata, representative.object_kind)
        severity = _infer_severity(cluster.primary_review_angle, representative.action_intent, primary_layer)
        metadata = {
            "source_variant_count": len(members),
            "source_layers_present": sorted({member.source_layer for member in members}),
            "combined_frequency_total": combined_frequency,
            "relation_type": cluster.relation_type,
            "topic_key": _topic_key(representative.title + "\n" + representative.raw_text, cluster.primary_review_angle),
        }
        trigger_signals = [cluster.primary_review_angle, representative.target_scope]
        exceptions: list[str] = []
        if representative.primary_domain_scope != "general":
            exceptions.append(f"domain scoped: {representative.primary_domain_scope}")
        rule_id = "CR-" + _stable_hash([cluster.cluster_id, representative.title, representative.raw_text[:200]])
        rules.append(
            CanonicalRule(
                rule_id=rule_id,
                cluster_id=cluster.cluster_id,
                title=representative.title,
                canonical_statement=_canonical_statement(representative, members),
                object_kind=representative.object_kind,
                primary_review_angle=cluster.primary_review_angle,
                primary_source_layer=primary_layer,
                action_intent=representative.action_intent,
                target_scope=representative.target_scope,
                primary_domain_scope=representative.primary_domain_scope,
                execution_class=_infer_execution_class(
                    cluster.primary_review_angle,
                    representative.raw_text,
                    representative.object_kind,
                ),
                confidence_class=confidence,
                severity_default=severity,
                official_basis=official_basis,
                trigger_signals=trigger_signals,
                exceptions=exceptions,
                metadata=metadata,
                status="active",
                source_variant_ids=[member.atom_id or "" for member in members],
                secondary_angles=_collect_secondary_angles(members, cluster.primary_review_angle),
                conflicts_with=[],
            )
        )
    return rules


def derive_conflicts(rules: list[CanonicalRule]) -> None:
    by_angle: dict[str, list[CanonicalRule]] = {}
    for rule in rules:
        by_angle.setdefault(rule.primary_review_angle, []).append(rule)
    for angle_rules in by_angle.values():
        avoids = [rule for rule in angle_rules if rule.action_intent == "avoid"]
        prefers = [rule for rule in angle_rules if rule.action_intent in {"prefer", "require", "preserve", "use_when"}]
        for avoid_rule in avoids:
            avoid_topic = avoid_rule.metadata.get("topic_key")
            for other in prefers:
                if other.rule_id == avoid_rule.rule_id:
                    continue
                if other.metadata.get("topic_key") == avoid_topic:
                    if other.rule_id not in avoid_rule.conflicts_with:
                        avoid_rule.conflicts_with.append(other.rule_id)
                    if avoid_rule.rule_id not in other.conflicts_with:
                        other.conflicts_with.append(avoid_rule.rule_id)


def _connect(conn: sqlite3.Connection, repo_root: Path) -> sqlite3.Connection:
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


DERIVED_TABLES = [
    "runtime_pack_rules",
    "runtime_pack_slots",
    "runtime_packs",
    "rule_conflicts",
    "canonical_rule_variants",
    "canonical_rule_secondary_angles",
    "canonical_rules",
    "cluster_members",
    "merge_clusters",
    "source_atoms",
]


def _clear_derived_tables(conn: sqlite3.Connection) -> None:
    for table in DERIVED_TABLES:
        conn.execute(f"DELETE FROM {table}")


def _insert_source_atoms(conn: sqlite3.Connection, atoms: list[SourceAtom]) -> None:
    rows = [
        {
            "atom_id": atom.atom_id,
            "source_key": atom.source_key,
            "object_kind": atom.object_kind,
            "primary_review_angle": atom.primary_review_angle,
            "action_intent": atom.action_intent,
            "target_scope": atom.target_scope,
            "primary_domain_scope": atom.primary_domain_scope,
            "source_path": atom.source_path,
            "start_line": atom.start_line,
            "end_line": atom.end_line,
            "title": atom.title,
            "raw_text": atom.raw_text,
            "metadata_json": json.dumps(atom.metadata, ensure_ascii=True),
            "status": "active",
        }
        for atom in atoms
    ]
    conn.executemany(
        """
        INSERT INTO source_atoms (
            atom_id, source_key, object_kind, primary_review_angle, action_intent,
            target_scope, primary_domain_scope, source_path, start_line, end_line,
            title, raw_text, metadata_json, status
        ) VALUES (
            :atom_id, :source_key, :object_kind, :primary_review_angle, :action_intent,
            :target_scope, :primary_domain_scope, :source_path, :start_line, :end_line,
            :title, :raw_text, :metadata_json, :status
        )
        """,
        rows,
    )


def _insert_clusters(conn: sqlite3.Connection, clusters: list[MergeCluster], atom_lookup: dict[str, SourceAtom]) -> None:
    conn.executemany(
        """
        INSERT INTO merge_clusters (
            cluster_id, object_kind, primary_review_angle, title, summary, status
        ) VALUES (
            :cluster_id, :object_kind, :primary_review_angle, :title, :summary, 'active'
        )
        """,
        [
            {
                "cluster_id": cluster.cluster_id,
                "object_kind": cluster.object_kind,
                "primary_review_angle": cluster.primary_review_angle,
                "title": cluster.title,
                "summary": cluster.summary,
            }
            for cluster in clusters
        ],
    )
    conn.executemany(
        """
        INSERT INTO cluster_members (
            cluster_id, atom_id, relation_type, relation_note
        ) VALUES (
            :cluster_id, :atom_id, :relation_type, :relation_note
        )
        """,
        [
            {
                "cluster_id": cluster.cluster_id,
                "atom_id": atom_id,
                "relation_type": cluster.relation_type,
                "relation_note": atom_lookup[atom_id].source_layer,
            }
            for cluster in clusters
            for atom_id in cluster.member_atom_ids
        ],
    )


def _insert_canonical_rules(conn: sqlite3.Connection, rules: list[CanonicalRule]) -> None:
    conn.executemany(
        """
        INSERT INTO canonical_rules (
            rule_id, cluster_id, title, canonical_statement, object_kind,
            primary_review_angle, primary_source_layer, action_intent, target_scope,
            primary_domain_scope, execution_class, confidence_class, severity_default,
            official_basis, trigger_signals_json, exceptions_json, metadata_json, status
        ) VALUES (
            :rule_id, :cluster_id, :title, :canonical_statement, :object_kind,
            :primary_review_angle, :primary_source_layer, :action_intent, :target_scope,
            :primary_domain_scope, :execution_class, :confidence_class, :severity_default,
            :official_basis, :trigger_signals_json, :exceptions_json, :metadata_json, :status
        )
        """,
        [
            {
                "rule_id": rule.rule_id,
                "cluster_id": rule.cluster_id,
                "title": rule.title,
                "canonical_statement": rule.canonical_statement,
                "object_kind": rule.object_kind,
                "primary_review_angle": rule.primary_review_angle,
                "primary_source_layer": rule.primary_source_layer,
                "action_intent": rule.action_intent,
                "target_scope": rule.target_scope,
                "primary_domain_scope": rule.primary_domain_scope,
                "execution_class": rule.execution_class,
                "confidence_class": rule.confidence_class,
                "severity_default": rule.severity_default,
                "official_basis": rule.official_basis,
                "trigger_signals_json": json.dumps(rule.trigger_signals, ensure_ascii=True),
                "exceptions_json": json.dumps(rule.exceptions, ensure_ascii=True),
                "metadata_json": json.dumps(rule.metadata, ensure_ascii=True),
                "status": rule.status,
            }
            for rule in rules
        ],
    )
    conn.executemany(
        """
        INSERT INTO canonical_rule_secondary_angles (rule_id, angle_key)
        VALUES (:rule_id, :angle_key)
        """,
        [
            {"rule_id": rule.rule_id, "angle_key": angle}
            for rule in rules
            for angle in rule.secondary_angles
            if angle in ANGLE_KEYS
        ],
    )
    conn.executemany(
        """
        INSERT INTO canonical_rule_variants (rule_id, atom_id, citation_priority)
        VALUES (:rule_id, :atom_id, :citation_priority)
        """,
        [
            {"rule_id": rule.rule_id, "atom_id": atom_id, "citation_priority": idx + 1}
            for rule in rules
            for idx, atom_id in enumerate(rule.source_variant_ids)
        ],
    )
    conn.executemany(
        """
        INSERT OR IGNORE INTO rule_conflicts (rule_id, conflicts_with_rule_id, conflict_kind, note)
        VALUES (:rule_id, :conflicts_with_rule_id, :conflict_kind, :note)
        """,
        [
            {
                "rule_id": rule.rule_id,
                "conflicts_with_rule_id": conflict_rule_id,
                "conflict_kind": "heuristic_topic_tension",
                "note": "Generated by heuristic topic/action conflict detection.",
            }
            for rule in rules
            for conflict_rule_id in rule.conflicts_with
        ],
    )


def _rule_export_row(rule: CanonicalRule) -> dict[str, object]:
    return {
        "rule_id": rule.rule_id,
        "cluster_id": rule.cluster_id,
        "title": rule.title,
        "canonical_statement": rule.canonical_statement,
        "object_kind": rule.object_kind,
        "primary_review_angle": rule.primary_review_angle,
        "secondary_review_angles": rule.secondary_angles,
        "primary_source_layer": rule.primary_source_layer,
        "action_intent": rule.action_intent,
        "target_scope": rule.target_scope,
        "primary_domain_scope": rule.primary_domain_scope,
        "execution_class": rule.execution_class,
        "confidence_class": rule.confidence_class,
        "severity_default": rule.severity_default,
        "official_basis": bool(rule.official_basis),
        "trigger_signals": rule.trigger_signals,
        "exceptions": rule.exceptions,
        "metadata": rule.metadata,
        "status": rule.status,
        "source_variant_ids": rule.source_variant_ids,
        "conflicts_with": sorted(rule.conflicts_with),
    }


def _materialize_runtime_packs(conn: sqlite3.Connection, rules: list[CanonicalRule]) -> list[dict[str, object]]:
    def rule_sort_key(rule: CanonicalRule) -> tuple[int, str, str, str]:
        severity_rank = {"high": 0, "medium": 1, "low": 2}
        return (
            severity_rank.get(rule.severity_default, 99),
            rule.primary_review_angle,
            rule.title.lower(),
            rule.rule_id,
        )

    pack_rows: list[dict[str, object]] = []
    slot_rows: list[dict[str, object]] = []
    pack_rule_rows: list[dict[str, object]] = []
    pack_exports: list[dict[str, object]] = []
    reviewer_classes = {"safe_fix", "guarded_fix", "manual_only", "reviewer_only"}

    for template in PACK_TEMPLATES:
        pack_id = f"RP-{template['pack_key']}"
        pack_rows.append(
            {
                "pack_id": pack_id,
                "template_key": template["pack_key"],
                "consumer": template["consumer"],
                "display_name": template["display_name"],
                "description": template["description"],
                "status": "active",
            }
        )
        slot_exports: list[dict[str, object]] = []
        assigned_rule_ids: set[str] = set()
        for slot_order, slot in enumerate(template["slots"], start=1):
            angle_keys = [angle for angle in slot["angle_keys"] if angle in ANGLE_KEYS]
            slot_rows.append(
                {
                    "pack_id": pack_id,
                    "slot_key": slot["slot_key"],
                    "display_name": slot["display_name"],
                    "slot_order": slot_order,
                    "angle_keys_json": json.dumps(angle_keys, ensure_ascii=True),
                }
            )
            slot_rules = [
                rule
                for rule in rules
                if rule.object_kind == "review_rule"
                and rule.primary_review_angle in set(angle_keys)
                and rule.execution_class in reviewer_classes
            ]
            slot_rules.sort(key=rule_sort_key)
            for offset, rule in enumerate(slot_rules, start=1):
                if rule.rule_id in assigned_rule_ids:
                    continue
                assigned_rule_ids.add(rule.rule_id)
                pack_rule_rows.append(
                    {
                        "pack_id": pack_id,
                        "rule_id": rule.rule_id,
                        "sort_order": slot_order * 100000 + offset,
                        "enabled": 1,
                    }
                )
            slot_exports.append(
                {
                    "slot_key": slot["slot_key"],
                    "display_name": slot["display_name"],
                    "slot_order": slot_order,
                    "angle_keys": angle_keys,
                    "rule_count": len(slot_rules),
                    "rules": [_rule_export_row(rule) for rule in slot_rules],
                }
            )
        pack_exports.append(
            {
                "pack_id": pack_id,
                "pack_key": template["pack_key"],
                "template_key": template["pack_key"],
                "consumer": template["consumer"],
                "category": "scalpel",
                "display_name": template["display_name"],
                "description": template["description"],
                "status": "active",
                "slot_count": len(slot_exports),
                "rule_count": sum(slot["rule_count"] for slot in slot_exports),
                "slots": slot_exports,
            }
        )

    generated_packs = [
        {
            "pack_id": "RP-reviewer-support-default",
            "pack_key": "reviewer_support_default",
            "template_key": None,
            "consumer": "reviewer",
            "category": "support",
            "display_name": "Reviewer Support Default",
            "description": "All support rules for reviewer and orchestration support services.",
            "slot_key": "all_support_rules",
            "slot_display_name": "All Support Rules",
            "predicate": lambda rule: rule.object_kind == "support_rule",
        },
        {
            "pack_id": "RP-reviewer-policy-default",
            "pack_key": "reviewer_policy_default",
            "template_key": None,
            "consumer": "reviewer",
            "category": "policy",
            "display_name": "Reviewer Policy Default",
            "description": "All policy rules for high-level abstraction and validation review.",
            "slot_key": "all_policy_rules",
            "slot_display_name": "All Policy Rules",
            "predicate": lambda rule: rule.object_kind == "policy_rule",
        },
        {
            "pack_id": "RP-modifier-safe-default",
            "pack_key": "modifier_safe_default",
            "template_key": None,
            "consumer": "modifier",
            "category": "safe",
            "display_name": "Modifier Safe Default",
            "description": "Canonical rules eligible for safe automatic fixes.",
            "slot_key": "safe_fix_rules",
            "slot_display_name": "Safe Fix Rules",
            "predicate": lambda rule: rule.execution_class == "safe_fix",
        },
        {
            "pack_id": "RP-modifier-guarded-default",
            "pack_key": "modifier_guarded_default",
            "template_key": None,
            "consumer": "modifier",
            "category": "guarded",
            "display_name": "Modifier Guarded Default",
            "description": "Canonical rules eligible for guarded patch generation.",
            "slot_key": "guarded_fix_rules",
            "slot_display_name": "Guarded Fix Rules",
            "predicate": lambda rule: rule.execution_class == "guarded_fix",
        },
        {
            "pack_id": "RP-modifier-manual-default",
            "pack_key": "modifier_manual_default",
            "template_key": None,
            "consumer": "modifier",
            "category": "manual_only",
            "display_name": "Modifier Manual Default",
            "description": "Canonical rules that only support manual modification suggestions.",
            "slot_key": "manual_only_rules",
            "slot_display_name": "Manual Only Rules",
            "predicate": lambda rule: rule.execution_class == "manual_only",
        },
    ]
    for pack in generated_packs:
        pack_rows.append(
            {
                "pack_id": pack["pack_id"],
                "template_key": pack["template_key"],
                "consumer": pack["consumer"],
                "display_name": pack["display_name"],
                "description": pack["description"],
                "status": "active",
            }
        )
        selected_rules = [rule for rule in rules if pack["predicate"](rule)]
        selected_rules.sort(key=rule_sort_key)
        slot_rows.append(
            {
                "pack_id": pack["pack_id"],
                "slot_key": pack["slot_key"],
                "display_name": pack["slot_display_name"],
                "slot_order": 1,
                "angle_keys_json": json.dumps(sorted({rule.primary_review_angle for rule in selected_rules}), ensure_ascii=True),
            }
        )
        for idx, rule in enumerate(selected_rules, start=1):
            pack_rule_rows.append(
                {
                    "pack_id": pack["pack_id"],
                    "rule_id": rule.rule_id,
                    "sort_order": idx,
                    "enabled": 1,
                }
            )
        pack_exports.append(
            {
                "pack_id": pack["pack_id"],
                "pack_key": pack["pack_key"],
                "template_key": pack["template_key"],
                "consumer": pack["consumer"],
                "category": pack["category"],
                "display_name": pack["display_name"],
                "description": pack["description"],
                "status": "active",
                "slot_count": 1,
                "rule_count": len(selected_rules),
                "slots": [
                    {
                        "slot_key": pack["slot_key"],
                        "display_name": pack["slot_display_name"],
                        "slot_order": 1,
                        "angle_keys": sorted({rule.primary_review_angle for rule in selected_rules}),
                        "rule_count": len(selected_rules),
                        "rules": [_rule_export_row(rule) for rule in selected_rules],
                    }
                ],
            }
        )

    conn.executemany(
        """
        INSERT INTO runtime_packs (
            pack_id, template_key, consumer, display_name, description, status
        ) VALUES (
            :pack_id, :template_key, :consumer, :display_name, :description, :status
        )
        """,
        pack_rows,
    )
    conn.executemany(
        """
        INSERT INTO runtime_pack_slots (
            pack_id, slot_key, display_name, slot_order, angle_keys_json
        ) VALUES (
            :pack_id, :slot_key, :display_name, :slot_order, :angle_keys_json
        )
        """,
        slot_rows,
    )
    conn.executemany(
        """
        INSERT INTO runtime_pack_rules (
            pack_id, rule_id, sort_order, enabled
        ) VALUES (
            :pack_id, :rule_id, :sort_order, :enabled
        )
        """,
        pack_rule_rows,
    )
    return pack_exports


def _write_json(path: Path, payload: object) -> None:
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


def _write_jsonl(path: Path, rows: list[dict[str, object]]) -> None:
    with path.open("w", encoding="utf-8") as handle:
        for row in rows:
            handle.write(json.dumps(row, ensure_ascii=True) + "\n")


def _runtime_export_relative_path(pack: dict[str, object]) -> Path:
    pack_key = str(pack["pack_key"])
    if pack["consumer"] == "reviewer":
        if pack["category"] == "scalpel":
            return Path("40_runtime") / "reviewer" / "scalpels" / f"{pack_key}.json"
        if pack["category"] == "support":
            return Path("40_runtime") / "reviewer" / "support" / f"{pack_key}.json"
        return Path("40_runtime") / "reviewer" / "policy" / f"{pack_key}.json"
    if pack["category"] == "safe":
        return Path("40_runtime") / "modifier" / "safe" / f"{pack_key}.json"
    if pack["category"] == "guarded":
        return Path("40_runtime") / "modifier" / "guarded" / f"{pack_key}.json"
    return Path("40_runtime") / "modifier" / "manual_only" / f"{pack_key}.json"


def _export_outputs(
    repo_root: Path,
    atoms: list[SourceAtom],
    clusters: list[MergeCluster],
    rules: list[CanonicalRule],
    runtime_packs: list[dict[str, object]],
    source_mirror_rows: list[dict[str, object]],
    db_path: Path,
) -> dict[str, object]:
    rulelib_root = repo_root / "rulelib"
    atom_by_id = {atom.atom_id: atom for atom in atoms}
    atom_rows = [
        {
            "atom_id": atom.atom_id,
            "source_key": atom.source_key,
            "source_layer": atom.source_layer,
            "object_kind": atom.object_kind,
            "primary_review_angle": atom.primary_review_angle,
            "action_intent": atom.action_intent,
            "target_scope": atom.target_scope,
            "primary_domain_scope": atom.primary_domain_scope,
            "source_path": atom.source_path,
            "start_line": atom.start_line,
            "end_line": atom.end_line,
            "title": atom.title,
            "metadata": atom.metadata,
        }
        for atom in atoms
    ]
    cluster_rows = [
        {
            "cluster_id": cluster.cluster_id,
            "object_kind": cluster.object_kind,
            "primary_review_angle": cluster.primary_review_angle,
            "title": cluster.title,
            "summary": cluster.summary,
            "member_atom_ids": cluster.member_atom_ids,
            "relation_type": cluster.relation_type,
        }
        for cluster in clusters
    ]

    review_rules: list[dict[str, object]] = []
    support_rules: list[dict[str, object]] = []
    policy_rules: list[dict[str, object]] = []
    for rule in rules:
        row = _rule_export_row(rule)
        if rule.object_kind == "review_rule":
            review_rules.append(row)
        elif rule.object_kind == "support_rule":
            support_rules.append(row)
        else:
            policy_rules.append(row)

    _write_jsonl(rulelib_root / "10_sources" / "atom_index" / "source_atoms.jsonl", atom_rows)
    _write_json(rulelib_root / "10_sources" / "raw" / "source_mirror_manifest.json", source_mirror_rows)
    _write_jsonl(rulelib_root / "20_clusters" / "merge_clusters.jsonl", cluster_rows)
    _write_jsonl(rulelib_root / "30_canonical" / "review_rules.jsonl", review_rules)
    _write_jsonl(rulelib_root / "30_canonical" / "support_rules.jsonl", support_rules)
    _write_jsonl(rulelib_root / "30_canonical" / "policy_rules.jsonl", policy_rules)

    conflict_rows = [
        {"rule_id": rule.rule_id, "conflicts_with": sorted(rule.conflicts_with)}
        for rule in rules
        if rule.conflicts_with
    ]
    _write_jsonl(rulelib_root / "20_clusters" / "conflict_graph.jsonl", conflict_rows)

    unresolved = [
        {
            "cluster_id": cluster.cluster_id,
            "title": cluster.title,
            "reason": "singleton cluster",
        }
        for cluster in clusters
        if cluster.relation_type == "singleton"
    ]
    _write_jsonl(rulelib_root / "50_audit" / "unresolved_clusters.jsonl", unresolved)

    provenance_rows = [
        {
            "rule_id": rule.rule_id,
            "cluster_id": rule.cluster_id,
            "variants": [
                {
                    "atom_id": atom_id,
                    "source_key": atom_by_id[atom_id].source_key,
                    "source_path": atom_by_id[atom_id].source_path,
                    "title": atom_by_id[atom_id].title,
                    "primary_review_angle": atom_by_id[atom_id].primary_review_angle,
                }
                for atom_id in rule.source_variant_ids
                if atom_id in atom_by_id
            ],
        }
        for rule in rules
    ]
    _write_jsonl(rulelib_root / "50_audit" / "provenance_map.jsonl", provenance_rows)

    runtime_index: list[dict[str, object]] = []
    for pack in runtime_packs:
        relative_path = _runtime_export_relative_path(pack)
        _write_json(rulelib_root / relative_path, pack)
        runtime_index.append(
            {
                "pack_id": pack["pack_id"],
                "pack_key": pack["pack_key"],
                "consumer": pack["consumer"],
                "category": pack["category"],
                "display_name": pack["display_name"],
                "relative_path": str(relative_path),
                "slot_count": pack["slot_count"],
                "rule_count": pack["rule_count"],
            }
        )
    runtime_index.sort(key=lambda row: (row["consumer"], row["category"], row["pack_key"]))
    _write_json(rulelib_root / "40_runtime" / "runtime_pack_index.json", runtime_index)

    source_document_counts: dict[str, int] = {}
    review_angle_counts: dict[str, int] = {}
    execution_class_counts: dict[str, int] = {}
    object_kind_counts: dict[str, int] = {}
    for atom in atoms:
        source_document_counts[atom.source_key] = source_document_counts.get(atom.source_key, 0) + 1
    for rule in rules:
        review_angle_counts[rule.primary_review_angle] = review_angle_counts.get(rule.primary_review_angle, 0) + 1
        execution_class_counts[rule.execution_class] = execution_class_counts.get(rule.execution_class, 0) + 1
        object_kind_counts[rule.object_kind] = object_kind_counts.get(rule.object_kind, 0) + 1

    summary = {
        "database_path": str(db_path),
        "source_atoms": len(atoms),
        "merge_clusters": len(clusters),
        "canonical_rules": len(rules),
        "review_rules": len(review_rules),
        "support_rules": len(support_rules),
        "policy_rules": len(policy_rules),
        "raw_source_files": len(source_mirror_rows),
        "runtime_pack_count": len(runtime_packs),
        "runtime_pack_slot_count": sum(pack["slot_count"] for pack in runtime_packs),
        "runtime_pack_rule_assignments": sum(pack["rule_count"] for pack in runtime_packs),
        "conflict_edges": sum(len(rule.conflicts_with) for rule in rules),
        "secondary_angle_assignments": sum(len(rule.secondary_angles) for rule in rules),
        "source_document_counts": dict(sorted(source_document_counts.items())),
        "review_angle_counts": dict(sorted(review_angle_counts.items())),
        "execution_class_counts": dict(sorted(execution_class_counts.items())),
        "object_kind_counts": dict(sorted(object_kind_counts.items())),
    }
    _write_json(rulelib_root / "50_audit" / "build_summary.json", summary)
    return summary


def build_rulelib(repo_root: Path, db_path: Path | None = None) -> dict[str, object]:
    repo_root = _repo_root_from_input(repo_root)
    db_path = bootstrap_rulelib_with_options(repo_root=repo_root, db_path=db_path, reset=True)
    atoms = gather_all_atoms()
    clusters = build_clusters(atoms)
    rules = build_canonical_rules(atoms, clusters)
    derive_conflicts(rules)
    source_mirror_rows = _mirror_raw_sources(repo_root)

    conn = sqlite3.connect(db_path)
    try:
        _connect(conn, repo_root)
        _clear_derived_tables(conn)
        _insert_source_atoms(conn, atoms)
        atom_lookup = {atom.atom_id or "": atom for atom in atoms}
        _insert_clusters(conn, clusters, atom_lookup)
        _insert_canonical_rules(conn, rules)
        runtime_packs = _materialize_runtime_packs(conn, rules)
        conn.commit()
    finally:
        conn.close()

    return _export_outputs(
        repo_root,
        atoms,
        clusters,
        rules,
        runtime_packs,
        source_mirror_rows,
        db_path,
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Build the initial Mathlib rule library.")
    parser.add_argument(
        "--repo-root",
        type=Path,
        required=True,
        help="Repository root for mathlib-review-agent.",
    )
    parser.add_argument(
        "--db-path",
        type=Path,
        default=None,
        help="Optional SQLite database path.",
    )
    args = parser.parse_args(argv)

    counts = build_rulelib(repo_root=args.repo_root, db_path=args.db_path)
    print(json.dumps(counts, indent=2, ensure_ascii=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
