"""End-to-end reviewer orchestration for dataset-style PR review cases."""

from __future__ import annotations

import hashlib
import re
from pathlib import Path

from .slot_llm import DeepSlotReviewConfig, DeepSlotReviewer
from .input_adapter import load_review_case_from_paths
from .leansearch import LeanSearchClient
from .models import (
    CandidateFinding,
    DeclarationChange,
    Finding,
    PRReviewCase,
    ReviewResult,
    ReviewSignals,
    RouteDecision,
    RuntimeSlot,
    SupportEvidence,
)
from .runtime import (
    RetrievedRule,
    load_reviewer_runtime_bundle,
    locate_repo_root,
    retrieve_policy_rules,
    retrieve_slot_rules,
    retrieve_support_rules,
)
from .signals import extract_review_signals, route_slots


CAMEL_RE = re.compile(r"(?<!^)(?=[A-Z])")
NEARBY_MERGE_WINDOW = 12
MAINTENANCE_COMMENT_MARKERS = (
    "porting note",
    "todo:",
    "not necessary in mathlib",
    "added to ease automation",
    "added to make",
    "ease the port",
    "already exists",
    "removed `@[simp]`",
    "remove simp attribute",
    "should be revised",
    "should be moved",
    "this is now redundant",
    "doesn't work",
)


def _stable_id(prefix: str, parts: list[str]) -> str:
    digest = hashlib.sha1()
    for part in parts:
        digest.update(part.encode("utf-8"))
        digest.update(b"\0")
    return f"{prefix}-{digest.hexdigest()[:12]}"


def _severity_rank(value: str) -> int:
    return {"high": 0, "medium": 1, "low": 2}.get(value, 3)


def _confidence_rank(value: str) -> int:
    return {"high": 0, "medium": 1, "low": 2}.get(value, 3)


def _line_lookup(case: PRReviewCase, file_path: str, line_hint: int | None) -> dict[str, object] | None:
    if line_hint is None:
        return None
    for thread in case.review_threads:
        if thread.path != file_path:
            continue
        if thread.original_line is not None and abs(thread.original_line - line_hint) <= 20:
            return {
                "path": thread.path,
                "original_line": thread.original_line,
                "body": thread.comments[0].body if thread.comments else "",
            }
        if thread.line is not None and abs(thread.line - line_hint) <= 20:
            return {
                "path": thread.path,
                "line": thread.line,
                "body": thread.comments[0].body if thread.comments else "",
            }
    return None


def _identifier_tokens(name: str) -> str:
    chunks: list[str] = []
    for piece in name.replace("'", " ").replace("_", " ").split():
        chunks.extend(CAMEL_RE.sub(" ", piece).split())
    return " ".join(chunk for chunk in chunks if chunk)


def _strip_root_prefix(name: str) -> str:
    if name.startswith("_root_."):
        return name[len("_root_.") :]
    return name


def _local_decl_name(name: str) -> str:
    trimmed = _strip_root_prefix(name)
    return trimmed.rsplit(".", 1)[-1]


def _leading_alpha_char(name: str) -> str:
    for char in name:
        if char.isalpha():
            return char
    return ""


def _group_nearby_line_hints(line_hints: list[int], *, window: int = NEARBY_MERGE_WINDOW) -> list[list[int]]:
    if not line_hints:
        return []
    groups: list[list[int]] = [[line_hints[0]]]
    for line_hint in line_hints[1:]:
        current_group = groups[-1]
        if line_hint - current_group[-1] <= window:
            current_group.append(line_hint)
        else:
            groups.append([line_hint])
    return groups


def _module_filter_from_path(file_path: str) -> str:
    if not file_path.endswith(".lean"):
        return ""
    without_suffix = file_path[:-5]
    return ".".join(part for part in without_suffix.split("/") if part)


def _relevant_declarations(signals: ReviewSignals, *, kinds: set[str] | None = None) -> list[DeclarationChange]:
    if kinds is None:
        return signals.declaration_changes
    return [change for change in signals.declaration_changes if change.kind in kinds]


def _is_preamble_line(stripped: str) -> bool:
    if not stripped:
        return True
    return stripped.startswith(
        (
            "/-",
            "-/",
            "!",
            "--",
            "import ",
            "open ",
            "open scoped ",
            "set_option ",
            "universe",
            "variable ",
            "variables ",
            "notation ",
            "infix",
            "prefix",
            "postfix",
            "scoped ",
            "declare_syntax_cat ",
            "syntax ",
            "macro_rules",
            "section ",
            "namespace ",
        )
    )


def _is_comment_line(stripped: str) -> bool:
    return stripped.startswith(("/-", "-/", "--", "*", "!"))


def _maintenance_comment_hits(diff_file: object) -> list[tuple[int | None, str]]:
    hits: list[tuple[int | None, str]] = []
    seen: set[tuple[int | None, str]] = set()
    for hunk in diff_file.hunks:
        substantive_change = any(
            line.kind in {"add", "del"}
            and (stripped := line.text.strip())
            and not _is_comment_line(stripped)
            for line in hunk.lines
        )
        if not substantive_change:
            continue
        for line in hunk.lines:
            stripped = line.text.strip()
            if not stripped or not _is_comment_line(stripped):
                continue
            lowered = stripped.lower()
            if not any(marker in lowered for marker in MAINTENANCE_COMMENT_MARKERS):
                continue
            line_hint = line.new_lineno if line.new_lineno is not None else line.old_lineno
            key = (line_hint, stripped)
            if key in seen:
                continue
            seen.add(key)
            hits.append((line_hint, stripped))
    return hits


