# Documentation Standards

## "A [Thing]" Not "The [Thing]" When Presentation Is Non-Unique

When defining structures that have multiple equivalent presentations (e.g., groups defined by presentations), use the indefinite article "A" rather than "The".

**Do:** `/-- A Coxeter group is determined by ... -/`
**Don't:** `/-- The Coxeter group is defined by ... -/` — presentation is not unique

**Rationale:** A presentation defines a structure up to isomorphism, not uniquely. "A" signals the non-uniqueness; "determined" is preferred over "defined".

**Reference (PR 8223, jcommelin):**
> "Minor nitpicks: `A Coxeter group. The Coxeter group W is defined by the presentation` ... Or maybe 'A Coxeter group'...? Also, is it 'defined' or 'determined' by the presentation?"

## "Determined" Over "Defined" for Non-Unique Presentations

When a definition corresponds to a non-unique construction (e.g., a group from a presentation), prefer "determined" over "defined".

**Do:** `/-- A group is determined by the presentation ... -/`
**Don't:** `/-- The group is defined by the presentation ... -/`

**Rationale:** "Defined" implies a unique construction; "determined" accurately describes that the structure satisfies the presentation.

**Reference (PR 8223, jcommelin):**
> "I like 'A Coxeter group' and I would agree that using 'determined' is more accurate since a presentation is not unique."

## Match Mathematical Literature Naming

Use standard mathematical terminology from canonical references (Wikipedia, Bourbaki). If mathlib conventions diverge from the literature, note the difference in the docstring.

## Docstring Names Mirror Lean Identifiers

When documenting operations with explicit names (like `toFn`/`ofFn`), the docstring must use the same terminology as the Lean identifier.

## Docstrings Must Describe the Actual Definition, Not Original Intent

Docstrings should accurately describe what the definition *does*, not what it was originally *intended* to do or what it was called in a draft.

**Do:** `/-- Inner regular measure w.r.t. compact (not necessarily closed) sets. -/`
**Don't:** Keep docstring referring to "compact closed sets" when the definition is actually about compact sets

**Rationale:** Readers rely on docstrings to understand definitions. If the definition changed but the docstring wasn't updated, readers get misleading information.

**Reference (PR 8251, sgouezel):**
> "The docstring mentions compact closed sets, but the definition of InnerRegular is only about compact sets (not necessarily closed)."

> "It's exactly that. The natural inner regularity assumption would be with respect to compact closed sets, and I started a refactor like that, but then I thought it would be too big a departure from existing literature, so I switched back only to compact sets (and forgot to adjust the docstring here)."

## Docstrings Must Use Complete Sentences

Docstrings should read as standalone prose, not label fragments.

**Do:** Write full sentences with clear subject and verb.
**Don't:** Leave fragment-only docstrings.

## Module Docstrings Should Start with a `# Header` Line

Top-level module docstrings should start with a concise markdown header line, then explanatory prose.

**Do:** begin module docs with a first line like `# Uniform distributions and probability mass functions`.
**Don't:** start module docs directly with paragraph text when a header would clarify topic scope.

**Reference (PR 10451, eric-wieser):**
> "The first line of the docstring should usually be a `# Header` comment."

## Keep Doc Comment Body Indentation Uniform

Doc comment bodies should stay visually flat unless structure requires a list.

**Do:** Keep body lines uniformly aligned inside `/-- ... -/` blocks.
**Don't:** Add extra indentation levels inside ordinary prose lines.

## Make Universe Parameters Explicit in Category Theory Definitions

In category theory definitions with multiple universe parameters, make the second universe parameter explicit in both the declaration and the docstring for readability.

**Do:**
```lean
variable [PreservesLimitsOfSize.{v₁, max u₁ v₁} F] [PreservesLimitsOfSize.{v₁, max u₁ v₁} G]
```
**Don't:** Let universe parameters be inferred silently when there are multiple levels

**Rationale:** When multiple universe levels are in play, making them explicit in the `variable` declaration aids human readers who need to track universe levels.

**Reference (PR 8235, joelriou):**
> "It would be more convenient to the human reader to make explicit the second relevant universe parameter."

## Write Docstrings for New Public Functions

New public tactic helpers and functions must ship with docstrings, not deferred placeholders.

**Do:** Add docstrings for new public definitions before merge.
**Don't:** Leave public definitions undocumented in the PR.

## Command and Tactic Docstrings Must State Outcome

User-facing command docs must describe the concrete effect on code and the reason to use the command.

**Do:** State what the command produces and when it should be used.
**Don't:** Repeat the command name without describing behavior.

## Theorem Docstrings Are Encouraged, Not Mandatory

Theorem docstrings improve discoverability but are not a merge blocker by default.

**Do:** Add theorem docstrings when they clarify non-obvious content.
**Don't:** Block a PR solely because straightforward theorem docstrings are missing.

## Start Docstrings with Lemma Name + Arguments

Docstrings for lemmas should begin with the lemma name in backticks followed by the arguments, then the description.

**Do:** `/-- `map_one` blah. -/` or `/-- `pred_add_self` gives the commutative form. -/`
**Don't:** `/-- This lemma states that ... -/` — omits the lemma name from the opening

**Rationale:** `#print` shows the docstring on hover; starting with the lemma name makes the output match the declaration and improves scannability. (PR 7107, kim-em)

When documenting a theorem that has a standard name in the literature, put that name in bold in the docstring.

**Do:** `/-- **Reduced spectral theorem** ... -/`
**Don't:** `/-- reduced spectral theorem ...` (plain text for a major result)

**Reason:** Bold marks popularly known results for discoverability. PR 6042.

## Cross-Reference Related Theorems When Adding New Results

When adding a new theorem that has a known counterpart (e.g., `LinearEquiv` version of a `LinearMap` theorem), cross-reference it explicitly in the PR or a comment.

**Do:** "Can you add a cross-reference to the `LinearEquiv` version we already have?" — helps readers find the full API
**Don't:** Add a theorem without noting its related sibling theorems

**Rationale:** Mathematicians often want both the linear map and linear equivalence versions. Cross-referencing makes the API discoverable.

**Reference (PR 8639, eric-wieser):**
> "Can you add a cross-reference to the `LinearEquiv` version we already have?"

## `to_additive` Docstrings Must Include Full Original Theorem Name

When a `to_additive` docstring comment references the original theorem, include the full theorem name.

**Do:** `@[to_additive "**Constructive Church-Rosser theorem** (compare `church_rosser`)."]` — full original name in parentheses
**Don't:** Truncated name or omitted name — readers of the additive version need the multiplicative name to look up related results

