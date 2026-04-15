"""Frozen manifests for the Mathlib rule library."""

from __future__ import annotations

SCHEMA_VERSION = "rulelib-v0"

SOURCE_DOCUMENTS = [
    {
        "source_key": "mathlib_official_style",
        "display_name": "Mathlib Official Style",
        "source_layer": "official",
        "object_kind": "review_rule",
        "path": "/volume/rhxie/tongwen-research/mathlib-official/style.md",
        "notes": "Official Mathlib style guide and baseline normative source.",
    },
    {
        "source_key": "mathlib_style_quickref",
        "display_name": "Mathlib Style Quick Reference",
        "source_layer": "official_supplement",
        "object_kind": "review_rule",
        "path": (
            "/volume/rhxie/tongwen-research/lean4-skills/plugins/lean4/skills/"
            "lean4/references/mathlib-style.md"
        ),
        "notes": "Operational quick reference for Lean/Mathlib style checks.",
    },
    {
        "source_key": "mathlib_conventions",
        "display_name": "Mathlib Conventions",
        "source_layer": "mined",
        "object_kind": "review_rule",
        "path": "/volume/rhxie/tongwen-research/mathlib-conventions",
        "notes": "Mined conventions from PR reviews and Zulip with frequencies.",
    },
    {
        "source_key": "mathlib_taste",
        "display_name": "Mathlib Taste",
        "source_layer": "curated",
        "object_kind": "review_rule",
        "path": "/volume/rhxie/tongwen-research/mathlib-taste",
        "notes": "Curated first-pass rule library with official and empirical sections.",
    },
    {
        "source_key": "mathlib_guide",
        "display_name": "Mathlib Integration Guide",
        "source_layer": "workflow",
        "object_kind": "support_rule",
        "path": (
            "/volume/rhxie/tongwen-research/lean4-skills/plugins/lean4/skills/"
            "lean4/references/mathlib-guide.md"
        ),
        "notes": "Search-before-prove workflow and API discovery guidance.",
    },
    {
        "source_key": "agent_b_prompt",
        "display_name": "Agent B Prompt Core",
        "source_layer": "policy",
        "object_kind": "policy_rule",
        "path": "/volume/rhxie/tongwen-research/mathlib-prompt/agent_b_prompt.core.txt",
        "notes": "High-level abstraction and source/core/bridge review policy.",
    },
]

REVIEW_ANGLES = [
    {
        "angle_key": "surface_style",
        "display_name": "Surface Style",
        "order_index": 1,
        "summary": "Whitespace, line width, delimiters, by/calc/fun surface syntax rules.",
    },
    {
        "angle_key": "naming",
        "display_name": "Naming",
        "order_index": 2,
        "summary": "Declaration names, token order, family consistency, naming predictability.",
    },
    {
        "angle_key": "documentation",
        "display_name": "Documentation",
        "order_index": 3,
        "summary": "Module docs, declaration docstrings, comments and reference formatting.",
    },
    {
        "angle_key": "file_import_namespace_home",
        "display_name": "File / Import / Namespace / Home",
        "order_index": 4,
        "summary": "Canonical home, imports, namespace placement and file-level organization.",
    },
    {
        "angle_key": "proof_structure",
        "display_name": "Proof Structure",
        "order_index": 5,
        "summary": "Proof skeleton, helper lemmas, induction shape, have/let/suffices structure.",
    },
    {
        "angle_key": "tactic_choice",
        "display_name": "Tactic Choice",
        "order_index": 6,
        "summary": "Choice of tactics and automation discipline independent of proof skeleton.",
    },
    {
        "angle_key": "simp_rewrite_normal_form",
        "display_name": "Simp / Rewrite / Normal Form",
        "order_index": 7,
        "summary": "simp/rw usage, normal forms, rewrite direction, canonical simplification targets.",
    },
    {
        "angle_key": "generalization_hypothesis_strength",
        "display_name": "Generalization / Hypothesis Strength",
        "order_index": 8,
        "summary": "Weakest assumptions, theorem generality, special vs general statement choices.",
    },
    {
        "angle_key": "typeclass_instance_design",
        "display_name": "Typeclass / Instance Design",
        "order_index": 9,
        "summary": "Typeclass assumptions, instance coherence, priority and inference behavior.",
    },
    {
        "angle_key": "existing_api_reuse_search",
        "display_name": "Existing API Reuse / Search",
        "order_index": 10,
        "summary": "Reuse before reproving, existing theorem lookup, import verification workflow.",
    },
    {
        "angle_key": "public_api_shape",
        "display_name": "Public API Shape",
        "order_index": 11,
        "summary": "Companion lemmas, public surface ergonomics, visible API completeness.",
    },
    {
        "angle_key": "abstraction_ownership_source_core_bridge",
        "display_name": "Abstraction / Ownership / Source-Core-Bridge",
        "order_index": 12,
        "summary": "Owner abstraction, source-facing vs canonical vs bridge, recursive vs packaging.",
    },
    {
        "angle_key": "performance_transparency",
        "display_name": "Performance / Transparency",
        "order_index": 13,
        "summary": "Transparency, reducibility, expensive automation, performance-sensitive choices.",
    },
    {
        "angle_key": "deprecation_porting_compatibility",
        "display_name": "Deprecation / Porting / Compatibility",
        "order_index": 14,
        "summary": "Deprecated aliases, porting notes, compatibility and rename discipline.",
    },
    {
        "angle_key": "meta_automation_pr_hygiene",
        "display_name": "Meta / Automation / PR Hygiene",
        "order_index": 15,
        "summary": "Meta code conventions, automation glue, PR split and review hygiene.",
    },
]