def _context_for_slot(case: PRReviewCase, signals: ReviewSignals, slot_key: str) -> str:
    relevant_changes = _relevant_declarations(signals)
    lines = [case.title, case.body]
    lines.extend(signals.file_paths)
    if slot_key in {"naming", "public_api_shape", "existing_api_reuse_search"}:
        lines.extend(change.header for change in relevant_changes[:12])
    if slot_key in {"typeclass_instance_design", "performance_transparency"}:
        lines.extend(change.header for change in _relevant_declarations(signals, kinds={"instance", "class", "structure"})[:12])
    if slot_key == "file_import_namespace_home":
        lines.extend(signals.added_imports)
        lines.extend(signals.removed_imports)
    if slot_key == "compat_meta":
        lines.extend(signals.porting_markers[:12])
    return "\n".join(item for item in lines if item)


def _primary_rule_id(rules: list[RetrievedRule]) -> list[str]:
    return [rules[0].rule.rule_id] if rules else []


def _modifier_class_hint(rules: list[RetrievedRule]) -> str:
    if not rules:
        return "none"
    execution_class = rules[0].rule.execution_class
    if execution_class in {"safe_fix", "guarded_fix", "manual_only"}:
        return execution_class
    return "none"


def _support_summary(query: str, hits: list[object]) -> str:
    if not hits:
        return f"leansearch found no close semantic matches for '{query}'."
    top_names = ", ".join(hit.full_name for hit in hits[:3])
    return f"leansearch semantic matches for '{query}': {top_names}"


def _build_support_evidence(
    slot_key: str,
    case: PRReviewCase,
    signals: ReviewSignals,
    client: LeanSearchClient | None,
) -> list[SupportEvidence]:
    if client is None:
        return []

    declaration_candidates: list[tuple[str, str | None]] = []
    relevant_kinds = {
        "existing_api_reuse_search": {"theorem", "lemma", "def", "abbrev"},
        "public_api_shape": {"theorem", "lemma", "def", "abbrev"},
        "typeclass_instance_design": {"instance", "class", "structure"},
        "generalization_hypothesis_strength": {"theorem", "lemma"},
        "proof_work": {"theorem", "lemma"},
        "simp_rewrite_normal_form": {"theorem", "lemma"},
    }.get(slot_key, set())

    for change in _relevant_declarations(signals, kinds=relevant_kinds or None)[:2]:
        module_filter = _module_filter_from_path(change.file_path)
        if ":" in change.signature_hint:
            declaration_candidates.append((change.signature_hint, module_filter))
        declaration_candidates.append((_identifier_tokens(change.name), module_filter))

    if slot_key in {"existing_api_reuse_search", "public_api_shape"} and case.title:
        declaration_candidates.append((case.title, None))

    evidences: list[SupportEvidence] = []
    seen_queries: set[str] = set()
    for query, module_filter in declaration_candidates:
        query = query.strip()
        if not query or query in seen_queries:
            continue
        seen_queries.add(query)
        try:
            hits = client.search(query, num_results=4, module_filter=module_filter or None)
        except Exception as exc:  # pragma: no cover - network dependent
            evidences.append(
                SupportEvidence(
                    slot_key=slot_key,
                    query=query,
                    summary=f"leansearch lookup failed for '{query}'",
                    hits=[],
                    uncertainty=str(exc),
                )
            )
            continue
        evidences.append(
            SupportEvidence(
                slot_key=slot_key,
                query=query,
                summary=_support_summary(query, hits),
                hits=hits[:4],
            )
        )
        if len(evidences) >= 2:
            break
    return evidences


def _candidate(
    *,
    case: PRReviewCase,
    slot_key: str,
    summary: str,
    rationale: str,
    suggested_action: str,
    file_path: str,
    line_hint: int | None,
    severity: str,
    confidence: str,
    rules: list[RetrievedRule],
    policy_rules: list[RetrievedRule],
    support_evidence: list[SupportEvidence] | None = None,
    related_line_hints: list[int] | None = None,
    evidence_kind: str = "diff_only",
) -> CandidateFinding:
    support_evidence = support_evidence or []
    if related_line_hints is None:
        related_line_hints = [line_hint] if line_hint is not None else []
    return CandidateFinding(
        candidate_id=_stable_id("CF", [slot_key, file_path, str(line_hint), summary]),
        slot_key=slot_key,
        severity=severity,
        confidence=confidence,
        rule_ids=_primary_rule_id(rules),
        policy_rule_ids=_primary_rule_id(policy_rules),
        file=file_path,
        line_hint=line_hint,
        evidence_kind=evidence_kind,
        summary=summary,
        rationale=rationale,
        suggested_action=suggested_action,
        related_line_hints=related_line_hints,
        support_evidence=support_evidence,
        historical_overlap=_line_lookup(case, file_path, line_hint),
        modifier_class_hint=_modifier_class_hint(rules),
        status="validated",
    )


def _surface_style_candidates(
    case: PRReviewCase,
    signals: ReviewSignals,
    rules: list[RetrievedRule],
) -> list[CandidateFinding]:
    findings: list[CandidateFinding] = []
    for diff_file in case.diff_files:
        for line in diff_file.all_added_lines():
            if len(line.text) > 100:
                findings.append(
                    _candidate(
                        case=case,
                        slot_key="surface_style",
                        summary="added line exceeds the Mathlib line-width budget",
                        rationale="The patch introduces a long line. Surface-style rules in Mathlib strongly prefer keeping new code within the standard line-width budget for readability and stable formatting.",
                        suggested_action="Wrap the line or restructure the expression to keep the new code within the usual Mathlib width.",
                        file_path=diff_file.path,
                        line_hint=line.new_lineno,
                        severity="medium",
                        confidence="high",
                        rules=rules,
                        policy_rules=[],
                    )
                )
                break
        for line in diff_file.all_added_lines():
            if "\t" in line.text:
                findings.append(
                    _candidate(
                        case=case,
                        slot_key="surface_style",
                        summary="tab character introduced in new code",
                        rationale="The diff contains a tab character in newly added code. Mathlib surface-style rules expect consistent space-based indentation.",
                        suggested_action="Replace tabs with spaces and keep indentation consistent with surrounding Lean code.",
                        file_path=diff_file.path,
                        line_hint=line.new_lineno,
                        severity="medium",
                        confidence="high",
                        rules=rules,
                        policy_rules=[],
                    )
                )
                break
    return findings