**Reference (PR 8749, eric-wieser):**
> "```suggestion
@[to_additive "**Constructive Church-Rosser theorem** (compare `church_rosser`)."]
```

## Add Corresponding Variants When Adding a New Theorem

When adding a theorem (e.g., a `pow` version), consider whether the corresponding `zpow` or additive version should also be added.

**Do:** Add both the `pow` and `zpow` versions together when they are naturally paired
**Don't:** Add only one direction when the other is straightforward and useful

**Rationale:** Maintaining symmetry across algebraic structures (multiplicative/additive, `pow`/`zpow`) keeps the API complete and reduces future porting work.

**Reference (PR 8639, eric-wieser):**
> "Can you add the `zpow` version too?"

## Remove Stale Porting Notes and Comments After Code Becomes an Instance

When code is changed from a theorem to an instance (or vice versa), remove any now-obsolete porting notes and comments.

**Do:** Remove stale porting notes and comments when the code they reference changes
**Don't:** Keep porting notes that describe code that no longer exists

**Rationale:** Stale comments misdirect future readers. Once the workaround is gone, the note explaining it should be deleted too.

**Reference (PR 8641, riccardobrasca):**
> "I think we can remove the porting note. Also the comment is now useless if this is an instance, right?"

## Use `example` Declarations for Derivable Instances

When an instance follows directly from other instances (no new proof content), state it as an `example` rather than a full named instance. This makes the dependency chain explicit for readers without adding to the permanent API.

**Do:** `example : Algebra ℝ (AffineMap.Complex.cone ℝ) := by infer_instance` — shows the implication without cluttering the API
**Don't:** Adding a named instance that is simply `by infer_instance` — no new content, adds noise to the instance namespace

**Rationale:** `example` declarations are useful for showing readers "this is how these instances relate" without committing to a permanent named instance. This documents the implication chain explicitly.

**Reference (PR 8644, jcommelin):**
> "I think stating it as an example is helpful. To remind people like me of this implication."

## Docstrings Required on All New Public Definitions Before Merge

All new public definitions should carry docstrings before merge.

**Do:** Add a docstring for every new public definition, even short ones
**Don't:** Leave new definitions undocumented in the PR

**Rationale:** Documentation debt accumulates. PR 6042 established that all new definitions should have docstrings.

## Add "See Also X" Comments for Discoverability

Add `See also X` comments above key lemmas to guide readers to related results.

**Do:** Add a comment above `image_closure_subset_closure_image` saying `See also IsClosedMap.image_closure_eq_of_continuous`
**Don't:** Leave important related lemmas unlinked in the comments

**Reason:** These comments significantly aid discoverability. PR 6005.

## Keep Ported Docstrings Synchronized with Code

Ported files often drift; refresh docstrings when names or statements change.

**Do:** Update or re-import docstrings when declaration names/statements change during porting.
**Don't:** Keep stale docstrings that describe old signatures or old behavior.

## `simps` — Write Lemmas Manually for Complex Cases

`@[simps]` cannot automatically generate every desired lemma for complex composed morphisms. Write lemmas manually when `simps` output requires correction.

## Use `@[simps!]` for Expensive Simps Generation

When a declaration triggers expensive simps generation, mark that cost explicitly.

**Do:** Use `@[simps!]` when generation requires expensive mode.
**Don't:** Leave expensive-generation declarations on plain `@[simps]`.

## Document Surprising or Non-Obvious Behavior

When a tactic keeps legacy behavior, explicitly say so in the docstring to prevent user confusion.

## `@[simp]` Lemmas That Don't Actually Simplify: Note It

When a lemma tagged `@[simp]` does not simplify on its own (e.g., `simp` doesn't close the goal), but is useful for downstream rewriting, add a note explaining this.

**Use:** A short docstring or comment explaining that `simp` doesn't actually simplify this lemma but it is useful for rewriting in context
**Avoid:** `@[simp]` on lemmas that don't simplify without any explanation — readers expect `simp` lemmas to close or simplify goals

**Why:** `simp` lemmas are expected to simplify something. A `simp` lemma that doesn't simplify is unexpected and requires documentation.

**Reference (PR 8351, RemyDegenne):**
> "It indeed looks like they should not be simp lemmas for that reason, but simp does not simplify these expressions in other contexts if I don't tag them, and the linter does not complain. I'll add a note about that strange situation."

## Document Domain-of-Validity Limits Explicitly

**Do:** If a definition is typed broadly but mathematically intended for a narrower class, add an explicit doc warning that names the required assumption.
**Don't:** Present the definition as uniformly meaningful across all inputs when the intended domain is narrower.

## Point to the Assumption-Specialized API

**Do:** Add a doc pointer to the canonical lemma that states the intended specialized behavior under the required assumptions.
**Don't:** Leave users to infer the specialization path from implementation details.

## Docstrings on `syntax` Declarations (Not Just Definitions)

For user-facing tactics, put the docstring on the `syntax` declaration — that is what users see on hover.

**Do:** `syntax term : tactic` with docstring above
**Don't:** Only document the implementation definition

## Use Precise Quantifiers in Docstrings

Ambiguous language in docstrings causes reader confusion. Use precise quantifiers.

**Do:** "strictly one of" when that's what's meant
**Don't:** "one of" when "strictly one of" is intended

**Example (PR 6005):** A docstring saying "exactly one of" was clarified to avoid ambiguity — reviewers read "one of" as meaning the reader could pick any one, not that there was exactly one.

## Use `@[inheritDoc]` for Notation/Infix When Available

Mark syntax as `@[inheritDoc]` and put the doc comment on the underlying function.

## Use `@[inherit_doc]` on Lean 4 Alias Surfaces

Lean 4 alias surfaces should inherit docs from the canonical declaration.

**Do:** Add `@[inherit_doc]` on notation/alias declarations that directly mirror existing docs.
**Don't:** Duplicate near-identical docstrings across notation aliases and canonical declarations.

## Do Not Add Docs to Imported Declarations

Documentation should be attached where declarations are defined.

**Do:** Add docs on local declarations, or upstream doc additions to the owning module.
**Don't:** Add `add_decl_doc` entries for imported declarations in downstream files.

## Manually Audit `to_additive` Docstrings

Automation does not reliably rewrite every `to_additive` docstring payload.

**Do:** Review and fix `@[to_additive ...]` docstrings manually during review.
**Don't:** Assume comment-fix scripts will keep `to_additive` docstrings correct.

## Alias Declarations Must Have Alias-Focused Docs

Generated alias declarations should use the alias command's docstring, or a clear alias fallback message when no docstring is provided.

**Do:** emit docs like `Alias of ...` (or directional alias text) for generated aliases
**Don't:** silently copy the original declaration's docstring onto aliases

## Module Docs Are Required for New Files

Every new file must carry module-level documentation.

## Keep Module-Doc Pointers Current

Module docs and module-level notes must point to current declaration locations.

**Do:** Update moved-file pointers and convert stale location breadcrumbs into clear TODO notes with the target file.
**Don't:** Keep outdated file pointers in module docs or long-lived notes.

## Register External Citations in `docs/references.bib`

External theorem and literature references should be discoverable and consistently keyed.

**Do:** Add each cited external source to `docs/references.bib` and cite it by key in docs.
**Don't:** Add free-form external citations in docstrings or module docs without a bibliography entry.

## Porting Comments Must Use a Consistent Prefix

If porting notes remain in files after merge, use the standard prefix `Porting note:`.

## Porting Notes Must State Concrete Failure Mode and Local Fix

Porting breadcrumbs should explain exactly what failed and what local change unblocked it.

**Do:** Name the failing tactic, elaboration path, or inference behavior and state the replacement step used locally.
**Don't:** Leave generic porting notes that say only that a change was needed.

## Place Porting Notes at the Exact Divergence Site

**Do:** Put each `Porting note:` directly above the line or local block where the port diverges from source behavior.
**Don't:** Put one broad note above the full declaration when only one local step changed.

## Remove Stale Porting Notes After Workarounds Are Gone

## Notation-Precedence Changes Must Update Operator + Module Docs Together

When notation precedence is changed, users need updated parsing guidance exactly where they discover the notation.

**Do:** update both the operator docstring and the module-level note with precedence rationale and a concrete parsing example.
**Don't:** change precedence while leaving old doc wording that implies the previous parse shape.

**Reference (PR 10297, eric-wieser + kmill):** reviewers requested explicit precedence and parsing notes in `mulVec`/module docs before merge.

**Do:** Delete or rewrite `Porting note:` comments once the workaround code is removed or replaced.
**Don't:** Keep obsolete porting notes attached to deleted proof paths or resolved tool limitations.

## Remove Stale Proof-Method Claims from Docs

Documentation claims about proof strategy must track the current implementation.

**Do:** Rewrite or remove method claims when the proof structure changes.
**Don't:** Keep stale claims that a theorem uses the same proof after material proof refactors.

## Document Auto-Found Instances with PR-Number Comments

When an instance was previously found automatically but now needs explicit declaration after a refactor, add a comment with the PR number.

**Do:** `-- TODO: this instance was found automatically before #6045`
**Don't:** Leave no trace of why the instance was added explicitly

**Reason:** Future readers need to understand why an instance that "should be found automatically" is spelled out explicitly. PR 6045.

## Explain Divergence from Core Behavior

When a mathlib helper differs from its core counterpart, the docstring must explain the difference.

## Include Semantics That Matter for Metaprogramming Clients

Tactic/programming helpers must document non-obvious operational behavior (e.g., unsolved goals becoming metavariables).