CLASSIFICATION_AXES = [
    {
        "axis_key": "object_kind",
        "display_name": "Object Kind",
        "description": "Top-level object family used to separate review, support and policy items.",
    },
    {
        "axis_key": "source_layer",
        "display_name": "Source Layer",
        "description": "Evidence and authority layer of a rule or source document.",
    },
    {
        "axis_key": "action_intent",
        "display_name": "Action Intent",
        "description": "Primary directive encoded by a rule.",
    },
    {
        "axis_key": "target_scope",
        "display_name": "Target Scope",
        "description": "Main object level where the rule applies.",
    },
    {
        "axis_key": "domain_scope",
        "display_name": "Domain Scope",
        "description": "Mathlib/Lean subdomain where the rule applies.",
    },
    {
        "axis_key": "execution_class",
        "display_name": "Execution Class",
        "description": "Downstream delivery class for reviewer/modifier consumption.",
    },
]

OBJECT_KINDS = [
    {
        "value_key": "review_rule",
        "display_name": "Review Rule",
        "description": "Ordinary reviewer-facing rule.",
    },
    {
        "value_key": "support_rule",
        "display_name": "Support Rule",
        "description": "Workflow, search or validation guidance used by support services.",
    },
    {
        "value_key": "policy_rule",
        "display_name": "Policy Rule",
        "description": "High-level review policy or acceptance constraint.",
    },
]

SOURCE_LAYERS = [
    {
        "value_key": "official",
        "display_name": "Official",
        "description": "Directly authoritative Mathlib normative source.",
    },
    {
        "value_key": "official_supplement",
        "display_name": "Official Supplement",
        "description": "Operational supplement aligned with official style.",
    },
    {
        "value_key": "mined",
        "display_name": "Mined",
        "description": "Rule extracted from PR review and Zulip evidence.",
    },
    {
        "value_key": "curated",
        "display_name": "Curated",
        "description": "Human-curated Mathlib taste and empirical practice source.",
    },
    {
        "value_key": "workflow",
        "display_name": "Workflow",
        "description": "Search and operational guidance layer.",
    },
    {
        "value_key": "policy",
        "display_name": "Policy",
        "description": "High-level review and refactor policy layer.",
    },
]

ACTION_INTENTS = [
    {
        "value_key": "require",
        "display_name": "Require",
        "description": "Hard requirement.",
    },
    {
        "value_key": "prefer",
        "display_name": "Prefer",
        "description": "Soft preference toward a style or structure.",
    },
    {
        "value_key": "avoid",
        "display_name": "Avoid",
        "description": "Discourage a pattern.",
    },
    {
        "value_key": "use_when",
        "display_name": "Use When",
        "description": "Conditionally recommended action.",
    },
    {
        "value_key": "search_before",
        "display_name": "Search Before",
        "description": "Search or verify before introducing new code.",
    },
    {
        "value_key": "preserve",
        "display_name": "Preserve",
        "description": "Preserve a semantic or structural property.",
    },
    {
        "value_key": "separate",
        "display_name": "Separate",
        "description": "Keep concerns or layers separate.",
    },
    {
        "value_key": "validate",
        "display_name": "Validate",
        "description": "Run an explicit validation step before acceptance.",
    },
]