def _naming_candidates(
    case: PRReviewCase,
    signals: ReviewSignals,
    rules: list[RetrievedRule],
) -> list[CandidateFinding]:
    findings: list[CandidateFinding] = []
    for change in signals.declaration_changes:
        local_name = _local_decl_name(change.name)
        leading_char = _leading_alpha_char(local_name)
        if change.kind in {"theorem", "lemma"} and leading_char and leading_char.isupper():
            findings.append(
                _candidate(
                    case=case,
                    slot_key="naming",
                    summary="theorem or lemma local name should start with a lower-case identifier",
                    rationale=(
                        f"The added declaration `{change.name}` has local name `{local_name}`, which starts with an upper-case letter. "
                        "In Mathlib, theorem and lemma names normally use a lower-case local identifier; "
                        "CamelCase namespace prefixes are fine, but the terminal theorem/lemma name should still start lower-case."
                    ),
                    suggested_action=f"Rename the local theorem/lemma name `{local_name}` so it starts lower-case and matches nearby Mathlib API.",
                    file_path=change.file_path,
                    line_hint=change.line,
                    severity="medium",
                    confidence="high",
                    rules=rules,
                    policy_rules=[],
                )
            )
        if change.kind in {"class", "structure", "inductive"} and leading_char and not leading_char.isupper():
            findings.append(
                _candidate(
                    case=case,
                    slot_key="naming",
                    summary="type-level declaration name should be UpperCamelCase",
                    rationale=(
                        f"`{change.name}` has local name `{local_name}` and is introduced as a type-level declaration. "
                        "Mathlib naming rules normally use UpperCamelCase for classes, structures, and inductives."
                    ),
                    suggested_action=f"Rename `{local_name}` to an UpperCamelCase identifier that matches surrounding API.",
                    file_path=change.file_path,
                    line_hint=change.line,
                    severity="medium",
                    confidence="high",
                    rules=rules,
                    policy_rules=[],
                )
            )
    return findings


def _documentation_candidates(
    case: PRReviewCase,
    signals: ReviewSignals,
    rules: list[RetrievedRule],
) -> list[CandidateFinding]:
    findings: list[CandidateFinding] = []
    for diff_file in case.diff_files:
        if diff_file.is_new_file:
            added_text = diff_file.added_text()
            if "/-!" not in added_text:
                findings.append(
                    _candidate(
                        case=case,
                        slot_key="documentation",
                        summary="new Lean file is missing a module docstring",
                        rationale="The diff adds a new Lean file but does not include a module docstring marker. Mathlib documentation rules expect new modules to explain scope and purpose at the file level.",
                        suggested_action="Add a module docstring near the top of the new file that explains the file's mathematical scope and how it fits with nearby modules.",
                        file_path=diff_file.path,
                        line_hint=1,
                        severity="medium",
                        confidence="high",
                        rules=rules,
                        policy_rules=[],
                    )
                )
    return findings


def _file_import_candidates(
    case: PRReviewCase,
    signals: ReviewSignals,
    rules: list[RetrievedRule],
) -> list[CandidateFinding]:
    findings: list[CandidateFinding] = []
    for diff_file in case.diff_files:
        reported_import = False
        reported_root = False
        for hunk in diff_file.hunks:
            seen_substantive_code = False
            for line in hunk.lines:
                if line.kind == "del":
                    continue
                stripped = line.text.strip()
                if line.kind == "add" and stripped.startswith("import "):
                    if not reported_import and (line.new_lineno or 0) > 40 and seen_substantive_code:
                        findings.append(
                            _candidate(
                                case=case,
                                slot_key="file_import_namespace_home",
                                summary="import added after non-import code",
                                rationale="The patch adds an import after substantive file content has already started. Mathlib import-organization rules expect imports to stay in the file's import block rather than being introduced later.",
                                suggested_action="Move the new import into the file's import block and keep imports grouped at the top of the module.",
                                file_path=diff_file.path,
                                line_hint=line.new_lineno,
                                severity="medium",
                                confidence="high",
                                rules=rules,
                                policy_rules=[],
                            )
                        )
                        reported_import = True
                if line.kind == "add" and "_root_" in stripped and not reported_root:
                    findings.append(
                        _candidate(
                            case=case,
                            slot_key="file_import_namespace_home",
                            summary="new use of `_root_` needs canonical-home justification",
                            rationale="The patch introduces `_root_`, which often indicates namespace or ownership pressure. File/home rules expect this to be unusual and justified.",
                            suggested_action="Prefer the canonical namespace or declaration home unless `_root_` is genuinely necessary.",
                            file_path=diff_file.path,
                            line_hint=line.new_lineno,
                            severity="medium",
                            confidence="medium",
                            rules=rules,
                            policy_rules=[],
                        )
                    )
                    reported_root = True
                if not _is_preamble_line(stripped):
                    seen_substantive_code = True
            if reported_import and reported_root:
                break
    return findings


def _typeclass_line_candidates(
    case: PRReviewCase,
    diff_text_lines: list[tuple[str, int | None]],
    rules: list[RetrievedRule],
    *,
    file_path: str,
    body_mentions_instance: bool,
) -> list[CandidateFinding]:
    findings: list[CandidateFinding] = []
    seen_lines: set[int] = set()
    for stripped, line_hint in diff_text_lines:
        if not stripped.startswith("instance "):
            continue
        if line_hint is None or line_hint in seen_lines:
            continue
        seen_lines.add(line_hint)
        severity = "high" if body_mentions_instance else "medium"
        confidence = "high"
        findings.append(
            _candidate(
                case=case,
                slot_key="typeclass_instance_design",
                summary="new instance declaration needs explicit design scrutiny",
                rationale=(
                    "The patch adds a new `instance` declaration. In Mathlib, instance additions are high-impact because they affect global typeclass inference and can change behavior far from the local file."
                ),
                suggested_action="Re-check whether this should really be an instance, whether the inferred scope is intended, and whether a named theorem or explicit local instance would be safer.",
                file_path=file_path,
                line_hint=line_hint,
                severity=severity,
                confidence=confidence,
                rules=rules,
                policy_rules=[],
            )
        )
    return findings