## Evaluation-Order Caveats Need Executable Documentation

When a command changes compilation strategy or recursion behavior, document runtime consequences concretely.

**Do:** State eager or reordered evaluation caveats and add executable examples that expose the behavior.
**Don't:** Add compile-workaround commands with undocumented evaluation-order behavior.

## Cross-Reference Related Commands in User-Facing Docs

User-facing tactic docs should cross-reference closely related commands so users can discover adjacent functionality.

## Include Copyright Header in New Files

New Lean files must carry the standard copyright header (copy from existing files).

## Fix Missing Docs, Don't Silence `docBlame`

Add docstrings rather than `@[nolint docBlame]`.

## Structure Field Docstrings Describe Semantics, Not Names

Field docstrings should state the mathematical content directly.

**Do:** Write the property in plain mathematical language.
**Don't:** Start with a field-name restatement pattern and filler wording that only repeats the identifier.

## Keep Identifier Casing Consistent in Docs

Documentation prose should use declaration casing that matches code.

**Do:** Refer to value-level declarations with their exact casing, such as `grade`.
**Don't:** Capitalize value names as if they were type names.

## Fix Formula-Level Doc Errors During Porting

Ported documentation must be corrected when formulas drift from the code.

**Do:** Fix symbol-level mistakes in equations and inequalities during review.
**Don't:** Merge declarations with known malformed formulas in their docstrings.

## Keep Low-Confidence Porting Docs Out of Merge-Critical Diffs

Pure porting PRs should not block on speculative prose in specialized domains.

**Do:** Remove low-confidence placeholder docs during pure ports and schedule domain-quality docs in a follow-up PR.
**Don't:** Keep uncertain documentation text in merge-critical porting diffs just to satisfy review momentum.

## Explain Intentional Duplicate Lemma Families

When a file keeps paired lemmas for different elaboration paths such as user-facing rewriting and `simp` rewriting, document the reason.

## Document Constructor Evaluation for New Lift and Recursor APIs

**Do:** Add doc guidance and companion simp lemmas that describe constructor behavior, such as `_mk` or `eval` equations for new `liftOn` and `recOn` APIs.
**Don't:** Introduce new lift or recursor APIs without documenting and proving how they compute on constructor inputs.

**Do:** Add a short module-level implementation note that explains why both lemma families are needed.
**Don't:** Keep intentional duplicate lemma families undocumented.

## Heuristic or Approximate Helpers Must Say They Are Heuristic

Docs for guess-based helpers should explicitly state they are best-effort.

**Do:** Say when behavior is heuristic, name the trigger signal, and mention expected false positives or negatives.
**Don't:** Present heuristic declaration filters or name-based detectors as exact logic.

## Remove Escaped Newline Artifacts from Ported Text

Mathport cleanup must leave readable prose in comments and docs.

**Do:** Replace literal `\\n` text artifacts with real line breaks or spaces during cleanup.
**Don't:** Merge docstrings or comments that still contain raw escaped newline fragments from porting output.

## Prefer Fully Qualified Names in Cross-References

Cross-references in docstrings and nearby notes should be linkable and unambiguous.

**Do:** Use fully qualified names such as `CategoryTheory.conj` when referring to declarations in prose.
**Don't:** Use ambiguous short names in prose when a fully qualified reference is available.

## Prefer Declaration References Over File Paths in Notes

Inline comments and docstrings should survive file moves and renames.

**Do:** Refer to declarations by name when pointing readers to related results or definitions.
**Don't:** Use raw file-path pointers as the primary reference in long-lived notes and docs.

## Audit Comment-Fix Output After Namespace Changes

Namespace moves can invalidate automated comment rewrite assumptions.

**Do:** Re-run comment-fix tooling and manually verify docstrings when namespace paths changed in the same PR.
**Don't:** Assume automated comment fixes are complete when declaration namespace context was modified.

## Run Comment-Fix Tooling on Fresh Port Files

Fresh ports often carry comment formatting artifacts that should be normalized before review.

**Do:** Run the repository comment-fix tooling on newly ported files and review the diff for semantic drift.
**Don't:** Skip comment-fix cleanup and leave raw ported comment formatting for reviewers to clean up manually.

## Porting Notes Must Cover Lint and Heartbeat Workarounds

Temporary suppressions and resource overrides need local justification.

**Do:** Add a nearby `Porting note:` that names the failing check when using `@[nolint ...]` or elevated heartbeat limits.
**Don't:** Add lint suppressions or large heartbeat overrides without recording the concrete failure mode.

## Temporary Move-TODO Notes Must Name Destination

When postponing declaration relocation, record the exact target location.

**Do:** Write TODO notes that name the destination module or namespace for a temporary instance or lemma.
**Don't:** Leave vague move later notes with no destination or migration criterion.

## Explain Naming Exceptions in Local Docstrings

When a declaration cannot use the canonical name because that name is reserved or already bound, document the exception at the declaration site.

**Do:** State the canonical name and why the local declaration uses a different name.
**Don't:** Leave naming exceptions undocumented in public APIs.

## Keep `simps` Defaults Unless Escalation Is Required

Projection generation should stay on the default path unless a concrete blocker is present.

**Do:** Keep declarations on `@[simps]` by default and document the concrete reason when switching to `@[simps!]`.
**Don't:** Upgrade to `@[simps!]` without evidence that default `@[simps]` generation is insufficient.

## Update File Docstrings When Adding New Results

When a PR adds significant new results to a file, update the file-level module docstring to reflect the new content.

**Do:** Update the module docstring to mention new lemmas or sections added by the PR.
**Don't:** Leave file docstrings stale after significant new material is added.

**Reference (PR 6253):**
> "Can you make sure that the file docstring is up to date with these new changes?"

## Module Docstrings Belong Before Their Section, Not After

Module-level docstrings for a section should appear before the `section` declaration, not inside or after it.

**Do:** Place the module docstring immediately before `section MySection`, and put `section MySection` just above it.
**Don't:** Put the module docstring after the `section` declaration or in a different location.

**Reference (PR 6286):**
> "I think it would be technically a little bit better to put the module docstring for a section after the start of the section. So please move `section Ordinal` just above the module docstring that documents it. Also elsewhere."

## `##` Section Headers Mark Major Sections in Files

Use `##` markdown headers to mark major sections within long files, especially in 1000+ line files. This aids reader navigation.

**Do:** Add `## Section Name` headers to break up long files into digestible sections.
**Don't:** Keep very long files without any section breaks.

**Reference (PR 6286):**
> "Add a `--! ## The good products span.` section header to break up the Nobeling file."

## Docstrings Should Make Code Human-Readable

Theorem and definition docstrings should communicate the mathematical content, not just restate the identifier names.

**Do:** Write docstrings that explain what the declaration means mathematically, using human-readable language.
**Don't:** Write docstrings that merely restate the identifier or notation without explanation.

**Reference (PR 6269, ocfnash):**
> "I think the doc string is a good place to make things more human-readable. How about: `Let α carry a bounded partial order and suppose f₀, f₁, …, fₙ is a finite sequence in α with f₀ = ⊥, fₙ = ⊤, and such that for all 0 ≤ k ≤ n-1, fₖ₊₁ covers fₖ (i.e., fₖ ≤ fₖ₊₁ and no element in α lies strictly between them)"

## Pretty-Printer and Notation Docs Must Include Round-Trip Examples

**Do:** Add executable examples that show expected pretty output and any known non-round-trip edge case.
**Don't:** Ship pretty-printer or notation behavior changes with abstract warnings only.

## Preserve Existing Docstrings During Cleanup

**Do:** Improve existing docstrings when code changes or wording drifts.
**Don't:** Delete existing docstrings to reduce diff size or to bypass review friction.

## Explain Semantics of Each Nontrivial Argument

**Do:** Document what each control, seed, or accumulator argument means in user-facing definitions.
**Don't:** Leave argument semantics implicit when an API has multiple behavior-shaping parameters.

## Define Specialized Terminology Near First Use