TARGET_SCOPES = [
    {"value_key": "file", "display_name": "File", "description": "Applies at whole-file level."},
    {
        "value_key": "import_block",
        "display_name": "Import Block",
        "description": "Applies to imports or file dependency declarations.",
    },
    {
        "value_key": "namespace_block",
        "display_name": "Namespace Block",
        "description": "Applies to namespace or section organization.",
    },
    {
        "value_key": "declaration_header",
        "display_name": "Declaration Header",
        "description": "Applies to declaration statement, binders or signature.",
    },
    {
        "value_key": "declaration_body",
        "display_name": "Declaration Body",
        "description": "Applies to definition or theorem body outside fine proof structure.",
    },
    {
        "value_key": "proof_block",
        "display_name": "Proof Block",
        "description": "Applies to proof implementation details.",
    },
    {
        "value_key": "instance_decl",
        "display_name": "Instance Declaration",
        "description": "Applies to instance-level declarations and related class machinery.",
    },
    {
        "value_key": "public_api_surface",
        "display_name": "Public API Surface",
        "description": "Applies to exposed API shape and companion declarations.",
    },
    {
        "value_key": "pr_level",
        "display_name": "PR Level",
        "description": "Applies at pull request or change-set level.",
    },
]

DOMAIN_SCOPES = [
    {"value_key": "general", "display_name": "General", "description": "General Mathlib/Lean rule."},
    {"value_key": "algebra", "display_name": "Algebra", "description": "Algebraic structures and lemmas."},
    {"value_key": "order", "display_name": "Order", "description": "Order and lattice related rules."},
    {"value_key": "topology", "display_name": "Topology", "description": "Topology related rules."},
    {"value_key": "analysis", "display_name": "Analysis", "description": "Analysis related rules."},
    {
        "value_key": "measure_theory",
        "display_name": "Measure Theory",
        "description": "Measure theory specific rules.",
    },
    {
        "value_key": "probability",
        "display_name": "Probability",
        "description": "Probability and stochastic rules.",
    },
    {
        "value_key": "category_theory",
        "display_name": "Category Theory",
        "description": "Category theoretic API and proof rules.",
    },
    {"value_key": "logic", "display_name": "Logic", "description": "Logic and proof-theoretic rules."},
    {"value_key": "data", "display_name": "Data", "description": "Data-structure and combinator rules."},
    {
        "value_key": "metaprogramming",
        "display_name": "Metaprogramming",
        "description": "Lean meta/programming rules.",
    },
    {"value_key": "porting", "display_name": "Porting", "description": "Lean 3 -> 4 and compatibility rules."},
    {"value_key": "automation", "display_name": "Automation", "description": "Automation and tooling rules."},
]

EXECUTION_CLASSES = [
    {
        "value_key": "reviewer_only",
        "display_name": "Reviewer Only",
        "description": "Visible to reviewer agents but not modifier agents.",
    },
    {
        "value_key": "support_only",
        "display_name": "Support Only",
        "description": "Visible only to support services and not surfaced as direct findings.",
    },
    {
        "value_key": "policy_only",
        "display_name": "Policy Only",
        "description": "Visible only to policy-level checks or validators.",
    },
    {
        "value_key": "safe_fix",
        "display_name": "Safe Fix",
        "description": "Eligible for direct mechanical fixes with validation.",
    },
    {
        "value_key": "guarded_fix",
        "display_name": "Guarded Fix",
        "description": "Eligible for patch generation but requires human confirmation.",
    },
    {
        "value_key": "manual_only",
        "display_name": "Manual Only",
        "description": "Can only produce suggestions and not automatic patches.",
    },
]

ANGLE_BY_KEY = {item["angle_key"]: item for item in REVIEW_ANGLES}


def _slot(slot_key: str, display_name: str, angle_keys: list[str]) -> dict[str, object]:
    return {
        "slot_key": slot_key,
        "display_name": display_name,
        "angle_keys": angle_keys,
    }