def _performance_candidates(
    case: PRReviewCase,
    signals: ReviewSignals,
    rules: list[RetrievedRule],
) -> list[CandidateFinding]:
    findings: list[CandidateFinding] = []
    markers = {
        "reducible": "new reducibility marker changes transparency behavior",
        "irreducible": "new irreducibility marker changes transparency behavior",
        "opaque ": "new `opaque` declaration needs transparency review",
        "set_option maxHeartbeats": "new heartbeat override may be masking performance issues",
    }
    for diff_file in case.diff_files:
        for line in diff_file.all_added_lines():
            stripped = line.text.strip()
            for marker, summary in markers.items():
                if marker not in stripped:
                    continue
                findings.append(
                    _candidate(
                        case=case,
                        slot_key="performance_transparency",
                        summary=summary,
                        rationale="The patch changes a transparency or performance-control marker. These changes are review-sensitive in Mathlib because they can alter reduction behavior, proof search cost, and long-term maintainability.",
                        suggested_action="Check whether the transparency/performance marker is necessary, whether a more local proof change would suffice, and whether the new setting could have wider inference or reduction costs.",
                        file_path=diff_file.path,
                        line_hint=line.new_lineno,
                        severity="medium",
                        confidence="high",
                        rules=rules,
                        policy_rules=[],
                    )
                )
                break
    return findings


def _proof_work_candidates(
    case: PRReviewCase,
    signals: ReviewSignals,
    rules: list[RetrievedRule],
) -> list[CandidateFinding]:
    findings: list[CandidateFinding] = []
    for diff_file in case.diff_files:
        for line in diff_file.all_added_lines():
            stripped = line.text.strip()
            if stripped.count(";") >= 2:
                findings.append(
                    _candidate(
                        case=case,
                        slot_key="proof_work",
                        summary="semicolon-heavy proof line makes the local proof structure harder to review",
                        rationale="The diff adds a tactic line with multiple semicolon chains. Proof-structure rules in Mathlib prefer clearer local structure over dense semicolon chaining when the proof is no longer trivial.",
                        suggested_action="Split the proof into smaller steps using `have`, `refine`, or line breaks so the local control flow is easier to read.",
                        file_path=diff_file.path,
                        line_hint=line.new_lineno,
                        severity="medium",
                        confidence="high",
                        rules=rules,
                        policy_rules=[],
                    )
                )
                break
    return findings


def _simp_candidates(
    case: PRReviewCase,
    signals: ReviewSignals,
    rules: list[RetrievedRule],
) -> list[CandidateFinding]:
    findings: list[CandidateFinding] = []
    unfolding_markers = ("_def", ".rec", ".casesOn", "unfold ", "delta ")
    for diff_file in case.diff_files:
        for line in diff_file.all_added_lines():
            stripped = line.text.strip()
            if ("simp" in stripped or "rw" in stripped or "erw" in stripped) and any(marker in stripped for marker in unfolding_markers):
                findings.append(
                    _candidate(
                        case=case,
                        slot_key="simp_rewrite_normal_form",
                        summary="proof rewrites are unfolding definitions instead of using stable API lemmas",
                        rationale="The patch adds rewrite or simp code that unfolds definitions directly. Mathlib rewrite rules generally prefer existing API lemmas over `_def`-style unfolding because those proofs are more stable under refactors.",
                        suggested_action="Look for an existing lemma expressing the intended behavior and rewrite through that API instead of unfolding the definition directly.",
                        file_path=diff_file.path,
                        line_hint=line.new_lineno,
                        severity="medium",
                        confidence="high",
                        rules=rules,
                        policy_rules=[],
                    )
                )
                break
    return findings


def _typeclass_candidates(
    case: PRReviewCase,
    signals: ReviewSignals,
    rules: list[RetrievedRule],
) -> list[CandidateFinding]:
    findings: list[CandidateFinding] = []
    body_mentions_instance = "instance" in case.body.lower()
    severity = "high" if body_mentions_instance else "medium"
    confidence = "high" if body_mentions_instance else "medium"

    instance_line_hints_by_file: dict[str, set[int]] = {}
    for diff_file in case.diff_files:
        line_candidates = _typeclass_line_candidates(
            case,
            [(line.text.strip(), line.new_lineno) for line in diff_file.all_added_lines()],
            rules,
            file_path=diff_file.path,
            body_mentions_instance=body_mentions_instance,
        )
        instance_line_hints_by_file.setdefault(diff_file.path, set()).update(
            candidate.line_hint for candidate in line_candidates if candidate.line_hint is not None
        )

    for change in signals.declaration_changes:
        if change.kind == "instance" and change.line is not None:
            instance_line_hints_by_file.setdefault(change.file_path, set()).add(change.line)

    for file_path, line_hints in sorted(instance_line_hints_by_file.items()):
        sorted_line_hints = sorted(line_hints)
        if not sorted_line_hints:
            continue
        if len(sorted_line_hints) == 1:
            findings.append(
                _candidate(
                    case=case,
                    slot_key="typeclass_instance_design",
                    summary="new instance declaration needs explicit design scrutiny",
                    rationale=(
                        "The patch adds a new `instance` declaration. In Mathlib, instance additions are high-impact because they affect global typeclass inference and can change behavior far from the local file."
                    ),
                    suggested_action="Re-check whether this should really be an instance, whether the inferred scope is intended, and whether a named theorem or explicit local instance would be safer.",
                    file_path=file_path,
                    line_hint=sorted_line_hints[0],
                    severity=severity,
                    confidence="high",
                    rules=rules,
                    policy_rules=[],
                )
            )
            continue

        preview = ", ".join(str(line_hint) for line_hint in sorted_line_hints[:6])
        if len(sorted_line_hints) > 6:
            preview = f"{preview}, ..."
        findings.append(
            _candidate(
                case=case,
                slot_key="typeclass_instance_design",
                summary="multiple new instance declarations in one file need joint design scrutiny",
                rationale=(
                    f"The patch adds {len(sorted_line_hints)} new `instance` declarations in `{file_path}` around lines {preview}. "
                    "In Mathlib, batches of new instances are especially high-impact because they reshape global inference behavior across the whole local API surface, not just at one line."
                ),
                suggested_action="Review the instance surface in this file as one design change: confirm each instance is necessary, appropriately scoped, and not better expressed as lemmas or explicit local instances.",
                file_path=file_path,
                line_hint=sorted_line_hints[0],
                severity=severity,
                confidence="high",
                rules=rules,
                policy_rules=[],
                related_line_hints=sorted_line_hints,
            )
        )

    for change in signals.declaration_changes:
        if change.kind not in {"class", "structure"}:
            continue
        rationale = (
            "The PR body explicitly mentions instance-related corrections, and the diff introduces a typeclass-level declaration. Typeclass-design rules treat these declarations as high-impact because they shape global inference behavior."
            if body_mentions_instance
            else "The diff introduces a new typeclass-related declaration. Typeclass-design rules treat class and structure additions as high-scrutiny changes because they shape downstream inference and API organization."
        )
        findings.append(
            _candidate(
                case=case,
                slot_key="typeclass_instance_design",
                summary="new typeclass-related declaration needs explicit design scrutiny",
                rationale=rationale,
                suggested_action="Re-check whether this declaration belongs in the typeclass layer, whether its downstream inference behavior is intended, and whether the public API surface is the right one.",
                file_path=change.file_path,
                line_hint=change.line,
                severity=severity,
                confidence=confidence,
                rules=rules,
                policy_rules=[],
            )
        )
    return findings