**Do:** Add a short local explanation and source pointer when introducing specialized domain terminology.
**Don't:** Assume readers know niche terminology without any local context in docs.

## Warn Explicitly About Near-Name Non-Equivalences

**Do:** Add explicit module-doc and declaration-doc warnings when a new notion has a name close to an existing notion but different semantics.
**Do:** Include one concrete contrast example in the module docs when confusion risk is high.
**Do not:** Assume readers will infer semantic non-equivalence from type signatures alone.

## Include Standard Alternate Names for Searchability

**Do:** Mention common alternate literature names for major results in module docs and theorem docstrings.
**Do not:** Document major results under only one naming tradition when another name is widely used for lookup.

## Document New Notation in the Module Header

**Do:** Add a notation subsection in module docs whenever a file introduces a new user-facing notation form.
**Do not:** Introduce notation without module-level discoverability text.

## Document Bitvector Signedness and Bit Order Explicitly

**Do:** State whether an API is signed or unsigned and whether indexing is LSB-first or MSB-first in docstrings for bitvector operations.
**Don't:** Use ambiguous directional wording for bitvector semantics without naming bit order and signedness.

## Keep `simps` Coverage Consistent Across API Families

**Do:** Add `@[simps]` coverage, including additive mirrors when relevant, for new definitions in API families that already rely on `simps`.
**Don't:** Introduce new definitions in a `simps`-driven family while leaving projection lemmas unavailable.

## Docstrings Must Explain What Notation Actually Represents

Docstrings for notation-bearing declarations should explain what the notation means, not just restate the notation.

**Do:** Explain what `⟨a, b⟩` represents in the notation declaration (e.g., "the pair whose first component is ...").
**Don't:** Simply restate the notation without semantic explanation.

(PR 3615: "a docstring should explain what the notation actually represents")

## Docstring Capitalization: Definitions vs Structure Fields

Definition docstrings should start with uppercase (complete sentence). Structure field docstrings may start with lowercase.

**Do:** Definition: "Computes the determinant of a square matrix." Field: "the carrier of the subobject"
**Don't:** Force all docstrings to uppercase or all to lowercase

**Reference (PR 4020, PR 4388):** "I notice that some of your docstrings start with a lowercase letter, others with uppercase. Is there a pattern? Anyway, I think I prefer that all docstrings start with an uppercase letter." — then compromise: uppercase for definitions, lowercase for structure fields.

## Docstrings Should Be Complete Sentences, Not Fragments

Docstrings should read as standalone prose.

**Do:** "Computes the greatest common divisor of two natural numbers."
**Don't:** "gcd of nat numbers" (fragment)

**Reference (PR 4020):** "doc-strings should be complete sentences"

## Update Module Docstrings When Implementing TODOs

When a class is implemented that was listed as a TODO in the module docstring, update the module docstring.

**Do:** Remove or update the TODO in the module docstring
**Don't:** Leave TODO comments for features that have been implemented

**Reference (PR 4197):** "This class is mentioned as `TODO` in the module docstring. Should that docstring now be updated?"

## Docstrings for Specialized Concepts Should Include Context

When a docstring uses specialized mathematical concepts, add context.

**Do:** "Can you add a bit of doc for those who are not familiar with descent arguments?"
**Don't:** Assume all readers know the concept without explanation

**Reference (PR 4505):** "Can you add a bit of doc for those who are not familiar with descent arguments?"

## Add Docstring Cross-References to Related Definitions

When a docstring describes a result that relates to another definition in the library, add a cross-reference (e.g., "See `Foo.bar`"). This guides readers to the related API and improves discoverability.

**Do:** "See `Sheaf.isTerminalOfBotCover`" or "For a more explicit version, see `Presieve.ofArrows`"
**Avoid:** Docstrings without references to related library definitions

**Reference (PR 7804, joelriou):** Added cross-reference "See `Sheaf.isTerminalOfBotCover`" to a lemma docstring.
**Reference (PR 7855, joelriou):** "Consider adding a docstring reference to the related `Presieve.ofArrows`"

## Literature References in Docstrings for Major Results

Major results should include references to standard literature.

**Do:** Include references like "https://stacks.math.columbia.edu/tag/00WP" in docstrings for major constructions
**Don't:** Leave major results without any literature pointers

**Reference (PR 4505):** "Can you discuss the relation with, for instance, https://stacks.math.columbia.edu/tag/00WP ?"

## Verbose Comments for Non-Obvious Workarounds

When a workaround is used, add verbose comment explaining the workaround and its rationale.

**Do:** "-- This uses `quote` as the Lean elaborator interprets it, not as a shell quote"
**Don't:** Leave workarounds without explanation

**Reference (PR 4289):** Added verbose comment about curl spec mismatch and quote interpretation.

## Naming Rationale in Docstrings When Abbreviations Are Used

When an abbreviation is used in a name, explain it in the docstring.

**Do:** "`desc` stands for 'description of the universal property'" in a construction docstring
**Don't:** Use unexplained abbreviations in docstrings

**Reference (PR 4505):** "Names `desc` `fac` `uniq` reflect components of `IsColimit`" — naming rationale should be explained.

## Comments Should Explain Actual Error Messages

When comments reference error messages, include the actual error text.

**Do:** "'HDiv, HMul' — these are the Lean 4 error messages about ambiguous notation"
**Don't:** Reference errors abstractly without actual text

**Reference (PR 4275):** "I don't understand what 'HDiv, HMul' means? Is that the literal error message?"

## Docstring Scope in Structures: Applied to Each Field

In structure docstrings, a docstring before a field applies to that field only, not to all fields.

**Do:** Verify the docstring applies to the intended field; don't assume global application
**Don't:** Place docstrings before multiple fields and assume they apply to all

**Reference (PR 4203):** "This gives that docstring to all three of the fields X1, X2, X3. Is that what you wanted?"

## Improve Docstrings Don't Delete Them

When docstrings are incorrect or unhelpful, improve them rather than delete.

**Do:** Fix incorrect docstrings; add explanatory text
**Don't:** Remove docstrings because they're wrong — fix them

**Reference (PR 4555):** "I think the solution should not be '*remove* the docstrings', but rather '*improve* the docstrings'"

## Documentation Must Not Be Added During Porting

During a pure porting PR, do not add documentation.

**Rationale:** Adding docs during port adds to review burden and mixes two concerns. Doc improvements should be a separate PR.

**Reference (PR 4020):** "The docs linter has been disabled in CI. Adding docs should be done separately from porting files."

## Comments Without Context Should Be Removed

Comments that only make sense in their original context should be removed, not kept.

**Do:** Remove comments that are incomprehensible without context
**Don't:** Keep confusing comments "just in case"

**Reference (PR 4304):** "I think just drop this, it's confusing without the context, and doesn't really need to be recorded"

## Porting Note: Why a Mathlib3 Definition Was Removed

When removing a Mathlib3 definition that wasn't ported, note why in a comment or porting note.

**Reference (PR 4401):** "I verified they aren't used in mathlib3, and removed them with a note"


## Document Removed Hypotheses with a `library_note` or Docstring Note

When removing a hypothesis (e.g., `IsDomain` from a ring class), document the change and note whether it represents a deviation from standard definitions.

**Do:** Add a `library_note` or a docstring comment explaining that the hypothesis was removed, why it was previously needed, and what alternative approaches exist.

**Reference (PR 6126):**
> "Just because such a paper exists doesn't mean the definition is right... I think it's still fine to go ahead with this PR, but maybe it'd be nice to leave a note about all this for future work."

> "Defining `IsIntegrallyClosed` with respect to any `Algebra` would probably work fine, at the cost of having to insert more parameters."

## Add Docstrings to Important Public Definitions

Important public definitions should have docstrings, especially when they serve as API anchors.

**Do:** Add a docstring to `IndepSets` kernel definition explaining the meaning of the index `k`.

**Reference (PR 6110):**
> "Can you add a docstring to this one as it is important?"

## Remove Duplicate Docstrings

When a docstring is repeated verbatim in multiple places, consolidate or remove duplicates.