PACK_TEMPLATES = [
    {
        "pack_key": "scalpel_15_default",
        "consumer": "reviewer",
        "display_name": "15 Scalpel Default",
        "description": "One reviewer scalpel slot per frozen review angle.",
        "slots": [
            _slot(item["angle_key"], item["display_name"], [item["angle_key"]]) for item in REVIEW_ANGLES
        ],
    },
    {
        "pack_key": "scalpel_13_default",
        "consumer": "reviewer",
        "display_name": "13 Scalpel Default",
        "description": "Combines proof structure+tactic choice and deprecation+meta hygiene.",
        "slots": [
            _slot("surface_style", "Surface Style", ["surface_style"]),
            _slot("naming", "Naming", ["naming"]),
            _slot("documentation", "Documentation", ["documentation"]),
            _slot("file_import_namespace_home", "File / Import / Namespace / Home", ["file_import_namespace_home"]),
            _slot("proof_work", "Proof Work", ["proof_structure", "tactic_choice"]),
            _slot("simp_rewrite_normal_form", "Simp / Rewrite / Normal Form", ["simp_rewrite_normal_form"]),
            _slot("generalization_hypothesis_strength", "Generalization / Hypothesis Strength", ["generalization_hypothesis_strength"]),
            _slot("typeclass_instance_design", "Typeclass / Instance Design", ["typeclass_instance_design"]),
            _slot("existing_api_reuse_search", "Existing API Reuse / Search", ["existing_api_reuse_search"]),
            _slot("public_api_shape", "Public API Shape", ["public_api_shape"]),
            _slot("abstraction_ownership_source_core_bridge", "Abstraction / Ownership / Source-Core-Bridge", ["abstraction_ownership_source_core_bridge"]),
            _slot("performance_transparency", "Performance / Transparency", ["performance_transparency"]),
            _slot("compat_meta", "Deprecation / Porting / Meta / Hygiene", ["deprecation_porting_compatibility", "meta_automation_pr_hygiene"]),
        ],
    },
    {
        "pack_key": "scalpel_12_default",
        "consumer": "reviewer",
        "display_name": "12 Scalpel Default",
        "description": (
            "Combines proof structure+tactic choice, deprecation+meta hygiene, and public API shape+performance."
        ),
        "slots": [
            _slot("surface_style", "Surface Style", ["surface_style"]),
            _slot("naming", "Naming", ["naming"]),
            _slot("documentation", "Documentation", ["documentation"]),
            _slot("file_import_namespace_home", "File / Import / Namespace / Home", ["file_import_namespace_home"]),
            _slot("proof_work", "Proof Work", ["proof_structure", "tactic_choice"]),
            _slot("simp_rewrite_normal_form", "Simp / Rewrite / Normal Form", ["simp_rewrite_normal_form"]),
            _slot("generalization_hypothesis_strength", "Generalization / Hypothesis Strength", ["generalization_hypothesis_strength"]),
            _slot("typeclass_instance_design", "Typeclass / Instance Design", ["typeclass_instance_design"]),
            _slot("existing_api_reuse_search", "Existing API Reuse / Search", ["existing_api_reuse_search"]),
            _slot("api_perf", "Public API / Performance", ["public_api_shape", "performance_transparency"]),
            _slot("abstraction_ownership_source_core_bridge", "Abstraction / Ownership / Source-Core-Bridge", ["abstraction_ownership_source_core_bridge"]),
            _slot("compat_meta", "Deprecation / Porting / Meta / Hygiene", ["deprecation_porting_compatibility", "meta_automation_pr_hygiene"]),
        ],
    },
    {
        "pack_key": "scalpel_10_default",
        "consumer": "reviewer",
        "display_name": "10 Scalpel Default",
        "description": "Compact reviewer pack by combining neighboring review angles.",
        "slots": [
            _slot("surface_style", "Surface Style", ["surface_style"]),
            _slot("naming", "Naming", ["naming"]),
            _slot("documentation", "Documentation", ["documentation"]),
            _slot("file_import_namespace_home", "File / Import / Namespace / Home", ["file_import_namespace_home"]),
            _slot("proof_rewrite", "Proof / Tactic / Simp", ["proof_structure", "tactic_choice", "simp_rewrite_normal_form"]),
            _slot("generality_typeclass", "Generalization / Typeclass", ["generalization_hypothesis_strength", "typeclass_instance_design"]),
            _slot("existing_api_reuse_search", "Existing API Reuse / Search", ["existing_api_reuse_search"]),
            _slot("api_ownership", "Public API / Ownership", ["public_api_shape", "abstraction_ownership_source_core_bridge"]),
            _slot("performance_transparency", "Performance / Transparency", ["performance_transparency"]),
            _slot("compat_meta", "Deprecation / Porting / Meta / Hygiene", ["deprecation_porting_compatibility", "meta_automation_pr_hygiene"]),
        ],
    },
]