def _existing_api_candidates(
    case: PRReviewCase,
    signals: ReviewSignals,
    rules: list[RetrievedRule],
    support_evidence: list[SupportEvidence],
) -> list[CandidateFinding]:
    findings: list[CandidateFinding] = []
    for evidence in support_evidence:
        if not evidence.hits:
            continue
        top_hit = evidence.hits[0]
        if top_hit.distance > 0.28:
            continue
        for change in signals.declaration_changes:
            if evidence.query not in {change.signature_hint, _identifier_tokens(change.name), case.title}:
                continue
            hit_kind = top_hit.kind.lower()
            if change.kind in {"theorem", "lemma"} and hit_kind not in {"theorem", "lemma"}:
                continue
            if change.kind in {"def", "abbrev"} and hit_kind not in {"def", "abbrev", "theorem", "lemma"}:
                continue
            if change.kind in {"class", "structure", "instance"} and hit_kind not in {"class", "structure", "instance"}:
                continue
            findings.append(
                _candidate(
                    case=case,
                    slot_key="existing_api_reuse_search",
                    summary="there may already be an existing Mathlib API covering this new declaration",
                    rationale=f"leansearch returned close semantic matches for the new declaration context, with `{top_hit.full_name}` in `{top_hit.full_module_name}` as the nearest hit. Existing-API rules require re-checking reuse before keeping a new theorem or definition surface.",
                    suggested_action=f"Inspect `{top_hit.full_name}` and nearby declarations before keeping the new declaration; if the existing API already covers the use case, reuse or align with it instead.",
                    file_path=change.file_path,
                    line_hint=change.line,
                    severity="medium",
                    confidence="medium",
                    rules=rules,
                    policy_rules=[],
                    support_evidence=[evidence],
                    evidence_kind="diff_plus_context",
                )
            )
            break
    return findings


def _public_api_candidates(
    case: PRReviewCase,
    signals: ReviewSignals,
    rules: list[RetrievedRule],
    support_evidence: list[SupportEvidence],
) -> list[CandidateFinding]:
    findings: list[CandidateFinding] = []
    wrapper_defs = [
        change for change in signals.declaration_changes if change.kind in {"def", "abbrev"}
    ]
    for change in wrapper_defs:
        if ":=" not in change.header and len(change.header) < 100:
            continue
        related_evidence = [evidence for evidence in support_evidence if change.signature_hint == evidence.query or _identifier_tokens(change.name) == evidence.query]
        if related_evidence and related_evidence[0].hits and related_evidence[0].hits[0].distance <= 0.25:
            findings.append(
                _candidate(
                    case=case,
                    slot_key="public_api_shape",
                    summary="new wrapper-style API may duplicate an existing surface",
                    rationale=f"The patch introduces `{change.name}` as a new API surface, and semantic retrieval found a close existing declaration `{related_evidence[0].hits[0].full_name}`. Public-API rules prefer keeping one canonical surface instead of layering thin wrappers without a strong downstream reason.",
                    suggested_action="Check whether the new API is genuinely necessary. If it is only a thin surface over existing API, prefer reusing the established declaration or justify why the new surface is needed.",
                    file_path=change.file_path,
                    line_hint=change.line,
                    severity="medium",
                    confidence="medium",
                    rules=rules,
                    policy_rules=[],
                    support_evidence=related_evidence[:1],
                    evidence_kind="repo_search_backed",
                )
            )
    return findings