**Do:** Keep one canonical docstring and remove the duplicate.
**Don't:** Duplicate the exact same docstring in multiple lemmas.

**Reference (PR 6127):**
> "This docstring already appears above. Do we want it twice (I have no special opinion on that, just to check this is not an accident)?"

## Document Notation Explicitly in Docstrings

When a definition introduces notation (infix operators, custom symbols), the docstring must explicitly describe that notation.

**Do:** "We denote the trace form of the representation by `B(x, y) = Tr (φ x) (φ y)`" in the docstring.
**Don't:** Introduce notation without describing it in the docstring.

**Reference (PR 6307, jcommelin):**
> "Please mention the notation for these operators."

## New Primed Definitions: Compare to Unprimed Version in Docstring

When a new definition has a primed name (e.g., `foo'`), the docstring must explain what distinguishes it from the unprimed version.

**Do:** Docstring says "Similar to `foo` but ..." when introducing a primed variant.
**Don't:** Leave a primed definition without any explanation of its relationship to the unprimed lemma.

**Reference (PR 6337, eric-wieser):**
> "I think the docstrings for `foo'` should explicitly compare to the unprimed `foo`."

## Use Fully-Qualified Names in Module Docstrings for Affected Files

When documenting which files are affected by a change, use fully-qualified module names in the docstring.

**Do:** "This file modifies the behavior of `Mathlib.LinearAlgebra.Matrix.Determinant`"
**Don't:** Ambiguous references to files without full module paths.

**Reference (PR 6364, ocfnash):**
> "The module docstring should use the fully-qualified name for the affected file."

## Docstrings: Avoid Indentation in Prose

Docstring prose should be flat (no extra indentation) and use fully-applied propositions.

**Do:** `The trace form is `B(x, y) = Tr (φ x) (φ y)`` — flat, no extra indentation
**Don't:** Indented prose inside docstring blocks.

**Reference (PR 6385, eric-wieser):**
> "Docstrings should show fully-applied propositions and not use indentation."

## Use `@[nolint]` When a Docstring Is Genuinely Unnecessary

When a declaration has no meaningful docstring but the linter complains, use `@[nolint]` rather than writing a useless docstring.

**Do:** `@[nolint docBlame]` on declarations that genuinely don't need documentation.
**Don't:** Write filler docstrings just to satisfy the linter when the declaration is self-explanatory.

**Reference (PR 6310, eric-wieser):**
> "You can use `nolint docBlame` if a docstring seems unnecessary."

## Use Backticks for Lean Identifiers and LaTeX for Math Formulas in Docstrings

When a docstring mentions a Lean identifier, wrap it in backticks. When it states a mathematical formula, use LaTeX.

**Do:** `/-- The DFT matrix is given by $V_{p,k} = \zeta^{pk}$. -/`
**Don't:** Write `the DFT matrix is given by V_{p,k} = ζ^{pk}` without backticks or LaTeX formatting

**Reference (PR 6517, ericrbg):**
> "We don't include brackets unless necessary. Mathlib style is for spacing here, it does make things a lot more readable."

## Explain All Abbreviations in Docstrings

When an abbreviation is used in a docstring (e.g., `CS` for commutative semiring), spell it out the first time.

**Do:** `/-- A commutative semiring (CS) ... -/`
**Don't:** Leave unexplained abbreviations that require readers to guess meaning

**Reference (PR 6570, kim-em):**
> "Could we have a doc-string? At least telling me what `CS` stands for. :-)"

## Projections Should Be Named After Their Target Structure, Not the Constructor

When documenting a projection lemma, the docstring should describe the structure being projected into, not the projection mechanism.

**Do:** `/-- `obj S := ⨁ X` constructs the coproduct in `C` -/`
**Don't:** `/-- Constructor for `AB4` -/` when the docstring describes the projection side

**Reference (PR 6504, alexjbest):**
> "Can this be written as `obj S := ⨁ X` like the `∐ X` below?" — the docstring should describe the constructed object.

## Keep Related Material Together in One File

When multiple definitions form a natural group (e.g., `Nat.card` and `Fintype.card` versions of the same lemma), keep them in the same file rather than splitting artificially.

**Do:** Keep both `Nat.card` and `Fintype.card` versions of a cardinality lemma in the same finsupp file
**Don't:** Split related material into different files when they naturally belong together

**Reference (PR 6593, eric-wieser):**
> "This probably belongs in an earlier finsupp file; preferably with identical results for `Prod`, `Pi`, and `Dfinsupp` to keep the API for `Lex` in sync."

## State What the Definition Does, Not What Was Intended

Docstrings should describe the actual behavior of the definition, not the intention behind it.

**Do:** `/-- The adjoint of a partial linear map with respect to the inner product space graph -/`
**Don't:** A misleading name that doesn't describe the actual mathematical content

**Reference (PR 6537, sgouezel):**
> "This definition is a little bit misleading, as you are using the product space `E × F` which has the sup norm, but instead you're using the `L^2` distance."

## Quote LaTeX Formulas in Docstrings for Math Clarity

When a docstring contains mathematical formulas, wrap them in backticks for Lean docs and use LaTeX delimiters for mathematical typesetting.

**Do:** "the form `T(n) = ∑_{i=0}^{k-1} a_i T(r_i(n)) + g(n)`"
**Don't:** Formulas without LaTeX delimiters that render as plain text

**Reference (PR 6583, sgouezel):**
> "Can you add quotes around math formulas in the docstring, like the form `T(n) = ∑_{i=0}^{k-1} a_i T(r_i(n)) + g(n)`?"

## Avoid Duplicate Lemmas: Check for Existing Coverage First

Before adding a new lemma, verify it isn't already covered by a more general existing one.

**Do:** Check whether `finprod_eq_if` covers the case before adding `finprod_prop`
**Don't:** Add a lemma that is a direct corollary of an existing general lemma

**Reference (PR 6543, eric-wieser):**
> "`finprod_eq_if` works, so this lemma is a duplicate."

## `fun _ ↦ 1` Over `λx, 1` for Constant Functions in Docstrings

Lean 4 style prefers `fun _ ↦ ...` over `λx, ...` for anonymous constant functions in docstrings and code.

**Do:** "just set `f` to be the constant function `fun _ ↦ 1`"
**Don't:** "`λx, 1`" in docstrings when the anonymous function is used

**Reference (PR 6640, eric-wieser):**
> "The constant function should be written `fun _ ↦ 1` rather than `λx, 1`."

## `Pi.single` Not `Pi.Single` in Docstrings

When referring to the `Pi.single` API in docstrings, use the lowercase `single` form.

**Do:** "This is in contrast with the design of `Pi.single` or `Set.piecewise`."
**Don't:** `Pi.Single` — the notation is lowercase `Pi.single`

**Reference (PR 6640):**
> "Changed `Pi.Single` to `Pi.single` to match the correct notation name."

## Check All Imports Are Necessary

When adding new imports, verify they are actually necessary — unused imports indicate the code may not be using the intended API.

**Do:** Verify that every import is used by at least one declaration in the file
**Don't:** Add imports that are transitively available without direct use

**Reference (PR 6657, riccardobrasca):**
> "Are all these imports necessary?"

## Universe Polymorphism: Ask Whether It Is Possible

When reviewing a declaration with explicit universe parameters, ask whether universe polymorphism is feasible and would improve generality.

**Do:** Suggest making `{R : Type _}` into `{R : Type u}` with explicit named universe when possible
**Don't:** Accept non-universe-polymorphic declarations without questioning whether polymorphism is feasible

**Reference (PR 6500, tb65536):**
> "I think you should try to make everything universe polymorphic, if possible."

## Document Introduced Notation in Module Header

When a file introduces new notation, describe it in the module header docstring so users know what notation to expect.

**Do:** Add a `Notation` line in the module docstring describing the new symbols and their meanings
**Don't:** Introduce notation like `p.[A]-roots` without any documentation in the module header

**Reference (PR 6740, alexjbest):**
> "It might be nice to add to the module docstring a note about what notation is being introduced."

## Comments That Only Restate Code Are Noise

