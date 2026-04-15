# Mathlib Review Agent — Architecture Design

> **Status:** Draft v1.0
> **Date:** 2026-04-14
> **Author:** Architecture Design (subagent)

---

## Table of Contents

1. [Overall System Architecture](#1-overall-system-architecture)
2. [Rule KB Schema and Extraction Strategy](#2-rule-kb-schema-and-extraction-strategy)
3. [Scalpel Agent Design](#3-scalpel-agent-design)
4. [Orchestrator Design](#4-orchestrator-design)
5. [Auto-Edit Pipeline](#5-auto-edit-pipeline)
6. [Conflict Resolution Policy](#6-conflict-resolution-policy)
7. [Output Format](#7-output-format)
8. [Implementation Roadmap](#8-implementation-roadmap)

---

## 1. Overall System Architecture

### 1.1 High-Level Pipeline

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                           MATHLIB REVIEW AGENT SYSTEM                            │
└─────────────────────────────────────────────────────────────────────────────────┘
                                      │
                                      ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│  EXTERNAL INPUTS                                                                  │
│  ┌──────────────────┐    ┌──────────────────┐    ┌──────────────────┐          │
│  │  GitHub PR Webhook│    │  Manual Diff Push │    │  Lean File Upload│          │
│  └────────┬─────────┘    └────────┬─────────┘    └────────┬─────────┘          │
└───────────┼───────────────────────┼───────────────────────┼───────────────────────┘
            │                       │                       │
            └───────────────────────┼───────────────────────┘
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│  PR INTAKE & CONTEXT LAYER                                                         │
│  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐  ┌────────────────┐  │
│  │ Diff Parser    │  │ PR Metadata    │  │ File Topology  │  │ Import Graph   │  │
│  │ - unified diff │  │   Extractor    │  │   Analyzer     │  │   Resolver     │  │
│  │ - changed files│  │ - PR type      │  │ - file families│  │ - import chain │  │
│  │ - hunk headers │  │ - PR size      │  │ - namespace map │  │ - Mathlib path │  │
│  │ - line numbers │  │ - labels       │  │ - canonical home│  │ - scope depth  │  │
│  └───────┬────────┘  └───────┬────────┘  └───────┬────────┘  └───────┬────────┘  │
└──────────┼───────────────────┼───────────────────┼───────────────────┼───────────┘
           │                   │                   │                   │
           └───────────────────┼───────────────────┘                   │
                               ▼                                       │
                    ┌────────────────────────┐                        │
                    │   PR PROFILE BUNDLE   │◄───────────────────────┘
                    │  (Shared Context Bus) │
                    └───────────┬────────────┘
                                │
        ┌───────────────────────┼───────────────────────┐
        │                       ▼                       │
        │         ┌────────────────────────┐          │
        │         │     ORCHESTRATOR       │          │
        │         │  (Scalpel Activation   │          │
        │         │   + Finding Router)    │          │
        │         └───────────┬────────────┘          │
        │                     │                       │
        ▼                     ▼                       ▼
┌───────────────┐  ┌─────────────────┐  ┌─────────────────────────┐
│ Scalpel [1..N]│  │ Scalpel [1..N]  │  │ Scalpel [1..N]          │
│  Naming       │  │  API Design     │  │  Typeclass Design       │
│  (activated   │  │  (activated     │  │  (activated only when   │
│   always)     │  │   always)       │  │   typeclass changes     │
│               │  │                 │  │   detected)             │
└───────┬───────┘  └───────┬─────────┘  └──────────┬──────────────┘
        │                  │                       │
        └──────────────────┴───────────────────────┘
                            │
                            ▼
              ┌─────────────────────────────┐
              │   FINDING AGGREGATOR       │
              │  - Deduplication            │
              │  - Conflict Detection       │
              │  - Severity Ranking         │
              │  - Confidence Sorting       │
              └─────────────┬───────────────┘
                            │
            ┌───────────────┴───────────────┐
            ▼                               ▼
┌─────────────────────────┐   ┌─────────────────────────┐
│  AUTO-EDIT PIPELINE     │   │  OUTPUT FORMATTER       │
│  (Hard rules only,      │   │  (Structured JSON +      │
│   confidence ≥ 0.9)     │   │   GitHub comment format)│
│                         │   │                         │
│  ┌──────────────────┐   │   └───────────┬─────────────┘
│  │ Fix Generator   │   │               │
│  │ (precise edits  │   │               ▼
│  │  via AST diff)  │   │   ┌─────────────────────────┐
│  └───────┬─────────┘   │   │  REVIEW OUTPUT          │
│          ▼             │   │  ┌───────────────────┐   │
│  ┌──────────────────┐   │   │  │ Rule-grounded     │   │
│  │ Fix Validator   │   │   │  │ review comments   │   │
│  │ (Lean compiler  │   │   │  │ per finding        │   │
│  │  + test suite)  │   │   │  └───────────────────┘   │
│  └───────┬─────────┘   │   │  ┌───────────────────┐   │
│          │             │   │  │ Auto-fix PR (opt) │   │
│          ▼             │   │  └───────────────────┘   │
│  ┌──────────────────┐   │   └─────────────────────────┘
│  │ Fix Applicator   │   │
│  │ (PR branch push) │   │
│  └──────────────────┘   │
└─────────────────────────┘
```

### 1.2 Component Descriptions

| Component | Responsibility | Language/Stack |
|---|---|---|
| **PR Intake** | Normalize heterogeneous inputs (webhook, diff, file) into a unified diff structure | Python 3.11+ (adapter pattern) |
| **Diff Parser** | Parse unified diff format, extract hunk boundaries, line numbers, file paths | Python (difflib + custom hunk parser) |
| **PR Metadata Extractor** | Read GitHub PR metadata (labels, description, size, type) via GitHub API | Python + ghapi or PyGithub |
| **File Topology Analyzer** | Map changed files to Mathlib directory structure, identify canonical homes, namespace hierarchies | Python (tree walking) |
| **Import Graph Resolver** | Resolve import chains for changed files; identify which Mathlib subpackages are affected | Python + TOML parser |
| **PR Profile Bundle** | Encapsulates all context needed by scalpel agents (shared, immutable during review) | Pydantic dataclass |
| **Orchestrator** | Analyzes PR profile → decides which scalpels activate → routes findings | Python (rule engine + priority queue) |
| **Scalpel Agents (×12)** | Each focuses on one L1 category; reads relevant rules from KB; produces structured findings | Python + LLM (GPT-4o or Claude 3.5) |
| **Rule KB** | SQLite database + optional in-memory cache; stores all unified rules with full metadata | SQLite + JSON blobs |
| **Finding Aggregator** | Deduplicates, ranks, detects conflicts across scalpel findings | Python |
| **Auto-Edit Pipeline** | For Hard rules with confidence ≥ 0.9: generates AST-level edits, validates via Lean compiler | Python + Tree-sitter Lean AST |
| **Output Formatter** | Converts findings into GitHub PR comment format (Markdown) and structured JSON | Python (Jinja2 templates) |

### 1.3 Communication Pattern

**Synchronous via shared PR Profile Bundle** (no message bus for MVP):
- The orchestrator passes a read-only `PRProfile` object to each activated scalpel
- Scalpels write findings to a shared `FindingSet` (thread-safe Python list with dedup index)
- The aggregator runs after all scalpels complete

**Reason:** This avoids distributed system complexity (Kafka, Redis) for MVP. All state flows through the Python process. For production scale (100+ PRs/day), we would migrate to an async task queue (Celery or Temporal), but that is out of scope for the initial design.

---

## 2. Rule KB Schema and Extraction Strategy

### 2.1 Unified Rule Schema (JSON)

```json
{
  "id": "string (unique, e.g., NAMING-001, NAMING-002, ...)",
  "l1_category": "string (one of 12 L1 categories)",
  "l2_category": "string (fine-grained subcategory within L1)",
  "title": "string (≤ 80 chars, imperative mood, e.g., 'Use snake_case for theorem names')",
  "body": "string (full rule text, ≥ 1 paragraph recommended)",
  "source_docs": [
    {
      "source_id": "string (mathlib-conventions | mathlib-taste | mathlib-style | mathlib-guide | mathlib-official/style | mathlib-taste-loop | mathlib-prompt/agent_b)",
      "source_rule_id": "string (original ID in source, if any)",
      "source_url": "string (file path or URL)",
      "extracted_text": "string (verbatim excerpt from source)",
      "extraction_method": "string (manual | heuristic | llm-classified)",
      "extraction_date": "ISO8601 date string"
    }
  ],
  "confidence_level": "string (hard | soft | taste)",
  "confidence_evidence": {
    "level": "integer (1-3, maps to hard=3, soft=2, taste=1)",
    "justification": "string (why this confidence level was assigned)"
  },
  "auto_fixable": "boolean",
  "auto_fix_spec": {
    "mechanism": "string (regex-replace | ast-rewrite | template | none)",
    "fix_template": "string (optional template for the fix)",
    "validation_required": "boolean",
    "validation_method": "string (compiler | test-suite | manual)"
  },
  "applicability": {
    "trigger": "string (any | new_public_theorem | typeclass_instance | import_change | ...)",
    "declaration_types": ["string (theorem | def | lemma | instance | ..., or empty for all)"],
    "pr_types": ["string (feature | refactor | porting | mechanical_cleanup | hotfix)"],
    "not_for": ["string (conditions that suppress this rule)"]
  },
  "requires_context": {
    "codebase_search": "boolean (needs to search existing lemmas/API)",
    "proof_analysis": "boolean (needs to inspect proof structure)",
    "import_graph": "boolean (needs import chain analysis)",
    "none": "boolean (purely syntactic, no context needed)"
  },
  "examples": {
    "good": "string (code that complies)",
    "bad": "string (code that violates the rule)"
  },
  "severity": "string (high | medium | low)",
  "severity_justification": "string (why this severity level)",
  "related_rules": ["string (other rule IDs that interact with or conflict with this one)"],
  "tags": ["string (searchable keywords)"],
  "mathlib_version": "string (e.g., 'v4', 'v3', 'any')",
  "status": "string (active | deprecated | superseded)",
  "deprecation_note": "string (if deprecated, what replaced it)"
}
```

### 2.2 Source-to-Schema Extraction Strategy

Each of the 7 sources requires a different extraction approach. We define a per-source extractor, then run a **cross-source deduplication and merging** pass.

#### Source 1: `/volume/rhxie/tongwen-research/mathlib-conventions` (792 rules, frequency-ranked, NEW/EXTENDS/COVERED)

**Source characteristics:**
- Already structured with 14 categories
- Frequency ranking provides implicit confidence signal (frequently triggered = higher confidence)
- NEW/EXTENDS/COVERED status indicates maturity

**Extraction approach: Semi-structured parsing + LLM classification**

1. Parse the raw convention files (likely Markdown or structured text)
2. For each rule block, extract: title, body, category, frequency rank, status tag
3. Map the 14 source categories → 12 L1 categories (some will merge, e.g., "notation" → API Design + Naming)
4. Assign initial confidence: `COVERED` + high frequency → `hard`; `EXTENDS` → `soft`; `NEW` → `taste`
5. Validate mapping coverage; flag rules that don't fit any L1 category for manual triage

**Reason:** This source is the richest and most reviewed, so it becomes the backbone of the KB. The frequency ranking is a strong proxy for confidence because rules that appear frequently in actual reviews have proven applicability.

#### Source 2: `/volume/rhxie/tongwen-research/mathlib-taste` (Official vs. empirical, PROJECT methodology)

**Source characteristics:**
- Explicitly distinguishes "official" rules from "empirical" ones
- PROJECT methodology section adds meta-level guidance

**Extraction approach: Two-pass extraction**

1. **Official rules pass:** Rules explicitly labeled "official" → `hard` or `soft` depending on specificity
2. **Empirical rules pass:** Rules labeled "empirical" or "taste" → `taste` confidence
3. PROJECT methodology items → stored as special `meta-rule` entries (applicability = `pr_process`)
4. Each entry tagged with official/empirical flag

**Reason:** Explicit labeling in this source means we don't need LLM inference to determine confidence; we trust the source's own classification.

#### Source 3: `lean4-skills/.../mathlib-style.md` (Style quick-ref)

**Source characteristics:**
- Concise, actionable items (file structure, naming, formatting, hygiene, line width, by/calc style)
- Highly specific, checkable rules

**Extraction approach: Direct structured extraction**

1. Parse as Markdown with clear section headers → each header = one L2 category
2. Bullet points under each header → candidate rules
3. For each bullet: if it has a precise criterion (e.g., "line width ≤ 100") → `hard`; if it describes a preference → `soft`
4. `auto_fixable` = true for regex-checkable items (line width, case conventions, import ordering)

**Reason:** This source is deliberately terse and prescriptive, making it the most机械化 (mechanizable) of the taste sources. Its rules are specific enough to be machine-checkable.

#### Source 4: `lean4-skills/.../mathlib-guide.md` (Search before prove workflow)

**Source characteristics:**
- Procedural guidance, not code style
- Focuses on workflow (loogle search, import verification)

**Extraction approach: Process as guidance rules**

1. Each workflow step → a `soft` rule with `applicability.trigger = "new_public_theorem"`
2. "Search before prove" items → `soft` with `requires_context.codebase_search = true`
3. Import verification items → `hard` (can be automatically checked)

**Reason:** This source encodes process knowledge, not code style. Process rules cannot be auto-fixed but provide important contextual flags (e.g., "did you search loogle before adding this lemma?").

#### Source 5: `/volume/rhxie/tongwen-research/mathlib-official/style.md` (Official style guide)

**Source characteristics:**
- Authoritative reference maintained by Mathlib leadership
- Covers: formatting, proofs, API design, performance, deprecation

**Extraction approach: Authoritative structured extraction**

1. Parse section headers to map to L1 categories
2. Rules in this source → `hard` if checkable, `soft` if judgment-dependent
3. Deprecation-related rules from this source → `hard` (official policy)
4. Performance-related rules → `hard` or `soft` depending on measurability

**Reason:** This is the authoritative Mathlib source, so its rules get the benefit of the doubt on confidence. Rules here are assumed `hard` unless explicitly labeled as preferences.

#### Source 6: `mathlib-taste-loop/artifacts/SKILL.md` (440 rules from iterative training)

**Source characteristics:**
- Auto-generated from reviewer-in-the-loop training
- 8 categories (may not align perfectly with our 12)

**Extraction approach: LLM-assisted category mapping**

1. Load all 440 rules
2. For each rule, use LLM to classify into L1 + L2 categories
3. Assign `taste` confidence unless rule has clear checkable criterion
4. Deduplicate against existing rules from Sources 1–5; merge if near-duplicate found

**Reason:** Auto-generated rules have higher noise risk. LLM classification is needed to fit them into our 12-category schema. Deduplication against authoritative sources prevents dilution.

#### Source 7: `mathlib-prompt/agent_b_prompt.core.txt` (Hard rules for abstraction/refactor)

**Source characteristics:**
- Contains precise hard rules for abstraction and refactor review
- Source/core/bridge triage guidance
- "Recursive > packaging" principle

**Extraction approach: Direct parsing (this is already prompt text, so extraction is straightforward)**

1. Parse for bullet points and numbered items
2. Extract hard rules verbatim → `hard` confidence
3. Soft guidance → `soft` confidence
4. These rules should map primarily to L1 category **Abstraction & Refactor** (category 12), with some to **API Design** (category 4)

**Reason:** This source is specifically about hard rules for one category, making it highly targeted. The "recursive > packaging" rule is a high-value, high-confidence principle that should drive category 12 heavily.

### 2.3 Cross-Source Deduplication and Merging

After individual extraction, a **cross-source dedup pass** runs:

1. **Title similarity check:** Compute string similarity (Jaccard on word tokens) between rule titles; if similarity > 0.7, flag as potential duplicate
2. **Body embedding check:** Compute embeddings for rule bodies; if cosine similarity > 0.85, flag as duplicate
3. **Merge strategy:** Keep the rule with higher confidence level; if equal, prefer Source 5 (official) > Source 1 (conventions) > Source 3 (style) > others
4. **Conflict detection:** Rules with same L1+L2 category but opposite directives → flag for manual resolution

**Result:** Each rule in the KB has exactly one canonical entry, with a `source_docs` array listing all sources that contributed to it.

### 2.4 L1/L2 Category Mapping Reference

| L1 Category | Primary Sources | Typical L2 Subcategories |
|---|---|---|
| 1. Naming | S1, S3, S5 | identifier_case, token_order, family_consistency, protected_usage, shadowing |
| 2. Proof Tactics | S1, S3, S5 | simp_usage, calc_style, refine_vs_apply, have_let_letI, cases_obtain, automation_restraint |
| 3. Generalization | S1, S2, S7 | hypothesis_minimization, weakest_typeclass, generalization_timing, proof_only_locals |
| 4. API Design | S1, S5, S7 | reuse_existing, abstraction_layers, defeq_abuse, transparency, notation_consistency |
| 5. Documentation | S1, S3, S5 | docstrings, module_docs, comment_vs_history, notation_formatting |
| 6. File & Import | S1, S3, S4, S5 | canonical_home, import_precision, namespace_structure, file_organization |
| 7. Deprecation & Porting | S1, S5 | deprecated_style, align_directive, porting_notes, six_month_window |
| 8. Performance & Transparency | S1, S5 | simp_scope, abbrev_vs_def, benchmark_awareness, transparency_levels |
| 9. Normal Forms & Rewrite | S1, S3 | rewrite_direction, simp_normal_form, erw_avoidance, calc_structure |
| 10. Typeclass Design | S1, S5 | instance_priority, coherent_instances, weakest_sufficient_assumptions |
| 11. PR Process & Hygiene | S2, S4 | pr_size, atomic_commits, move_only_vs_semantic, ci_labels |
| 12. Abstraction & Refactor | S1, S7 | source_core_bridge_triage, recursive_vs_packaging, no_gratuitous_wrappers |

---

## 3. Scalpel Agent Design

Each scalpel is an autonomous analysis unit focused on one L1 category. All 12 scalpels share a common interface but specialize their rule retrieval and analysis strategy.

### 3.1 Common Scalpel Interface

```python
@dataclass
class ScalperInput:
    pr_profile: PRProfile          # Shared PR context bundle
    category: str                  # L1 category name
    rules: List[Rule]              # Rules retrieved for this category
    llm_client: LLMClient          # Configured LLM client

@dataclass
class ScalperOutput:
    category: str
    findings: List[Finding]
    skipped_reasons: List[str]     # Why certain rules weren't applied
    processing_time_ms: int
    model_used: str
    error: Optional[str]

@dataclass
class Finding:
    rule_id: str
    location: FindingLocation
    severity: str                  # high | medium | low
    confidence: float              # 0.0–1.0
    confidence_level: str          # hard | soft | taste
    explanation: str               # Why the rule was triggered
    auto_fix: Optional[AutoFix]    # None if not auto-fixable
    snippet: str                   # The offending code snippet
    related_rules: List[str]
```

### 3.2 Scalpel-by-Scalpel Design

#### Scalpel 1: Naming

**Purpose:** Flag identifier naming violations (snake_case theorems, CamelCase types, etc.)

**Exact Inputs:**
- `PRProfile.diff_files`: list of changed Lean files with hunk-level diffs
- `PRProfile.new_declarations`: declarations added in this PR (from diff header analysis)
- Rules filtered to `l1_category = "Naming"`

**Rule Retrieval:**
```sql
SELECT * FROM rules
WHERE l1_category = 'Naming'
  AND (applicability->>'trigger' IN ('any', 'new_public_theorem', 'declaration_change')
       OR applicability->>'trigger' IS NULL)
ORDER BY
  CASE confidence_level
    WHEN 'hard' THEN 1
    WHEN 'soft' THEN 2
    WHEN 'taste' THEN 3
  END,
  severity = 'high' DESC,
  severity = 'medium' DESC
```

**Analysis Strategy:**
1. For each new declaration, extract the identifier
2. Apply regex-based case pattern matching against rule criteria (snake_case = `[a-z][a-z0-9_]*`)
3. Check token order rules (e.g., `foo_bar_baz` vs `baz_bar_foo` family ordering)
4. For family consistency: query the KB for other declarations with the same root name; check if new identifier follows established pattern

**Confidence Scoring:**
- Hard rules (case convention violations): confidence = 1.0 if regex matches, 0.0 otherwise
- Soft rules (family consistency): confidence = 0.8 if precedent found in same file, 0.6 if found in Mathlib-wide search
- Taste rules (aesthetic preferences): confidence = 0.4 (flagged as suggestion only)

**Output Format:** Standard `ScalperOutput` with `Finding` per violation

---

#### Scalpel 2: Proof Tactics

**Purpose:** Analyze proof structure for tactical errors (over/under-use of `simp`, wrong `apply` vs `refine`, etc.)

**Exact Inputs:**
- `PRProfile.diff_files` (full file content for changed files)
- `PRProfile.proof_blocks`: AST-extracted proof terms/blocks from changed declarations
- Rules filtered to `l1_category = "Proof Tactics"`

**Rule Retrieval:** Same pattern as Naming, targeting `l1_category = 'Proof Tactics'`. Additionally filters by `requires_context.proof_analysis = true` for proof-specific rules.

**Analysis Strategy:**
1. Parse Lean files to AST (using `leanparser` or tree-sitter-lean)
2. Extract tactic sequences from proofs (commands like `simp`, `rw`, `apply`, `refine`, `exact`, `have`, `let`, `letI`, `cases`, `obtain`, `by_cases`, `induction`)
3. For each tactic, apply rule checks:
   - `simp` usage: check if `simp only [...]` is used (Hard: unnecessary full simp); check for `simp?` (Soft)
   - `calc` structure: check for chained rewrites that could be `calc`
   - `apply` vs `refine` vs `exact`: flag `exact` in the middle of a proof (taste)
   - `have` vs `let`: flag `have` for pure computation (Hard: `have` should be for proofs)
4. LLM reviews proof-level patterns for abstraction opportunities (Soft rules)

**Confidence Scoring:**
- Hard rules (checkable via AST pattern): confidence = 1.0
- Soft rules (context-dependent tactic choices): confidence = 0.7 ± 0.2 based on proof context richness
- Taste: confidence = 0.4

---

#### Scalpel 3: Generalization

**Purpose:** Detect insufficiently generalized theorems (e.g., using `Ring` when `Semiring` suffices) and overly general speculation.

**Exact Inputs:**
- `PRProfile.diff_files`
- `PRProfile.new_declarations` with their type signatures
- `PRProfile.import_graph`: resolved typeclass instances in scope
- Rules filtered to `l1_category = "Generalization"`

**Rule Retrieval:** Filter by `l1_category = 'Generalization'`. For hypothesis minimization rules, further filter to those with `requires_context.codebase_search = true`.

**Analysis Strategy:**
1. Extract type signature for each new `theorem`/`lemma`
2. For each typeclass hypothesis (e.g., `[Ring R]`), check if `Ring` is actually needed or if `Semiring` would suffice
3. Method: use the KB to check if all used theorems in the proof only require `Semiring` → if so, flag `Ring` as over-specified
4. For "don't speculate" (Soft): detect theorems that introduce unnecessary extra variables compared to similar existing lemmas

**Confidence Scoring:**
- Hard (typeclass level checking): confidence = 0.95 if Lean can confirm the weaker typeclass implies all needed properties
- Soft (hypothesis minimization): confidence = 0.75 because it requires proof analysis
- Taste: confidence = 0.4

---

#### Scalpel 4: API Design

**Purpose:** Check for API reuse, abstraction layer violations, notation consistency.

**Exact Inputs:**
- `PRProfile.diff_files`
- `PRProfile.file_topology` (canonical home analysis)
- `PRProfile.import_graph`
- Rules filtered to `l1_category = "API Design"`

**Rule Retrieval:** `l1_category = 'API Design'`. Filter to `requires_context.codebase_search` rules for reuse checks.

**Analysis Strategy:**
1. **Notation consistency:** parse file for notation declarations (` notation `); check against notation namespace registry
2. **Abstraction layers:** check if new definitions in `Mathlib` core properly go through bridge layers (if topology shows new bridge-layer definitions without proper triage)
3. **Defeq abuse:** detect `have : α := β` where `α =β` is a definitional equality that should be made explicit or use `Subtype`
4. **API reuse:** for each new non-trivial definition, search loogle/KB for existing equivalent API; if found, flag for potential reuse

**Confidence Scoring:**
- Hard (notation conflicts, layer violations): 0.95
- Soft (reuse opportunities, abstraction level): 0.7
- Taste: 0.4

---

#### Scalpel 5: Documentation

**Purpose:** Ensure new public declarations have proper docstrings, module docs are present.

**Exact Inputs:**
- `PRProfile.diff_files` (full file content)
- `PRProfile.new_public_declarations`: declarations that are both new and `export`ed or `@[export]`
- Rules filtered to `l1_category = "Documentation"`

**Rule Retrieval:** `l1_category = 'Documentation'`. Filter to `applicability->>'trigger' IN ('new_public_theorem', 'any')`.

**Analysis Strategy:**
1. For each new public declaration, check for preceding doc comment (`/- ... -/` or `--|`)
2. Module-level doc check: first line of file should be `/-! module ... -/`
3. Check doc content quality (Soft): does it describe the theorem's significance, not just restate the type?
4. Notation doc: if new notation introduced, check for doc comment explaining it

**Confidence Scoring:**
- Hard (missing docstring on public theorem): confidence = 1.0
- Soft (doc quality): confidence = 0.6 (requires LLM judgment)
- Taste: confidence = 0.3

---

#### Scalpel 6: File & Import

**Purpose:** Validate canonical home, import precision, namespace structure.

**Exact Inputs:**
- `PRProfile.diff_files` with file paths
- `PRProfile.file_topology`: which Mathlib subpackage each changed file belongs to
- `PRProfile.import_graph`: complete import chain for changed files
- Rules filtered to `l1_category = "File & Import"`

**Rule Retrieval:** `l1_category = 'File & Import'`. Filter to `requires_context.import_graph = true`.

**Analysis Strategy:**
1. **Canonical home:** for each new file, check if path matches Mathlib directory conventions (e.g., `Mathlib/Algebra/Group/Basic.lean` for basic group theory). If not, flag.
2. **Import precision:** check for `import Mathlib.All` (or equivalent barrel imports) in new files → flag as import pollution
3. **Namespace structure:** verify file path and `namespace`/`section` declarations match
4. **Import ordering:** verify imports are alphabetically ordered within a file

**Confidence Scoring:**
- Hard (canonical home violations, barrel imports): confidence = 0.95
- Soft (import ordering, namespace matching): confidence = 0.8
- Taste: confidence = 0.3

---

#### Scalpel 7: Deprecation & Porting

**Purpose:** Ensure deprecated declarations follow `@[deprecated]` style, porting notes are present.

**Exact Inputs:**
- `PRProfile.diff_files` (full content)
- `PRProfile.import_graph`
- Rules filtered to `l1_category = "Deprecation & Porting"`

**Rule Retrieval:** `l1_category = 'Deprecation & Porting'`. Apply to all PRs but especially porting PRs.

**Analysis Strategy:**
1. Detect `@[deprecated]` attributes; check for required `since` message and replacement hint
2. Detect `#align` directives; verify corresponding `@[deprecated]` is present for the old name
3. Check for porting notes (`-- Porting note:`) in files being ported from Mathlib3 to Mathlib4
4. Verify 6-month deprecation window policy (Hard: if removing a deprecated API, confirm window elapsed)

**Confidence Scoring:**
- Hard (missing `@[deprecated]` message): confidence = 1.0
- Hard (missing porting note in porting PR): confidence = 0.95
- Soft (window policy): confidence = 0.85

---

#### Scalpel 8: Performance & Transparency

**Purpose:** Flag `@[simp]` overuse, `abbrev` vs `def` misuse, transparency issues.

**Exact Inputs:**
- `PRProfile.diff_files` (full content for performance-relevant files)
- `PRProfile.new_declarations` (with attributes)
- Rules filtered to `l1_category = "Performance & Transparency"`

**Rule Retrieval:** `l1_category = 'Performance & Transparency'`.

**Analysis Strategy:**
1. **Simp scope:** for each `@[simp]` declaration, check if it is in a file that already has many simps (flag as potential performance issue)
2. **abbrev vs def:** detect `def` with only computable reducible content → suggest `abbrev`
3. **Transparency:** check for `noncomputable` sections and whether they are justified
4. **Benchmark awareness:** check for explicit performance comments (Soft: encourage benchmarking for computationally heavy theorems)

**Confidence Scoring:**
- Hard (abbrev/def misuse): confidence = 0.95
- Soft (simp performance): confidence = 0.6 (requires profiling data)
- Taste: confidence = 0.3

---

#### Scalpel 9: Normal Forms & Rewrite

**Purpose:** Enforce rewrite direction conventions, simp normal form standards.

**Exact Inputs:**
- `PRProfile.diff_files` (proof content)
- `PRProfile.proof_blocks` (AST-extracted tactic sequences)
- Rules filtered to `l1_category = "Normal Forms & Rewrite"`

**Rule Retrieval:** `l1_category = 'Normal Forms & Rewrite'`.

**Analysis Strategy:**
1. **Rewrite direction:** detect `rw [← lemma]` where forward direction exists and is equally usable
2. **Simp normal form:** detect explicit rewrite loops that suggest the lhs/rhs of a lemma should be swapped
3. **erw avoidance:** flag `erw [lemma]` where `rw` with appropriate direction would be clearer
4. **calc structure:** detect repeated `rw` chains that could be `calc` (Soft)

**Confidence Scoring:**
- Hard (rewrite direction, erw): confidence = 0.9
- Soft (calc conversion): confidence = 0.7
- Taste: confidence = 0.4

---

#### Scalpel 10: Typeclass Design

**Purpose:** Validate instance priority, coherence, weakest sufficient assumptions.

**Exact Inputs:**
- `PRProfile.diff_files` (full content for typeclass analysis)
- `PRProfile.import_graph`
- Rules filtered to `l1_category = "Typeclass Design"`

**Rule Retrieval:** `l1_category = 'Typeclass Design'`. Filter to `declaration_types` including `instance`.

**Analysis Strategy:**
1. **Instance priority:** parse `@[instance priority]` attributes; flag priorities that conflict with existing instances (requires import graph analysis)
2. **Coherence:** detect potential diamond typeclass instances
3. **Weakest sufficient:** for each new instance, check if it is the weakest typeclass that achieves the goal (similar to Generalization scalpel but for instances)

**Confidence Scoring:**
- Hard (diamond detection via graph analysis): confidence = 0.95
- Soft (weakest sufficient): confidence = 0.75
- Taste: confidence = 0.4

---

#### Scalpel 11: PR Process & Hygiene

**Purpose:** Validate PR-level process issues (size, atomicity, commit hygiene).

**Exact Inputs:**
- `PRProfile.pr_metadata`: GitHub PR metadata (size in lines, number of files, labels)
- `PRProfile.diff_files`: list of changed files and their nature (semantic vs. move-only)
- Rules filtered to `l1_category = "PR Process & Hygiene"`

**Rule Retrieval:** `l1_category = 'PR Process & Hygiene'`. This scalpel operates on PR metadata, not on code content.

**Analysis Strategy:**
1. **PR size:** compute total lines changed; flag if > 600 lines (Soft: suggest splitting)
2. **Atomic commits:** check commit message quality; flag "WIP" or "fix" commits (Taste)
3. **Move-only changes:** diff parser detects files that are purely moves (no content change); these should be in a separate commit
4. **CI labels:** verify PR has appropriate labels (feature/port/refactor/hotfix)

**Confidence Scoring:**
- Hard (move-only not separated): confidence = 0.9
- Soft (size limits, label requirements): confidence = 0.7
- Taste: confidence = 0.4

---

#### Scalpel 12: Abstraction & Refactor

**Purpose:** Validate source/core/bridge layer triage, recursive vs. packaging decisions, no gratuitous wrappers.

**Exact Inputs:**
- `PRProfile.diff_files` (full content)
- `PRProfile.file_topology` (which layer each file belongs to)
- `PRProfile.import_graph`
- Rules filtered to `l1_category = "Abstraction & Refactor"`

**Rule Retrieval:** `l1_category = 'Abstraction & Refactor'`. This scalpel retrieves rules from Sources 1 (mathlib-conventions) and 7 (mathlib-prompt/agent_b) primarily.

**Analysis Strategy:**
1. **Source/core/bridge triage:** for each changed file, check which layer it belongs to; if a bridge-layer file is being modified, verify the change follows bridge conventions
2. **Recursive > packaging:** detect wrapper definitions that don't add value (e.g., `def foo := bar` with no added abstraction); flag as gratuitous
3. **API surface:** for refactor PRs, verify the change doesn't unnecessarily expand the public API
4. LLM-assisted: for abstraction-level decisions, use LLM with the rule body as prompt context to assess whether the proposed abstraction follows the "recursive > packaging" principle

**Confidence Scoring:**
- Hard (gratuitous wrapper detection via structural analysis): confidence = 0.9
- Soft (layer triage, abstraction quality): confidence = 0.7
- Taste: confidence = 0.4

---

## 4. Orchestrator Design

### 4.1 Scalpel Activation Logic

The orchestrator receives the `PRProfile` bundle and decides which scalpels to activate. There are three activation tiers:

**Tier 1 — Always Active (3 scalpels):**
- **Naming** — low cost, catches obvious errors
- **Proof Tactics** — core review value
- **Documentation** — checkable via AST without deep analysis

**Tier 2 — Triggered by PR Type/Labels (6 scalpels):**
| PR Label / Type | Additional Scalpels Activated |
|---|---|
| `porting` | Deprecation & Porting |
| `performance` | Performance & Transparency, Normal Forms & Rewrite |
| `refactor` | Abstraction & Refactor, API Design, Generalization |
| `typeclass` | Typeclass Design, Generalization |
| `api-break` | API Design, Deprecation & Porting, File & Import |
| `new-instance` | Typeclass Design |

**Tier 3 — Triggered by Diff Content Analysis (3 scalpels):**
| Diff Signal | Additional Scalpel Activated |
|---|---|
| New `import` statements detected | File & Import |
| `@[simp]` attribute changes | Performance & Transparency, Normal Forms & Rewrite |
| Proof-only changes | Generalization |

**Activation Decision Algorithm:**
```
function activateScalpels(prProfile):
    active = {Naming, Proof Tactics, Documentation}  # Tier 1
    for label in prProfile.prMetadata.labels:
        active |= tier2Map[label]
    for signal in prProfile.diffSignals:
        active |= tier3Map[signal]
    return active
```

**Reason:** Tier 1 covers the minimum viable review surface. Tier 2 is label-driven because labels are a strong signal from the PR author about intent. Tier 3 is content-driven to catch issues that authors may not have labeled.

### 4.2 Finding Aggregation

After all activated scalpels complete, findings flow into the `FindingAggregator`:

```python
class FindingAggregator:
    def aggregate(self, findings: List[Finding]) -> AggregatedReview:
        # Step 1: Deduplicate
        deduped = self.deduplicate(findings)

        # Step 2: Detect conflicts
        conflicts = self.detect_conflicts(deduped)

        # Step 3: Apply conflict resolution policy (see Section 6)
        resolved = self.resolve_conflicts(deduped, conflicts)

        # Step 4: Rank by severity × confidence
        ranked = self.rank(resolved)

        # Step 5: Group by file → by location
        grouped = self.group_by_location(ranked)

        return AggregatedReview(grouped, conflicts, statistics)
```

### 4.3 Deduplication Strategy

Two findings are considered duplicates if they share:
1. The same `rule_id`
2. The same file path
3. Overlapping line ranges (within 5 lines)

**Deduplication algorithm:**
- Index findings by `(rule_id, file_path, line_range_start // 10)` — bucket by tens of lines
- Within each bucket, compare exact line numbers
- Keep the finding with higher confidence; if equal, keep the one with more specific explanation

**Reason:** The bucketing by tens of lines avoids exact line-matching fragility (slight shifts between parsing runs) while still catching true duplicates.

---

## 5. Auto-Edit Pipeline

### 5.1 Which Scalpels Produce Auto-Fixable Output

Only scalpels where `rule.confidence_level == 'hard'` AND `rule.auto_fixable == true` AND `finding.confidence >= 0.9` enter the auto-edit pipeline.

| Scalpel | Hard Auto-Fixable Rules | Example Fix |
|---|---|---|
| **Naming** | Case convention violations | Rename `FooBar` → `foo_bar` via tree-sitter AST edit |
| **File & Import** | Barrel import removal, import ordering | Replace `import Mathlib.All` with precise imports |
| **Documentation** | Missing docstrings (insert template) | Insert `/** doc */` placeholder before declaration |
| **Deprecation & Porting** | `@[deprecated]` attribute formatting | Add `since` message to deprecated attribute |
| **Performance & Transparency** | `abbrev` vs `def` suggestion | Rewrite `def` to `abbrev` |
| **Normal Forms & Rewrite** | Rewrite direction flip (when rhs is clearly normal form) | Change `rw [← h]` to `rw [h]` |

**Scalpels that NEVER produce auto-fixes:**
- Proof Tactics (too proof-context-dependent)
- Generalization (changing typeclass level requires proof verification)
- API Design (abstraction decisions need human judgment)
- Typeclass Design (instance coherence requires graph analysis)
- PR Process & Hygiene (meta-level, not code)
- Abstraction & Refactor (layer triage requires architectural judgment)

### 5.2 Fix Generation

Fixes are generated at the **AST level** (not text substitution):

1. **Parse** the changed Lean file into a Concrete Syntax Tree (CST) using tree-sitter-lean
2. **Locate** the exact AST node corresponding to the finding's `location` (file + line + column)
3. **Apply** the rule's `auto_fix_spec.mechanism`:
   - `regex-replace`: for simple token changes (identifier renaming)
   - `ast-rewrite`: for structural changes (replacing a `def` with `abbrev`)
   - `template`: for insertions (docstring templates, `@[deprecated]` attributes)
4. **Serialize** the modified AST back to text
5. **Diff** the original against the modified text to produce a clean patch

**Reason for AST-level edits:** Regex-based text substitution is brittle on Lean code (indentation, comments, whitespace variations). AST-level editing ensures syntactic correctness after the fix.

### 5.3 Fix Validation

Each generated fix passes through a **three-stage validator**:

**Stage 1 — Lean Parser Check:**
```bash
lean --run --check modified_file.lean
```
If the parser rejects the file, the fix is discarded and the finding remains as a comment (not auto-fixed).

**Stage 2 — Type Checker Check:**
```bash
lean --run --typecheck modified_file.lean
```
Ensures the fix doesn't introduce type errors. Particularly important for renaming refactors that could break references.

**Stage 3 — Test Suite (for performance fixes):**
For `@[simp]` and `abbrev` changes, run the affected file's tests:
```bash
lean --rasho test modified_file.lean
```
Only if tests pass does the fix proceed.

**Fix Application:**
- All validated fixes are collected into a single branch: `mathlib-review/auto-fix/<pr-number>`
- A GitHub PR is opened (or the branch is pushed to the existing PR)
- The PR description states which rules were auto-fixed and invites the author to review/approve

**Conservative Policy:** If ANY stage fails for any fix in the batch, the entire auto-edit batch is held. The author is notified that auto-fix is available for some rules but blocked by a validation failure. This prevents partial auto-fixes that could mislead.

---

## 6. Conflict Resolution Policy

### 6.1 Conflict Types

There are three conflict types, each with a different resolution strategy:

**Type 1 — Intra-Scalpel Conflict** (same scalpel, different rules)
- Example: Naming scalpel finds that a name both violates snake_case (Hard rule: "must be snake_case") AND follows family convention (Soft rule: "prefer family ordering")
- **Resolution:** Hard rules override Soft rules. Within the same confidence level, more specific rules override less specific ones.

**Type 2 — Cross-Scalpel Same-Location Conflict**
- Example: Generalization scalpel says "generalize to Semiring" while Typeclass Design scalpel says "Ring is appropriate for this instance"
- **Resolution:** LLM-assisted adjudication. The orchestrator feeds both rule bodies and the finding context to an LLM, which decides which rule takes precedence. The losing finding is marked `superseded_by = <winning_finding_id>` with reason.

**Type 3 — Mutual Violation** (following one rule violates another)
- Example: "Generalize to Semiring" (Generalization) conflicts with "don't speculate — prove only what you need" (taste rule in Generalization)
- **Resolution:** These are the hardest conflicts. The system flags both as active findings with a `conflict_note` linking them. The human reviewer is shown both and asked to decide. The auto-edit pipeline does NOT auto-fix either.

### 6.2 Resolution Priority Matrix

| Winner → | Hard | Soft | Taste |
|---|:---:|:---:|:---:|
| **Hard** | Specificity wins | Hard wins | Hard wins |
| **Soft** | Hard wins | Recency wins (newer rule wins) | Soft wins |
| **Taste** | Hard wins | Soft wins | No conflict (both are suggestions) |

**Specificity rule:** If two rules of equal confidence level conflict, the rule with more specific applicability criteria wins (e.g., a rule targeting `theorem` specifically beats a rule targeting all declarations).

### 6.3 Conflict Metadata

Every conflict is recorded in the output:

```json
{
  "conflict_id": "CNF-001",
  "type": "cross_scalpel | intra_scalpel | mutual_violation",
  "finding_a": { "rule_id": "...", "title": "...", "location": "..." },
  "finding_b": { "rule_id": "...", "title": "...", "location": "..." },
  "resolution": "hard_softmax | llm_adjudicated | human_required | none",
  "resolution_reason": "string",
  "llm_adjudication": {
    "prompt": "...",
    "decision": "finding_a | finding_b",
    "reasoning": "..."
  },
  "status": "resolved | pending_human"
}
```

---

## 7. Output Format

### 7.1 Structured Finding Schema

Each finding output by the system follows this schema:

```json
{
  "finding_id": "FIN-2026-0414-001",
  "rule_id": "NAMING-007",
  "rule_title": "Theorem names must use snake_case",
  "category": "Naming",
  "location": {
    "file": "Mathlib/Algebra/Group/Basic.lean",
    "line": 142,
    "column": 1,
    "end_line": 142,
    "end_column": 28,
    "snippet": "theorem FooBar : α := β",
    "context": {
      "declaration": "FooBar",
      "declaration_type": "theorem",
      "namespace": "Algebra.Group"
    }
  },
  "severity": "high",
  "confidence": 1.0,
  "confidence_level": "hard",
  "explanation": "The theorem name 'FooBar' uses CamelCase instead of snake_case. Mathlib convention requires all theorem, lemma, and def names to use lowercase_with_underscores. Reference: Mathlib style guide §2.1.",
  "source_citation": [
    {
      "source_id": "mathlib-official/style",
      "reference": "§2.1 Naming Conventions",
      "url": "file:///volume/rhxie/tongwen-research/mathlib-official/style.md#section-2.1"
    }
  ],
  "auto_fix": {
    "available": true,
    "confidence": 1.0,
    "patch": "@@ -142,1 +142,1 @@\n- theorem FooBar : α := β\n+ theorem foo_bar : α := β\n",
    "validated": true,
    "validation_stages": ["parser_check", "typecheck", "test_suite"]
  },
  "related_rules": ["NAMING-003", "NAMING-010"],
  "conflict_note": null,
  "reviewer_action": "fix_required | fix_suggested | consider"
}
```

### 7.2 GitHub PR Comment Format

The primary human-readable output is a GitHub PR comment:

````markdown
## 🔬 Mathlib Review Agent — Findings (8 findings)

### 🔴 High Severity (2)
<details>
<summary><code>NAMING-007</code> Theorem names must use snake_case</summary>

**File:** `Mathlib/Algebra/Group/Basic.lean:142`  
**Confidence:** 🟢 Hard (100%)  
**Rule:** [NAMING-007 — Mathlib style guide §2.1](file:///volume/rhxie/tongwen-research/mathlib-official/style.md#section-2.1)

```lean
-- ✗ Current (violates NAMING-007)
theorem FooBar : α := β

-- ✓ Suggested fix (auto-fixable)
theorem foo_bar : α := β
```

**Why:** The theorem name 'FooBar' uses CamelCase instead of snake_case. Mathlib convention requires all theorem, lemma, and def names to use lowercase_with_underscores.

**Auto-fix available:** ✅ Yes (validated: parser ✓, typecheck ✓, tests ✓)  
<!-- mathlib-review-agent: auto-fix-branch=mathlib-review/auto-fix/1234 -->

---
*This finding was auto-fixed and pushed to `mathlib-review/auto-fix/1234`. Please review and merge.*
</details>

### 🟡 Medium Severity (4)

<details>
<summary><code>PROOF-012</code> Use `simp only [...]` instead of bare `simp`</summary>

**File:** `Mathlib/Analysis/NormedSpace/Basic.lean:89`  
**Confidence:** 🟡 Soft (78%)  
**Rule:** [PROOF-012 — mathlib-conventions](file:///volume/rhxie/tongwen-research/mathlib-conventions#rule-proof-simp)

**Explanation:** The `simp` call at line 89 uses the full simp set. Consider using `simp only [...]` to make it explicit which lemmas are used and to avoid unintended rewrite from newly added simp lemmas.

</details>

### 🟢 Low Severity / Taste (2)

<details>
<summary><code>TASTE-003</code> Consider using `calc` structure for rewrite chains</summary>

**File:** `Mathlib/Topology/ContinuousOn.lean:203`  
**Confidence:** 🟢 Taste (40%)  
**Rule:** [TASTE-003 — mathlib-taste](file:///volume/rhxie/tongwen-research/mathlib-taste#calc-preference)

**Explanation:** This proof contains a 4-step rewrite chain. Consider using `calc` for improved readability. This is a stylistic suggestion — the reviewer may disagree.

</details>

---

### ⚠️ Conflicts Detected (1)

| Conflict | Finding A | Finding B | Resolution |
|---|---|---|---|
| CNF-001 | GENERAL-004 (generalize to Semiring) | GENERAL-007 (don't speculate) | ⚠️ Human required |

---

*Generated by Mathlib Review Agent v0.1 | 12 scalpels evaluated | 2 auto-fixes applied*
````

### 7.3 Confidence Level Display

| Confidence Score | Level | Symbol | Meaning |
|---|---|---|---|
| 0.9–1.0 | Hard | 🟢 | Machine-checkable, auto-fixable if confidence ≥ 0.9 |
| 0.6–0.89 | Soft | 🟡 | LLM-assisted judgment, likely correct but context-dependent |
| 0.3–0.59 | Taste | 🔵 | Empirical/suggestion, reviewer discretion advised |
| < 0.3 | Uncertain | ⚪ | Not surfaced as a finding; logged for KB improvement |

---

## 8. Implementation Roadmap

### 8.1 Dependency Graph

```
[Rule KB Schema Design] ──→ [Rule Extraction Pipeline]
                                    │
                                    ▼
                           [KB Population + Index]
                                    │
          ┌──────────────────────────┼──────────────────────────┐
          ▼                          ▼                          ▼
  [Diff Parser MVP]        [PR Metadata Extractor]    [Import Graph Resolver]
          │                          │                          │
          └──────────────────────────┼──────────────────────────┘
                                     ▼
                            [PR Profile Bundle]
                                     │
              ┌──────────────────────┼──────────────────────┐
              ▼                      ▼                      ▼
      [Naming Scalpel]    [Documentation Scalpel]  [File & Import Scalpel]
              │                      │                      │
              └──────────────────────┼──────────────────────┘
                                     ▼
                             [Orchestrator MVP]
                                     │
                                     ▼
                          [Finding Aggregator MVP]
                                     │
                                     ▼
                          [Output Formatter MVP]
                                     │
              ┌──────────────────────┴──────────────────────┐
              ▼                                              ▼
     [GitHub Comment Poster]                     [Auto-Edit Pipeline (Phase 2)]
```

### 8.2 Phase-by-Phase Roadmap

---

#### Phase 1: Foundation & MVP (Weeks 1–4)

**Goal:** End-to-end review for Naming + Documentation + File & Import scalpels on a single PR.

| Week | Deliverable | Dependencies |
|---|---|---|
| **Week 1** | Rule KB schema finalized + SQLite schema deployed | None |
| **Week 1** | Rule extraction scripts for Sources 1, 3, 5 (highest quality) | KB schema |
| **Week 1** | Diff parser MVP (unified diff → changed files + hunks) | None |
| **Week 2** | PR Profile bundle dataclass + PR Metadata Extractor | None |
| **Week 2** | Naming Scalpel with hard-rule checks (case convention regex) | KB + Diff Parser |
| **Week 2** | Documentation Scalpel (docstring presence check) | KB + Diff Parser |
| **Week 2** | File & Import Scalpel (barrel import detection, canonical home check) | KB + Diff Parser + Import Graph |
| **Week 3** | Orchestrator MVP (Tier 1 scalpels only, no activation logic) | 3 scalpels |
| **Week 3** | Finding deduplication + severity ranking | Scalpels |
| **Week 3** | Output Formatter: structured JSON output | Aggregator |
| **Week 3** | GitHub webhook receiver + PR comment poster | Output Formatter |
| **Week 4** | Integration testing: run on 5 historical Mathlib PRs | All above |
| **Week 4** | **→ MVP MILESTONE: Auto-comment on a real PR with Naming + Doc findings** | |

**MVP Exit Criteria:**
- [ ] Naming scalpel correctly flags snake_case violations in real Lean files
- [ ] Documentation scalpel flags missing docstrings on public theorems
- [ ] Findings appear as GitHub PR comments with rule IDs cited
- [ ] No false positive rate > 20% on test set of 10 PRs
- [ ] Single PR review completes in < 60 seconds

---

#### Phase 2: Core Scalpels + Soft Rules (Weeks 5–8)

**Goal:** Expand to all 12 scalpels with hard + soft rule coverage.

| Week | Deliverable | Dependencies |
|---|---|---|
| **Week 5** | Proof Tactics Scalpel (simp/nonterminal, have/let) | Tree-sitter Lean AST parser |
| **Week 5** | Generalization Scalpel (typeclass level checking) | Proof Tactics Scalpel (needs AST) |
| **Week 5** | Rule extraction for Sources 2, 4, 7 (remaining hard rules) | KB schema |
| **Week 6** | API Design Scalpel (notation, reuse checks) | Loogle API integration |
| **Week 6** | Typeclass Design Scalpel (priority, coherence) | Import Graph |
| **Week 6** | Deprecation & Porting Scalpel | KB + Diff Parser |
| **Week 7** | Performance & Transparency Scalpel | KB + AST parser |
| **Week 7** | Normal Forms & Rewrite Scalpel | AST parser + KB |
| **Week 7** | Abstraction & Refactor Scalpel (source/core/bridge) | File topology + KB |
| **Week 7** | PR Process & Hygiene Scalpel (meta-level) | PR Metadata |
| **Week 8** | Full orchestrator with Tier 2 activation logic | All 12 scalpels |
| **Week 8** | Soft rule LLM integration (GPT-4o / Claude 3.5) | Scalpels + LLM API |
| **Week 8** | **→ Phase 2 MILESTONE: All 12 scalpels active, soft rules via LLM** | |

---

#### Phase 3: Auto-Edit + Conflict Resolution (Weeks 9–12)

**Goal:** Auto-fixing pipeline for hard rules, conflict detection.

| Week | Deliverable | Dependencies |
|---|---|---|
| **Week 9** | Tree-sitter Lean AST integration for fix generation | Phase 1 |
| **Week 9** | Auto-fix for Naming (rename via AST) | AST parser |
| **Week 9** | Fix validator: Lean parser + typecheck stage | Lean compiler |
| **Week 10** | Auto-fix for Documentation (docstring template insertion) | AST parser |
| **Week 10** | Auto-fix for File & Import (precise import replacement) | AST parser |
| **Week 10** | Conflict detection: Type 1 (intra-scalpel) resolution | Finding aggregator |
| **Week 11** | Conflict detection: Type 2 (cross-scalpel) via LLM adjudication | LLM API + aggregator |
| **Week 11** | Fix applicator (Git branch push to PR) | GitHub API |
| **Week 11** | Auto-fix for Deprecation (`@[deprecated]` attribute formatting) | AST parser |
| **Week 12** | Full auto-edit pipeline with conservative policy | All above |
| **Week 12** | **→ Phase 3 MILESTONE: Auto-fixes appear as PR branch, 0 false-positive auto-fixes** | |

---

#### Phase 4: Production Hardening (Weeks 13–16)

**Goal:** Scale, monitoring, KB improvement loop.

| Week | Deliverable | Dependencies |
|---|---|---|
| **Week 13** | Rule extraction for Sources 6 (mathlib-taste-loop) | Phase 2 complete |
| **Week 13** | Cross-source deduplication + merging pipeline | All 7 sources |
| **Week 14** | Tier 3 activation logic (content-based scalpel triggering) | Diff analysis |
| **Week 14** | KB versioning + rule lifecycle management | KB schema |
| **Week 15** | Performance: parallel scalpel execution (thread pool) | Phase 2 |
| **Week 15** | Monitoring: false positive rate tracking, KB quality metrics | All scalpels |
| **Week 15** | KB improvement loop: human feedback → rule updates | Monitoring |
| **Week 16** | Async task queue migration (Celery/Temporal) for scale | All above |
| **Week 16** | **→ Phase 4 MILESTONE: System handles 50 PRs/day with < 5% false positive rate** | |

### 8.3 Critical Path

```
KB Schema → Rule Extraction (S1,S3,S5) → KB Population
    ↓
Diff Parser + PR Profile Bundle
    ↓
Naming Scalpel ──┬→ Orchestrator MVP ─→ Aggregator ─→ Output Formatter ─→ GitHub Comment
Documentation    │
Scalpel          │
File&Import      │
    ↓
MVP MILESTONE (end of Week 4)
    ↓
Soft Rule LLM integration
    ↓
All 12 scalpels
    ↓
Auto-edit pipeline
    ↓
Conflict resolution
    ↓
Full system (end of Week 12)
```

### 8.4 Key Technical Risks

| Risk | Likelihood | Mitigation |
|---|---|---|
| Lean AST parsing (tree-sitter) immature for Lean 4 | High | Use `leanparser` Python binding or JSON AST from `lean --json`; don't wait for tree-sitter to mature |
| LLM hallucination of rule citations | Medium | All rule citations must come from KB (verifiable); LLM only generates explanation text |
| Rule conflict rate too high (every PR triggers conflicts) | Low | Tier 1 scalpels are mostly orthogonal; conflict detection is conservative (only flag exact location overlap) |
| Auto-fix validation too slow (Lean typecheck on large files) | Medium | Cache typecheck results per file-hash; only re-check files that changed |

---

## Appendix A: Rule ID Namespace

| Prefix | Category | Source Priority (for dedup) |
|---|---|---|
| `NAMING-*` | Naming | mathlib-official/style > mathlib-conventions |
| `PROOF-*` | Proof Tactics | mathlib-conventions > mathlib-official/style |
| `GEN-*` | Generalization | mathlib-conventions > mathlib-taste |
| `API-*` | API Design | mathlib-prompt/agent_b > mathlib-official/style |
| `DOC-*` | Documentation | mathlib-official/style > mathlib-conventions |
| `FILE-*` | File & Import | mathlib-conventions > mathlib-official/style |
| `DEPR-*` | Deprecation & Porting | mathlib-official/style > mathlib-conventions |
| `PERF-*` | Performance & Transparency | mathlib-official/style > mathlib-conventions |
| `NORM-*` | Normal Forms & Rewrite | mathlib-conventions > mathlib-style |
| `TC-*` | Typeclass Design | mathlib-conventions > mathlib-taste |
| `PR-*` | PR Process & Hygiene | mathlib-taste > mathlib-conventions |
| `ABST-*` | Abstraction & Refactor | mathlib-prompt/agent_b > mathlib-conventions |

## Appendix B: Confidence Score Derivation

| Source | Hard | Soft | Taste |
|---|---|---|---|
| mathlib-official/style | 1.0 | 0.8 | 0.4 |
| mathlib-conventions (frequency ≥ 50) | 0.95 | 0.75 | 0.4 |
| mathlib-conventions (frequency < 50) | 0.85 | 0.7 | 0.35 |
| mathlib-style (quick-ref) | 0.95 | 0.7 | 0.35 |
| mathlib-taste (official) | N/A | 0.75 | 0.4 |
| mathlib-taste (empirical) | N/A | N/A | 0.35 |
| mathlib-taste-loop | N/A | 0.65 | 0.3 |
| mathlib-prompt/agent_b | 0.95 | 0.75 | N/A |

---

*DESIGN_COMPLETE*