def _compat_meta_candidates(
    case: PRReviewCase,
    signals: ReviewSignals,
    rules: list[RetrievedRule],
) -> list[CandidateFinding]:
    findings: list[CandidateFinding] = []
    title_body = f"{case.title}\n{case.body}".lower()
    file_count = len(case.diff_files)
    if ("port" in title_body or "mathlib-port" in [label.lower() for label in case.labels]) and not signals.porting_markers:
        target_file = signals.file_paths[0] if signals.file_paths else "unknown"
        findings.append(
            _candidate(
                case=case,
                slot_key="compat_meta",
                summary="port-style PR is missing explicit alignment or porting markers",
                rationale="The PR metadata looks like a porting or compatibility change, but the diff does not contain `#align` lines or porting-note markers. Compatibility rules expect those transitions to be made explicit when they are relevant.",
                suggested_action="Check whether this port or compatibility change should include `#align` directives or a local porting note to make the migration explicit.",
                file_path=target_file,
                line_hint=None,
                severity="medium",
                confidence="medium",
                rules=rules,
                policy_rules=[],
            )
        )

    large_cleanup_pr = file_count >= 50 or any(
        token in title_body for token in ("forward-port", "cleanup", "update", "reenable", "mathlib-port")
    )
    if not large_cleanup_pr:
        return findings

    maintenance_candidates: list[tuple[int, str, int | None, list[tuple[int | None, str]]]] = []
    for diff_file in case.diff_files:
        if not diff_file.is_lean_file:
            continue
        hits = _maintenance_comment_hits(diff_file)
        if not hits:
            continue
        score = sum(2 for _, text in hits if "porting note" in text.lower()) + len(hits)
        line_hint = next((line for line, _ in hits if line is not None), None)
        maintenance_candidates.append((score, diff_file.path, line_hint, hits))

    maintenance_candidates.sort(key=lambda item: (-item[0], item[1]))
    for _, file_path, line_hint, hits in maintenance_candidates[:4]:
        previews = [text for _, text in hits[:3]]
        preview_text = " | ".join(previews)
        contains_porting_note = any("porting note" in text.lower() for _, text in hits)
        summary = (
            "modified hunk still carries porting-note comments that may now be stale"
            if contains_porting_note
            else "modified hunk still carries temporary maintenance comments that may now be stale"
        )
        rationale = (
            f"The PR looks like a large porting or cleanup update, and `{file_path}` still has nearby maintenance comments inside modified hunks: {preview_text}. "
            "In Mathlib, these comments are often transitional scaffolding; once nearby code is rewritten, they frequently need removal, tightening, or confirmation that they remain accurate."
        )
        suggested_action = (
            "Re-check the nearby porting or maintenance comments in this hunk. Remove stale notes, or rewrite them so they only keep information that is still genuinely useful after the current change."
        )
        findings.append(
            _candidate(
                case=case,
                slot_key="compat_meta",
                summary=summary,
                rationale=rationale,
                suggested_action=suggested_action,
                file_path=file_path,
                line_hint=line_hint,
                severity="medium",
                confidence="medium",
                rules=rules,
                policy_rules=[],
                related_line_hints=[line for line, _ in hits if line is not None],
            )
        )
    return findings


def _policy_candidates(
    case: PRReviewCase,
    signals: ReviewSignals,
    rules: list[RetrievedRule],
    policy_rules: list[RetrievedRule],
) -> list[CandidateFinding]:
    findings: list[CandidateFinding] = []
    if not policy_rules:
        return findings
    title_body = f"{case.title}\n{case.body}".lower()
    if any(token in title_body for token in ("wrapper", "bridge", "abstraction", "ownership")):
        target_file = signals.file_paths[0] if signals.file_paths else "unknown"
        findings.append(
            _candidate(
                case=case,
                slot_key="abstraction_ownership_source_core_bridge",
                summary="PR metadata suggests a high-level abstraction change that needs policy review",
                rationale="The PR text advertises an abstraction or bridge-level change. High-level policy rules require checking whether the new surface belongs at the source-facing, core, or bridge layer instead of merely passing local style checks.",
                suggested_action="Re-evaluate the owning abstraction and whether the new code belongs at the intended layer before accepting the API shape.",
                file_path=target_file,
                line_hint=None,
                severity="medium",
                confidence="medium",
                rules=rules,
                policy_rules=policy_rules,
            )
        )
    return findings


def _generate_slot_candidates(
    case: PRReviewCase,
    signals: ReviewSignals,
    slot_key: str,
    rules: list[RetrievedRule],
    support_evidence: list[SupportEvidence],
    policy_rules: list[RetrievedRule],
) -> list[CandidateFinding]:
    if slot_key == "surface_style":
        return _surface_style_candidates(case, signals, rules)
    if slot_key == "naming":
        return _naming_candidates(case, signals, rules)
    if slot_key == "documentation":
        return _documentation_candidates(case, signals, rules)
    if slot_key == "file_import_namespace_home":
        return _file_import_candidates(case, signals, rules)
    if slot_key == "proof_work":
        return _proof_work_candidates(case, signals, rules)
    if slot_key == "simp_rewrite_normal_form":
        return _simp_candidates(case, signals, rules)
    if slot_key == "typeclass_instance_design":
        return _typeclass_candidates(case, signals, rules)
    if slot_key == "existing_api_reuse_search":
        return _existing_api_candidates(case, signals, rules, support_evidence)
    if slot_key == "public_api_shape":
        return _public_api_candidates(case, signals, rules, support_evidence)
    if slot_key == "performance_transparency":
        return _performance_candidates(case, signals, rules)
    if slot_key == "compat_meta":
        return _compat_meta_candidates(case, signals, rules)
    if slot_key == "abstraction_ownership_source_core_bridge":
        return _policy_candidates(case, signals, rules, policy_rules)
    return []


def _resolve_deep_slot_reviewer(
    *,
    deep_review_mode: str,
    deep_review_model: str | None,
    deep_review_base_url: str | None,
    deep_review_reasoning_effort: str | None,
) -> DeepSlotReviewer | None:
    if deep_review_mode == "heuristic":
        return None
    try:
        config = DeepSlotReviewConfig.from_env(
            model=deep_review_model,
            base_url=deep_review_base_url,
            reasoning_effort=deep_review_reasoning_effort,
        )
    except RuntimeError:
        if deep_review_mode == "llm":
            raise
        return None
    return DeepSlotReviewer(config)