A comment that merely restates the Lean code provides no value. Write comments that explain *why* or add mathematical context the code cannot convey.

**Do:** `/-- The norm satisfies the ultrametric inequality: `‖x + y‖ ≤ max (‖x‖) (‖y‖)`. -/`
**Don't:** `/-- If `x + y` then `‖x + y‖`. -/` — the Lean already says this

**Reference (PR 6844, ocfnash):**
> "This comment is fine (and actually is consistent with the rest of the comments in this file) but it really just repeats the contents of the Lean. IMHO, we underuse comments as an opportunity to explain the *why*."

## Docstrings Must Be Self-Contained (Reference Other Definitions with Explanation)

When a docstring refers to another definition, it should be self-contained enough to be useful in a tooltip, not just repeat the identifier.

**Do:** `/-- `Equiv.piCongrLeft` as a homeomorphism, swapping the product components. -/` — explains what it does
**Don't:** `/-- See `Monoid.CoprodI.Pair`. -/` — uninformative without reading the referenced file

**Reference (PR 6803, sgouezel):**
> "The docstring is not very informative by itself, since it refers to `Monoid.CoprodI.Pair`. Can you make it more self-contained so that it is useful when it appears in a tooltip?"

## Module Docstrings: Feature Standard Mathematical Names Prominently

When a file implements an object known by multiple names, include the common mathematical name prominently in the module docstring.

**Do:** `/-- Amalgamated products of groups (also known as HNN extensions in the case of a single injection). -/`
**Don't:** `/-- `Monoid.CoprodI` definition... -/` — omits the standard mathematical term

**Reference (PR 6803, sgouezel):**
> "The maths look great, I would just be happy to see more documentation (featuring prominently the word 'amalgamated product' here and there, because it's the name I know for these objects, not the category theory name)"

## Reference Standard Mathematical Terminology in Docstrings

When implementing a result or concept that has a standard mathematical name (e.g., "Fitting decomposition", "Fitting lemma"), include that name in the docstring so it is discoverable by mathematicians.

**Do:** `lemma Fitting_lemma : ...` with docstring `/-- The Fitting lemma: a commutative ring decomposes into... -/`
**Don't:** Lemma with no reference to the standard name, leaving mathematicians unable to find it

**Rationale:** Mathematicians search for "Fitting lemma" in the codebase. Without the terminology in the docstring, the lemma is invisible to mathematical discovery.

**Reference (PR 7487, Eric Wieser):**
> "I was also wondering if the commit message could be improved to mention that this is a Fitting decomposition."
> "Also, could the docstring mention that this is a Fitting lemma?"

## `/-!` vs `/--` — Module vs Regular Docstrings

Use `/--` for regular docstrings on declarations. These appear in documentation and tooltip searches.

