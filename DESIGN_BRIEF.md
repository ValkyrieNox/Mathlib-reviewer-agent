# Mathlib Review Agent — Design Brief

## Context

We are building a Mathlib code review agent system that:
1. Takes a PR diff or Lean file as input
2. Applies surgical review "scalpel" agents, each focused on one angle
3. Produces grounded review comments with rule citations
4. Optionally auto-fixes certain categories of issues

## The 7 Source Documents (Rule Sources)

| # | Path | Core Role |
|---|---|---|
| 1 | `/volume/rhxie/tongwen-research/mathlib-conventions` | 792 rules mined from PR reviews + Zulip. Frequency-ranked. NEW/EXTENDS/COVERED status. 14 categories. |
| 2 | `/volume/rhxie/tongwen-research/mathlib-taste` | Reviewer knowledge base. Official vs empirical rules distinction. 8 topics. PROJECT methodology. |
| 3 | `/volume/rhxie/tongwen-research/lean4-skills/plugins/lean4/skills/lean4/references/mathlib-style.md` | Basic style quick-ref: file structure, naming, formatting, hygiene, line width, by/calc style. |
| 4 | `/volume/rhxie/tongwen-research/lean4-skills/plugins/lean4/skills/lean4/references/mathlib-guide.md` | "Search before prove": lemma search workflow, loogle strategy, import verification. |
| 5 | `/volume/rhxie/tongwen-research/mathlib-official/style.md` | Official Mathlib style guide: formatting → proofs → API design → performance → deprecation. |
| 6 | `/volume/rhxie/tongwen-research/mathlib-taste-loop/artifacts/SKILL.md` | Auto-generated 440 rules from iterative reviewer-in-the-loop training. 8 categories. |
| 7 | `/volume/rhxie/tongwen-research/mathlib-prompt/agent_b_prompt.core.txt` | Hard rules for abstraction/refactor review. Source/core/bridge triage. Recursive > packaging. |

## Key Architecture Decision: Rule Layering

NOT all rules are equal. Rules have three confidence levels:

| Level | Description | Examples | Auto-fixable |
|---|---|---|---|
| **Hard Rule** | Precise, checkable | No `$`, line width ≤ 100, theorem names snake_case | Yes |
| **Soft Rule** | Context-dependent | Hypothesis minimization, API reuse, abstraction level | Partial |
| **Reviewer Taste** | Empirical, probabilistic | "Prefer clear proof over golfing", naming preferences | No |

## Proposed L1 Categories (12 Scalpels)

1. **Naming** — identifier case, token order, family consistency, protected usage, shadowing
2. **Proof Tactics** — simp/nonterminal simp, calc, refine vs apply vs exact, have/let/letI, cases/obtain, by_cases, induction, automation restraint
3. **Generalization** — hypothesis minimization, weakest typeclass, generalization timing, proof-only locals
4. **API Design** — reuse existing, abstraction layers, defeq abuse, transparency, notation consistency
5. **Documentation** — docstrings, module docs, comments vs development history, notation formatting
6. **File & Import** — canonical home, import precision, namespace structure, file organization
7. **Deprecation & Porting** — @[deprecated] style, #align, porting notes, 6-month window
8. **Performance & Transparency** — @[simp] scope, abbrev vs def, benchmark awareness, transparency levels
9. **Normal Forms & Rewrite** — rewrite direction, simp normal form, erw avoidance, calc structure
10. **Typeclass Design** — instance priority, coherent instances, weakest sufficient assumptions
11. **PR Process & Hygiene** — PR size, atomic commits, move-only vs semantic, CI labels
12. **Abstraction & Refactor** — source/core/bridge triage, recursive > packaging, no gratuitous wrappers

## Unified Rule Schema

Each rule in the unified KB should have:
```json
{
  "id": "auto-generated-unique-id",
  "l1_category": "Naming",
  "l2_category": "identifier_case",
  "title": "Short descriptive title",
  "body": "Full rule text",
  "source_docs": ["mathlib-conventions", "mathlib-taste/naming", ...],
  "confidence_level": "hard|soft|taste",
  "auto_fixable": true|false,
  "applicability": {
    "trigger": "new_public_theorem|any|declaration_type",
    "pr_types": ["feature", "refactor", "porting", ...],
    "not_for": ["mechanical_cleanup"]
  },
  "requires_context": ["codebase_search", "proof_analysis", "none"],
  "examples": {
    "good": "theorem foo [Semiring R] : ...", 
    "bad": "theorem foo [Ring R] : ... (proof only needs Semiring)"
  },
  "severity": "high|medium|low",
  "related_rules": ["rule-id-1", "rule-id-2"]
}
```

## Design Questions to Resolve

1. **Rule extraction**: How to extract rules from all 7 sources and map them into the 12 L1 / L2 category system?
2. **Scalpel agent design**: What does each scalpel agent's input/output look like? How does it retrieve relevant rules?
3. **Orchestrator**: How does the orchestrator decide which scalpels to activate for a given PR?
4. **Auto-edit layer**: Which rules can produce auto-fixes? What does the fix generation look like?
5. **Conflict resolution**: What happens when two rules conflict? (e.g., one says "generalize", another says "don't speculate")
6. **Confidence signaling**: How does the system signal when it's uncertain? How does it avoid false positives?

## Your Task

Design the full architecture for this Mathlib Review Agent system. Produce:

1. **Overall system architecture** (text + ASCII diagram)
2. **Rule KB schema and extraction strategy** — how to unify rules from all 7 sources into the 12-category schema
3. **Scalpel agent design** — for each of the 12 categories: inputs, rule retrieval method, output format, confidence scoring
4. **Orchestrator design** — PR analysis → scalpel activation → finding aggregation
5. **Auto-edit pipeline** — which scalpels can auto-fix, what does the fix generation look like
6. **Conflict resolution policy** — how to handle rule conflicts
7. **Output format** — structured review comment format with rule citations and confidence levels
8. **Implementation roadmap** — what to build first, what depends on what

Write the design to `/volume/rhxie/tongwen-research/mathlib-review-agent/DESIGN.md`