def _review_slot_candidates(
    *,
    case: PRReviewCase,
    signals: ReviewSignals,
    decision: RouteDecision,
    slot: RuntimeSlot,
    retrieved_rules: list[RetrievedRule],
    support_evidence: list[SupportEvidence],
    policy_rules: list[RetrievedRule],
    deep_slot_reviewer: DeepSlotReviewer | None,
) -> list[CandidateFinding]:
    heuristic_candidates = _generate_slot_candidates(
        case,
        signals,
        decision.slot_key,
        retrieved_rules,
        support_evidence,
        policy_rules,
    )
    slot_declaration_kinds = {
        "generalization_hypothesis_strength": {"theorem", "lemma"},
        "typeclass_instance_design": {"instance", "class", "structure"},
        "existing_api_reuse_search": {"theorem", "lemma", "def", "abbrev"},
        "public_api_shape": {"theorem", "lemma", "def", "abbrev", "instance"},
    }
    relevant_declarations = [
        change
        for change in signals.declaration_changes
        if change.kind in slot_declaration_kinds.get(decision.slot_key, set())
    ]
    proof_signal = any(metrics["proof_markers"] > 0 for metrics in signals.file_metrics.values())
    simp_signal = any(signals.keywords.get(token, 0) > 0 for token in ("simp", "rw", "erw", "change"))
    performance_signal = any(
        signals.keywords.get(token, 0) > 0 for token in ("reducible", "irreducible", "opaque")
    )
    evidence_gate = bool(
        heuristic_candidates
        or support_evidence
        or (
            decision.slot_key == "file_import_namespace_home"
            and (signals.added_imports or signals.removed_imports)
        )
        or (
            decision.slot_key == "proof_work"
            and proof_signal
        )
        or (decision.slot_key == "simp_rewrite_normal_form" and simp_signal)
        or (decision.slot_key == "compat_meta" and bool(signals.porting_markers))
        or (decision.slot_key == "performance_transparency" and performance_signal)
        or relevant_declarations
    )
    if (
        not decision.deep
        or deep_slot_reviewer is None
        or not deep_slot_reviewer.supports_slot(decision.slot_key)
        or not evidence_gate
    ):
        return heuristic_candidates
    try:
        llm_candidates = deep_slot_reviewer.review_slot(
            case=case,
            signals=signals,
            decision=decision,
            slot=slot,
            retrieved_rules=retrieved_rules,
            policy_rules=policy_rules,
            support_evidence=support_evidence,
            heuristic_candidates=heuristic_candidates,
        )
    except Exception:
        return heuristic_candidates
    return llm_candidates if llm_candidates else heuristic_candidates


def _merge_candidates(candidates: list[CandidateFinding], max_findings: int) -> list[Finding]:
    def absorb(current: CandidateFinding, candidate: CandidateFinding) -> None:
        current.rule_ids = sorted(set(current.rule_ids + candidate.rule_ids))
        current.policy_rule_ids = sorted(set(current.policy_rule_ids + candidate.policy_rule_ids))
        current.related_line_hints = sorted(set(current.related_line_hints + candidate.related_line_hints))
        current.support_evidence.extend(candidate.support_evidence)
        if candidate.historical_overlap and not current.historical_overlap:
            current.historical_overlap = candidate.historical_overlap
        if _severity_rank(candidate.severity) < _severity_rank(current.severity):
            current.severity = candidate.severity
            current.summary = candidate.summary
            current.rationale = candidate.rationale
            current.suggested_action = candidate.suggested_action
            current.evidence_kind = candidate.evidence_kind
            current.modifier_class_hint = candidate.modifier_class_hint
        elif _confidence_rank(candidate.confidence) < _confidence_rank(current.confidence):
            current.confidence = candidate.confidence
            current.summary = candidate.summary
            current.rationale = candidate.rationale
            current.suggested_action = candidate.suggested_action
            current.evidence_kind = candidate.evidence_kind
            current.modifier_class_hint = candidate.modifier_class_hint
        elif candidate.evidence_kind == "llm_rule_grounded" and current.evidence_kind != "llm_rule_grounded":
            current.summary = candidate.summary
            current.rationale = candidate.rationale
            current.suggested_action = candidate.suggested_action
            current.evidence_kind = candidate.evidence_kind
            current.modifier_class_hint = candidate.modifier_class_hint
        elif "new instance declaration" in candidate.summary and "new instance declaration" not in current.summary:
            current.summary = candidate.summary
            current.rationale = candidate.rationale
            current.suggested_action = candidate.suggested_action
            current.evidence_kind = candidate.evidence_kind
            current.modifier_class_hint = candidate.modifier_class_hint

    exact_merged: dict[tuple[str, str, int | None], CandidateFinding] = {}
    for candidate in candidates:
        key = (candidate.slot_key, candidate.file, candidate.line_hint)
        current = exact_merged.get(key)
        if current is None:
            exact_merged[key] = candidate
            continue
        absorb(current, candidate)

    grouped: dict[tuple[str, str, str], list[CandidateFinding]] = {}
    merged_line_hints: dict[str, set[int]] = {}
    ordered_candidates = sorted(
        exact_merged.values(),
        key=lambda item: (
            item.slot_key,
            item.file,
            item.summary,
            item.line_hint if item.line_hint is not None else 10**9,
        ),
    )
    for candidate in ordered_candidates:
        bucket_key = (candidate.slot_key, candidate.file, candidate.summary)
        bucket = grouped.setdefault(bucket_key, [])
        line_hint = candidate.line_hint
        if line_hint is None or not bucket:
            bucket.append(candidate)
            merged_line_hints[candidate.candidate_id] = set(candidate.related_line_hints)
            continue

        current = bucket[-1]
        current_lines = merged_line_hints.setdefault(current.candidate_id, set(current.related_line_hints))
        current_anchor = max(current_lines) if current_lines else current.line_hint
        if current_anchor is not None and abs(line_hint - current_anchor) <= NEARBY_MERGE_WINDOW:
            absorb(current, candidate)
            current_lines.update(candidate.related_line_hints or ([line_hint] if line_hint is not None else []))
            continue

        bucket.append(candidate)
        merged_line_hints[candidate.candidate_id] = set(candidate.related_line_hints)

    merged = [candidate for bucket in grouped.values() for candidate in bucket]
    for candidate in merged:
        related_line_hints = sorted(merged_line_hints.get(candidate.candidate_id, set()))
        candidate.related_line_hints = related_line_hints
        if len(related_line_hints) <= 1:
            continue
        preview = ", ".join(str(line_hint) for line_hint in related_line_hints[:6])
        if len(related_line_hints) > 6:
            preview = f"{preview}, ..."
        candidate.rationale = (
            f"{candidate.rationale} The same review signal appears on nearby added lines {preview}, so this is merged as one root-cause finding."
        )

    ranked = sorted(
        merged,
        key=lambda item: (
            _severity_rank(item.severity),
            _confidence_rank(item.confidence),
            item.file,
            item.line_hint if item.line_hint is not None else 10**9,
            item.summary,
        ),
    )[:max_findings]

    findings: list[Finding] = []
    for candidate in ranked:
        findings.append(
            Finding(
                finding_id=_stable_id("F", [candidate.slot_key, candidate.file, str(candidate.line_hint), candidate.summary]),
                slot_key=candidate.slot_key,
                severity=candidate.severity,
                confidence=candidate.confidence,
                rule_ids=sorted(set(candidate.rule_ids)),
                policy_rule_ids=sorted(set(candidate.policy_rule_ids)),
                file=candidate.file,
                line_hint=candidate.line_hint,
                title=candidate.summary,
                rationale=candidate.rationale,
                suggested_action=candidate.suggested_action,
                evidence_kind=candidate.evidence_kind,
                modifier_class_hint=candidate.modifier_class_hint,
                related_line_hints=candidate.related_line_hints,
                support_evidence=candidate.support_evidence[:2],
            )
        )
    return findings