Use `/-!` only for module-level documentation blocks. `/-!` does NOT appear in doc search (it is for "internal" module docs that don't need to be discoverable).

**Do:** `/-- Constructor for natural transformations between functors from `WalkingReflexivePair`. -/`
**Don't:** Use `/-!` on regular declarations — it hides them from doc search

**`/-!` is for:** Module-level "here is what this file contains" documentation that doesn't need to appear in API documentation.

**`/--` is for:** Every public declaration (theorem, definition, instance, structure).

**Reference (PR 8081, riccardobrasca):** "`/-!` does something, but I think this is a typo. Similar elsewhere." — `/-!` was used instead of `/--` on declarations, which would hide them from documentation.

## Even Theorems Benefit from One-Line Docstrings

When a theorem has a non-obvious statement, a one-line docstring explaining the mathematical intent helps readers understand without parsing the type.

**Do:** `/-- If `f` is surjective and `g` is a right inverse, `g` is a section of `f`. -/` on a theorem about sections
**Avoid:** No docstring — users must parse the full type to understand intent

**Reference (PR 8212, jcommelin):**
> "Please add these descriptions as docstrings to these results. I understand the names after staring at the type for 5 secs. I guess these natural language docstrings might speed up that process."

## Docstrings on Constructors

When a structure has a constructor, add a docstring explicitly noting what it constructs.

**Do:**
```lean
/-- Constructor for natural isomorphisms with a `reflexivePair`. -/
@[simps!]
def mkNatIso (u : F.obj one ≅ A) (v : F.obj zero ≅ B) (h₁ : ...) (h₂ : ...) : ...
```

**Reference (PR 8013, joelriou):** "Here, we need a specific docstring saying this is an isomorphism."

## Use Complete Words Over Abbreviations in Docstrings

Prefer complete, descriptive names in docstrings over abbreviated forms. If an abbreviation exists in mathlib conventions, use it consistently or spell out the full word.

**Do:** `measure` over `meas`, `cardinality` over `card`
**Avoid:** Shortened forms that reduce clarity

**Rationale:** `meas` appears inconsistently in older files; `measure` is unambiguous and preferred in modern mathlib documentation.

**Reference (PR 8123, sgouezel):**
> "I definitely prefer the barely longer and much clearer `measure`."

## Verbatim Doc Comment Copies Must Be Differentiated

When copying a doc comment from another location, ensure the new doc comment is appropriate for the new context. A verbatim copy that doesn't match the context is misleading.

**Do:** Rewrite doc comments when the context differs; or confirm the copy is exact and appropriate
**Don't:** Copy doc comments verbatim when the context is different — the comment may become inaccurate or misleading

**Reference (PR 8100, dwrensha):**
> "This doc comment is a verbatim copy of the `Result.isRat` comment. Did you mean to have something different here?"

## Document Universe Level Restrictions in Characteristic Predicates

When a predicate or class is mathematically more restrictive in universe levels than a concrete construction (e.g., a characteristic predicate vs. a concrete `TensorProduct.lift`), add an explanatory code comment noting the limitation and why it exists.

**Do:**
```lean
-- This predicate is weaker than the concrete construction because of `P`'s universe level
-- must be small relative to some universe level. I am unsure how to prevent this.
class IsTensorProduct (flippedTmul : N →ₗ[R] M →+ X) :=
  (lift ⦃P : Type uX⦄ [AddCommMonoid P] ...)
```
**Don't:** Leave universe level restrictions unexplained when the predicate is less general than the concrete construction

**Why:** Mathematically equivalent predicates can have different universe polymorphism behavior. Documenting the restriction helps future maintainers understand whether it is an intentional limitation.

**Reference (PR 8536, jjaassoonn):**
> "This characteristic predicate is more restrictive in universe levels compared to concrete `TensorProduct.lift`... I am unsure how to prevent this."

## Document Topology Compatibility for Transitional Structures

When introducing metric/topological constructions that are intentionally not yet registered as canonical instances, docstrings should state how they relate to the existing topology and whether refactoring is planned.

**Do:** Explicitly document whether the induced topology is intended to coincide with the standard one.
**Do:** State whether the construction is an intermediate step or long-term API.
**Don't:** Leave topology-equivalence intent implicit in PR discussion only.

**Rationale:** Without this note, future maintainers can accidentally register competing topologies or miss migration intent.

## Align Titles and Docs with Actual Theorem Scope

For theorem-heavy files, PR title, module docstring, and declaration docs must describe the exact result proved.

**Do:** Name and document results as subresults when they are subresults.
**Do:** Explicitly mention nonconstructive ingredients when ordinals/cardinals/classical principles are used.
**Don't:** Present a subresult as the full named theorem, or label a development constructive when core ingredients are nonconstructive.

**Rationale:** Overclaiming scope or constructivity misleads readers and creates maintenance confusion.

**Reference (PR 8996, fpvandoorn):**
> "You're not proving the Knaster–Tarski theorem ... update the title/description + module doc."
> "I don't think you should claim that this proof is constructive."

## Add "Main Definitions" Structure for Definition-Heavy Modules

When a file introduces many new definitions, structure module docs with explicit sections and implementation notes.

**Do:** Add a `Main definitions` block and list major definitions and notation semantics.
**Do:** Clarify overloaded symbols when the meaning is non-obvious (for example, what `1` denotes in a function-algebra setting).
**Don't:** Leave definition-heavy modules with unstructured prose that hides key entry points.

**Reference (PR 8900, b-mehta):**
> "There's a bunch of definitions in this file, I'd say a `## Main definitions` would be very valuable."

## Explain Representation Choices in Public Definition Docstrings

When introducing a new representation-level API, docstrings should justify key design choices.

**Do:** Document why a representation uses a specific container and ordering (for example, list vs sequence, descending vs ascending).
**Don't:** Leave representation choices implicit when multiple plausible designs exist.

**Rationale:** Representation decisions affect downstream theorem shapes and expected rewrite directions.

**Reference (PR 9085, YaelDillies):**
> "Could you please also explain why ... list rather than ... sequence, and why downward rather than upward?"

## Fully Qualify Names in Docstrings When Docgen Linking Is Fragile

Backticked names in docstrings should resolve reliably in generated docs.

**Do:** Use fully qualified declaration names in docstrings when short names fail to resolve.
**Don't:** Rely on local aliases in docstrings if they produce broken links in generated documentation.

**Rationale:** Broken doc links reduce discoverability and make API docs harder to navigate.

**Reference (PR 9082, YaelDillies):**
> "`destutter'` won't turn into a link ... unless you fully qualify the name."

## Explain Why New Structure Fields Exist

When adding a new field to an existing structure, document why it is needed, especially when the goal is definitional equality control.

**Do:** State the default meaning and explain why an override/custom field is introduced.
**Don't:** Add a new field with only a restatement-style docstring or no rationale.

**Rationale:** Future maintainers need to know whether the field is mathematical content or a definitional-transport mechanism.

**Reference (PR 9153, Vierkantor):**
> "Let's explain why this field needs to be added."

## Document Preferred User-Facing Entry Points

If both low-level and high-level versions are exported, docstrings should tell users which one to prefer.

**Do:** Add a short note such as "prefer `foo` over `fooHom` for everyday use."
**Don't:** Leave both entry points undocumented so users must infer intended API layering.

**Rationale:** Preference notes reduce churn and keep users on stable public surfaces.

**Reference (PR 9113, riccardobrasca):**
> "Can you add ... that `galRestrict` should be preferred over `galRestrictHom`?"

## Document Non-Obvious Hypotheses in Theorem Docstrings

When a theorem has an assumption that looks unusually strong, docstrings should explain why that assumption is present and what behavior fails without it.

**Do:** Add one sentence in the theorem docstring that explains the role of the non-obvious hypothesis and intended use.
**Don't:** Rely on namespace placement alone to justify a surprising hypothesis.

**Rationale:** Readers should understand whether an assumption is mathematically essential or a convenience choice.

**Reference (PR 9203, eric-wieser + YaelDillies):** review discussion requested clearer documentation for an affine-independence assumption.

## Record Temporary Theorem Limitations in Docstrings

When a theorem currently exposes only a proposition-level or otherwise limited form due implementation constraints, document that limitation and TODO in the docstring.

**Do:** state the current limitation and the blocker for the stronger/constructive variant.
**Don't:** leave limitation context only in review threads.

**Reference (PR 9308, YaelDillies/jcommelin):** reviewer requested explicit doc wording for current induction limitations.

## Verify Formula-Heavy Doc Edits with Rendered Preview

Doc-only edits with dense mathematical formulas should be validated with rendered preview before merge.

**Do:** include or reference a rendered preview check for formula layout.
**Don't:** merge formula-heavy doc changes without rendering validation.

**Reference (PR 9318, acmepjz/alreadydone):** formula doc fix was checked with preview tooling before merge.

## Document Formula Provenance for Generated Expressions

When declarations include large formulas generated by CAS tooling (for example Sage), docstrings should record provenance and reproducibility hints.

**Do:** mention whether formulas are copied from a reference, generated by script, or derived from another coordinate model; add a pointer to the source when available.
**Don't:** leave large generated expressions undocumented, forcing reviewers to reverse-engineer origin and trust assumptions.

**Rationale:** provenance notes make later refactors and bug reports tractable for symbolic-heavy developments.

**Reference (PR 9417, riccardobrasca):** review requested file-level doc context explaining where the projective coordinate formulas came from.

## Keep `↔` Docstring Wording Aligned with Statement Direction

When theorem names or statements are edited, the docstring wording for two-way statements must be rechecked against the final `↔` direction.

**Do:** update doc prose and naming together when the statement direction or sides are reordered.
**Don't:** leave stale direction wording in docstrings after theorem refactors/renames.

**Reference (PR 9602):** review flagged a docstring with swapped implication direction relative to the theorem statement.

## Add `Implementation notes` for Non-Obvious Design Choices

When a definition uses a non-obvious level of generality or a deliberate technical compromise, document that choice explicitly in a short `Implementation notes` section.

**Do:** explain why the chosen abstraction level was selected and what tradeoff it preserves.
**Don't:** leave key design rationale only in review comments.

**Reference (PR 9651):** reviewers requested an explicit `Implementation notes` section for linear-disjointness design choices.

## Batch 105 Signals (PRs 10500-10599)

### Keep PR-Journey Rationale Out of Declaration Docstrings

Declaration docstrings should explain the declaration, not narrate why the PR was opened.

**Do:** keep declaration docstrings focused on mathematical meaning, usage, and statement intent.
**Don't:** put PR-process rationale (for example "why I made this PR") into declaration docstrings; move that context to the PR description.

**Reference (PR 10597, YaelDillies):**
> "Those docstrings read like \"Here's the reason I made a PR\" ... They would fit better in your PR description"

### Do Not Use `See also` Notes as a Substitute for CI-Tracked Coupling

`See also` notes help discovery, but they do not enforce semantic synchronization.

**Do:** encode critical relationships through theorem statements/proofs that reference canonical lemmas, so CI catches drift.
**Don't:** rely only on docstring `See also` links for cross-API coupling where proof-level dependency is expected.

**Reference (PR 10551, eric-wieser):**
> "See also in the docstring isn't checked by CI and doesn't link in VSCode."

## Batch 108 Signals (PRs 10800-10899)

### Move Terminology Clarifications from PR Threads into Docstrings

If reviewers flag ambiguous mathematical terminology, keep the clarification in source docs rather than only in PR conversation.

**Do:** add a docstring sentence that disambiguates which notion is intended when names are overloaded in the literature.
**Don't:** leave terminology disambiguation only in PR comments/description where future readers will not see it.

**Reference (PR 10856, sgouezel):**
> "I am just asking for a clarification in the docstring of which notion of Baire-measurability you are talking about here."

### Add Implementation Notes for Counter-Intuitive Recursive Definitions

When a construction is mathematically subtle (for example inverse definitions extracted from recurrence equations), document the idea briefly.

**Do:** include an implementation note (or pointer) that explains the defining recurrence/intuition and major special-case behavior.
**Don't:** present only the final recursive code without narrative guidance when reviewers explicitly ask for mathematical explanation.

**Reference (PR 10866, faenuccio):**
> "It is probably worth it adding a small implementation note explaining how this inverse is defined, because it is quite counter-intuitive..."

## Formula Provenance for Generated Mathematical Expressions

When code includes large generated formulas (e.g., from CAS scripts or papers), provenance notes are expected in docstrings or nearby comments.

**Do:** Add docstring: `/-- Formulas from [source], see [reference] --/` or explain origin
**Don't:** Leave large mathematical formulas unexplained

**Rationale:** Generated formulas from external sources need traceability for future maintainers.

**Reference (PR 9417, riccardobrasca, kbuzzard):**
> "Could you add a docstring to the file explaining where the formulas for the group law come from?"

## Explain Non-Obvious Design Choices in Docstrings

When a definition name might seem redundant with an existing API, docstring must briefly explain the design choice.

**Do:** `/-- \`group_on\` is distinct from \`add_equiv\` because ... --/`
**Don't:** Leave readers to infer from implementation why a similar-looking definition exists

**Reference (PRs 9403/9404, loefflerd):**
> "Why is `group_on` not just called `add_equiv`? I had to look at the docstring to understand."

## Add Cross-References for Known Workarounds in CI/Build Files

When adding CI/workaround hacks, add a comment referencing the upstream Zulip thread or GitHub issue.

**Do:** `/-- See https://leanprover.zulipchat.com/... for discussion --/`
**Don't:** Leave workaround undocumented

**Reference (PR 9450, eric-wieser):**
> "I think it might be worth cross-referencing a Zulip thread or Lean 4 issue here, as this feels like a hack..."

## Copyright Year Matches File Creation Date

Verify copyright year reflects when the file was originally created, not the current year.

**Do:** Copyright year = file creation year
**Don't:** Copyright year = current year when updating files

**Reference (PR 9428, YaelDillies+jcommelin):**
> "Can you make sure the year is correct?" / "Shouldn't it be the year that this file was created?"

## Wrong Docstring Variable Names Should Be Corrected

When a docstring references the wrong variable name, correct it during review.

**Do:** Keep docstring variable names in sync with actual code
**Don't:** Leave mismatched variable names in docstrings

**Reference (PR 9436, alreadydone):**
> "Please correct references to `W` in the docstrings that should actually be `V`."

## Add Remark When Definition Compiles But Is Not Mathematically Sensible

For definitions that compile but require stronger conditions than stated, add an explicit remark.

**Do:** `/-- Note: this definition is not mathematically sensible if R isn't a field (even though it compiles) --/`
**Don't:** Leave definitions that silently compile under weaker conditions

**Reference (PR 9433, kbuzzard):**
> "You might want to make the remark that this definition is not mathematically sensible if R isn't a field (even though it compiles)."

## `$\mapsto$` (Unicode Arrow) Preferred over `=>` in Mathlib

In docstrings and proof comments, `\mapsto` (`↦`) is preferred over `=>` for lambda arrow notation.

**Do:** `fun x ↦ x + 1`
**Don't:** `fun x => x + 1` in mathlib docstrings/prose

**Reference (PR 9576, grunweg):**
> "`\mapsto$` is slightly preferred over '=>'."

## Remove `TODO:` When Addressed

Actively remove `TODO:` comments when the described limitation is fixed, rather than leaving stale TODOs.

**Reference (PRs 9547, 9556):**

## Topological Variable Names: X/Y/Z over Greek α/β/γ

In topology files, prefer concrete type names `X Y Z : Type*` over Greek letters `α β γ : Type*`.

**Reference (PR 9544):**

## Non-Obvious Performance Issues Need `TODO:` Comments

When code has non-obvious performance issues or workarounds, leave a comment explaining the why.

**Reference (PR 9671, sgouezel):**
> "Can you leave a comment explaining that?" — when dot notation causes timeouts with unknown reason

## Diff Hygiene: Avoid Style-Only Changes

Don't include style-only changes to lines that aren't otherwise modified — needlessly increases diff and review burden.

**Reference (PR 9617, j-loreaux):**
> "in the future it would be nice if these kinds of changes were avoided because they needlessly increase the diff"

## Whitespace After Section Heading

Leave a blank line after `section Foo` for readability.

**Reference (PRs 9633, 9635, sgouezel+ocfnash):**

## `/-!` Section Header for Module Docstrings

Module-level docstring section headers use `/-!` (double-bang) not `/-` for visible sections in docs/VSCode.

**Reference (PR 9734, kim-em):**
> "Use `/-! ### Derivatives -/`"

## `## Main declarations` Section for New Files

New files should include a `## Main declarations` section listing key definitions at the top for discoverability.

**Reference (PR 9734, jcommelin):**
> "Please add a list with the main declarations"

## Docstring Syntax: `/-- --/` vs `/- -/`

`/-- --/` is a docstring (visible in docs/VSCode mouseovers); `/- -/` is a plain comment. Use double-dash for docstrings.

**Reference (PR 9734, dupuisf):**
> "`/- this -/` is a comment, `/-- this --/` is a docstring"

## Every File Needs a Clear Theme

Files without a unifying theme make it hard for contributors to navigate. Split by conceptual theme, not arbitrary collection.

**Reference (PR 9815, YaelDillies):**
> "There's no theme here, so it will be hard for people to get a sense of where lemmas should go"

## Module Docstring Dates: Use Earliest Content Date

Use the earliest meaningful date (earliest commit that introduced the content), not the file creation date.

**Reference (PR 9815, YaelDillies):**
> "Just pick the earlier date"

## Section-Level Docstrings with Standard Theorem Names

When generalizing from a specific case to a general case, add a docstring at section start explaining the mathematical relationship with standard theorem names.

**Reference (PR 9832):**

## Full Stops in Docstrings: Not a Priority

Don't worry too much about full stops at the end of doc comment sentences.

**Reference (PR 9856, j-loreaux):**
> "I wouldn't worry too much about the full stops"

## Justify Scope Changes

Even "easy" chore PRs need explanatory comments for notation scope changes.

**Reference (PR 9840, YaelDillies):**

## Docstrings Must Include Key Theorem Statements

Docstrings should include the key theorem statements they're documenting.

**Reference (PR 9943, alexjbest):**

## "Closure of F in E" over "Closure of E/F"

Prefer "closure of F in E" over "closure of E/F" in docstrings.

**Reference (PR 9947):**

## Docstrings for Tactics Should List Rewrite Rules

Tactic docstrings should list the rewrite rules the tactic uses.

**Reference (PR 9946, ocfnash):**

## Abbreviations Need Docstrings Too

Even abbreviations like `sD` need docstrings explaining what they stand for.

**Reference (PR 10004, sgouezel):**
> "Add a docstring explaining the abbreviation `sD`"

## New Concepts Need Docstrings

When introducing a new concept like `tsupport`, add a docstring explaining it.

**Reference (PR 10010):**

## Docstrings Must Accurately Describe Definitions

Docstrings should not contain spurious adjectives — remove inaccurate descriptions.

**Reference (PR 10057, kbuzzard):**
> "Remove 'commutative' from the docstring of this def?"

## Complex Design Decisions Need Comments

Complex decisions (e.g., convoluted axiom design) need explanatory comments in docstrings.

**Reference (PR 10079, j-loreaux):**
> "I think the docstring could be more explicit about what the `mul_compr₂_*` axioms are saying"

## Document Simp-Normal Form Formally

When establishing a simp normalization strategy, document it formally as a doc section in the source.

**Reference (PR 10076, j-loreaux):**
> "I think the docstring is describing the desired simp-normal form"

## Public Helper Theorems Need Docstrings

Don't make potentially reusable helpers private — give them docstrings.

**Reference (PR 10031, 10024):**

## Don't Add New Definition/API Without Second Application

A new conceptual definition needs concrete second-use justification before API investment.

**Reference (PR 10139, sgouezel):**
> "I don't think so, because we have just one application for now. I will reconsider when we have a second application"

## Docstrings Must Not Be Self-Referential

**Reference (PR 10147):**

## Every Structure Field Needs Documentation

**Reference (PR 10159):**

## Module Docstrings for Non-Trivial Proof Strategy

**Reference (PR 10148):**

## Empty Docstrings = Bad Practice

Empty docstrings should use `nolint` attributes rather than being left empty.

**Reference (PR 10256):**

## File Docstrings Must Stay Accurate as Content Changes

**Reference (PR 10256):**

## Notation Docstrings Need Precedence Examples

Notation docstrings should include concrete precedence examples.

**Reference (PR 10280, kmill):**

## File-Level Overview Docstrings for Large PRs

Large PRs adding new theory should include file-level overview docstrings explaining the mathematical content.

**Reference (PR 10377, loefflerd):**

## Module Docstring with Section-Header Comment for New Lemma Families

When starting a new lemma family, add a section-header comment documenting the family scope.

**Reference (PR 10327, jcommelin):**
> `/-! \`IsRelPrime\` enjoys desirable properties in a decomposition monoid. -/`

## Literature Reference in Docstrings

Module docstrings for new theory should include formal literature references.

**Reference (PR 10415):**
> "We should also add a reference to the literature in the doc string. [egno15]"