def review_case(
    case: PRReviewCase,
    *,
    repo_root: Path,
    max_findings: int = 12,
    enable_leansearch: bool = True,
    deep_review_mode: str = "hybrid",
    deep_review_model: str | None = None,
    deep_review_base_url: str | None = None,
    deep_review_reasoning_effort: str | None = None,
) -> ReviewResult:
    """Run the V1 reviewer pipeline for a normalized PR review case."""
    repo_root = locate_repo_root(repo_root)
    bundle = load_reviewer_runtime_bundle(repo_root)
    signals = extract_review_signals(case)
    routing = route_slots(case, signals)
    slot_lookup = bundle.slot_by_key()
    leansearch_client = LeanSearchClient() if enable_leansearch else None
    deep_slot_reviewer = _resolve_deep_slot_reviewer(
        deep_review_mode=deep_review_mode,
        deep_review_model=deep_review_model,
        deep_review_base_url=deep_review_base_url,
        deep_review_reasoning_effort=deep_review_reasoning_effort,
    )

    all_candidates: list[CandidateFinding] = []
    all_support_evidence: list[SupportEvidence] = []

    for decision in routing:
        slot = slot_lookup[decision.slot_key]
        query_text = _context_for_slot(case, signals, decision.slot_key)
        top_k = 12 if decision.deep else 6
        declaration_terms = [change.name for change in signals.declaration_changes[:6]]
        retrieved_rules = retrieve_slot_rules(slot, query_text, top_k=top_k, extra_terms=declaration_terms)
        policy_rules = retrieve_policy_rules(bundle, query_text, top_k=8) if decision.slot_key in {"abstraction_ownership_source_core_bridge", "public_api_shape", "typeclass_instance_design"} else []
        support_rules = retrieve_support_rules(bundle, query_text, top_k=4) if decision.slot_key in {"existing_api_reuse_search", "public_api_shape", "typeclass_instance_design", "generalization_hypothesis_strength", "proof_work", "simp_rewrite_normal_form"} else []
        support_evidence = _build_support_evidence(decision.slot_key, case, signals, leansearch_client) if decision.deep else []
        if support_rules and support_evidence:
            all_support_evidence.extend(support_evidence)
        slot_candidates = _review_slot_candidates(
            case=case,
            signals=signals,
            decision=decision,
            slot=slot,
            retrieved_rules=retrieved_rules,
            support_evidence=support_evidence,
            policy_rules=policy_rules,
            deep_slot_reviewer=deep_slot_reviewer,
        )
        all_candidates.extend(slot_candidates)

    findings = _merge_candidates(all_candidates, max_findings=max_findings)
    historical_hits = [candidate.historical_overlap for candidate in all_candidates if candidate.historical_overlap]

    return ReviewResult(
        pr_id=case.pr_id,
        mode=case.mode,
        deep_review_mode=(
            deep_review_mode
            if deep_slot_reviewer is not None or deep_review_mode == "heuristic"
            else "heuristic_fallback"
        ),
        routing=routing,
        candidates=all_candidates,
        findings=findings,
        support_evidence=all_support_evidence,
        historical_thread_hits=historical_hits,
    )


def review_case_from_paths(
    *,
    repo_root: Path,
    pr_json_path: Path,
    pr_diff_path: Path,
    mode: str = "dataset",
    max_findings: int = 12,
    enable_leansearch: bool = True,
    deep_review_mode: str = "hybrid",
    deep_review_model: str | None = None,
    deep_review_base_url: str | None = None,
    deep_review_reasoning_effort: str | None = None,
) -> tuple[PRReviewCase, ReviewResult]:
    """Convenience entrypoint for dataset-style reviewer execution."""
    case = load_review_case_from_paths(pr_json_path, pr_diff_path, mode=mode)
    result = review_case(
        case,
        repo_root=repo_root,
        max_findings=max_findings,
        enable_leansearch=enable_leansearch,
        deep_review_mode=deep_review_mode,
        deep_review_model=deep_review_model,
        deep_review_base_url=deep_review_base_url,
        deep_review_reasoning_effort=deep_review_reasoning_effort,
    )
    return case, result
