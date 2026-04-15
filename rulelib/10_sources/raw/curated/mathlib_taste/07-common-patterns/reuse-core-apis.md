# Reuse Core APIs

## Check Core and Mathlib Before Adding Helpers

Before introducing a helper, check whether Lean core or existing mathlib already provides it. Reuse canonical primitives.

**Examples of reusable core APIs:**
- `getAppFn` / `getAppArgs` — not bespoke parsing
- `forallTelescope` — not manual telescope builders
- `getConstInfo` — not raw constant inspection
- `List.splitAt` — not custom split logic

## Use Explicit Core Operators When Notation Picks the Wrong Instance

When overloaded notation resolves to an unintended instance path, call the intended core operator explicitly.

**Do:** Use explicit operator entry points such as `Pow.pow` when notation resolution changes theorem meaning.
**Don't:** Keep ambiguous notation and patch around it with extra coercions.

## Use Structured Process APIs for External Commands

When running external tools from Lean, keep command shape explicit and shell-free.

**Do:** Use process APIs with separate command and argument arrays.
**Don't:** Build shell command strings via interpolation or concatenation.

## Prefer Source Headers Over Filename Heuristics in Port Tooling

Port-tracking automation should use declared module metadata, not guessed path transforms.

**Do:** Parse module identity from authoritative file headers or import declarations when mapping port status.
**Don't:** Infer module identity from lossy filename normalization heuristics.

## Validate External Tool Versions Before Running Workflows

If a workflow depends on specific external-tool features, check minimum supported versions up front.

**Do:** Probe tool versions at startup and print actionable minimum-version errors.
**Don't:** Start network or cache workflows and fail later with opaque behavior caused by an outdated tool.

## Use Fail-Fast Network Flags in Automation

Automation that downloads metadata or artifacts must treat HTTP failures as hard failures.

**Do:** Pass fail-fast flags such as `--fail` alongside explicit error output flags for `curl`.
**Don't:** Continue parsing responses when HTTP requests failed.

## Keep Tooling Defaults Portable

Automation defaults should rely on tools commonly present in CI and developer environments.

**Do:** Prefer `tar` and `gzip` as default archive tooling.
**Don't:** Make less-portable tooling the default archive path.

## Read Secrets from Environment Variables

Credentials should be injected by environment, not embedded in code paths.

**Do:** Read upload tokens and credentials from environment variables.
**Don't:** Hardcode secrets or encode them directly in command arguments.

## Keep Shared Helpers in the Package That Owns the Type

Cross-package helper APIs should live in the upstream package that owns the extended type.

**Do:** Upstream widely shared helpers to core or the owning package.
**Don't:** Keep long-lived cross-package glue in package-local compatibility directories.

## Keep Notation Support Lemmas with the Notation Owner

Notation-specific helper lemmas should live next to the notation definition.

**Do:** Add notation bridge lemmas in the file that defines the notation and its canonical API.
**Don't:** Keep long-lived notation helper lemmas in unrelated feature files just because a port touched that file.

## Generalize Positive Subobject APIs Through Existing Nonneg Abstractions

**Do:** Define shared nonneg subobject constructors and lemmas in canonical nonneg or subobject files first, then expose specialized aliases where needed.
**Don't:** Duplicate near-identical positive-subtype infrastructure in specialized files when the general nonneg API already covers the behavior.

## Expose Coupled Meta Features Through One Entrypoint Module

When helper typeclasses and deriving machinery must be imported together for correctness, provide a single user-facing module.

**Do:** Offer one canonical import that bundles required helper classes and replacement instances.
**Don't:** Require users to manually combine partial imports that can miss critical instances.

## Reuse Core Tactic Machinery, or Explain the Divergence

If Lean core already has the tactic infrastructure (e.g., split-if simplification context/discharger), reuse it.
If mathlib intentionally diverges (for compatibility or behavior parity), leave an explicit comment/doc note explaining why.

## Register `aesop` Ext Rules Through Tactic Entry Points

`aesop` ext automation should be registered as tactic rules, not plain apply lemmas.

**Do:** Register ext automation with the tactic-shaped entrypoint and place shared helpers in a module importable by all consumers.
**Don't:** Register raw ext helpers as apply lemmas or place shared registrations in modules that downstream files cannot import.

## Promote Repeated Elementwise Rewrites to Shared Attributes

When many proofs need the same elementwise rewrite bridge, promote it once in a shared owning module.

**Do:** Add shared elementwise simp attributes such as `attribute [elementwise (attr := simp)] ...` in the owning concrete-category layer.
**Don't:** Repeat local `comp_apply` rewrite scaffolding across many proofs when one shared elementwise attribute can discharge the same pattern.

## Use Canonical Try-This APIs Instead of Parallel Stubs

Tactic suggestion infrastructure should converge on the active upstream API.

**Do:** Rewrite suggestion tooling to the current Try-This API entrypoints when they exist.
**Don't:** Keep or add parallel reimplementations of deprecated Try-This stubs.

## Prefer Idiomatic Core Building Blocks

Use core idioms (`mkFVar`, core traversals) over bespoke structures. Prefer `withMCtx`, `Lean.Meta.transform`.

## Use Core Private-Name Helpers

Metaprogramming code should not assume the current string encoding of private declaration names.

**Do:** Use helpers such as `privateToUserName?` and `mkPrivateName`.
**Don't:** Parse or construct private names with hardcoded string rules.

## Split Independent Tactic Evaluators into Separate Extensions

Rule evaluators with different semantics should remain separately registered.

**Do:** Put each evaluator in its own tactic extension when they solve different normalization tasks.
**Don't:** Bundle unrelated evaluators into one extension just because they share a file.

## `elab_rules` Over Manual Elaboration Attributes

Use `elab_rules` rather than `@[commandElba]`, `@[termElab]`, or `@[tactic]`.

## `elab_rules` Pattern for Extending Existing Syntax

When adding behavior to existing tactics, use pattern-based `elab_rules` and avoid fresh `elab` declarations that shadow existing implementations.

**Do:** `` elab_rules : tactic | `(rfl) => ... ``
**Don't:** Add a fresh `elab` declaration for an existing tactic syntax.

## `saveState` / `restore` for Tactic State

Use core state/context helpers (`saveState`, `restore`, `withNewMCtxDepth`) and `MetaM`-level implementations over bespoke `TacticM` combinator stacks.

## Keep Unpickled Region Lifetimes Explicit

Unpickled data is tied to region lifetime and must not outlive its backing region.

**Do:** Use `withUnpickle` or keep the returned `CompactedRegion` alive for the full usage scope of the decoded value.
**Don't:** Project the decoded value and drop region ownership early.

## `Term.addTermInfo'` + `mkConstWithLevelParams` for IDE Info

For elaborator-generated declarations, use canonical constant paths so editor features (doc hover, go-to-definition) work correctly.

**Do:** `Term.addTermInfo'` + `mkConstWithLevelParams`
**Don't:** `ConstantInfo.value!` — breaks server doc display

## Avoid Raw Syntax Indexing

Do not use direct syntax accesses like `stx.raw[0][2]`. These are brittle and untyped.

**Do:** Use `Lean.Meta.transform` or typed syntax traversals

## Enter Main Goal Context Before Tactic Elaboration

**Do:** Start user-facing tactic elaborators with `withMainContext` before reading local hypotheses or reverting context.
**Don't:** Manipulate local goals and hypotheses from a tactic elaborator before entering the goal main context.

## Strip Metadata Before Expr Head Matching

**Do:** Use metadata-safe decomposition such as `e.consumeMData.getAppFnArgs` when matching expression heads in metaprograms.
**Don't:** Match directly on raw expressions when metadata wrappers can hide the real head symbol.

## Handle Malformed Syntax Without Panicking

Parser recovery may inject missing nodes, so elaborators must fail gracefully.

**Do:** Validate recovered syntax and raise structured errors with source locations.
**Don't:** Use panic-style assumptions that malformed syntax cannot reach elaboration.

## Prefer Explicit Subtype Coercion Lambdas in API Statements

When writing user-facing statements over subtype coercions, prefer explicit lambda coercions.

**Do:** Write `(fun x : s => (x : α))` in theorem statements and examples.
**Don't:** Prefer projection constants like `Subtype.val` in user-facing statements when the explicit lambda form is clearer.

## Prefer Readable Type-Ascription Coercions Over `FunLike.coe`

User-facing theorem statements should prioritize readable coercion forms when elaboration allows.

**Do:** Use type ascription forms such as `(e : α → γ)` in statements and examples when they elaborate cleanly.
**Don't:** Expose raw `FunLike.coe` in statement surfaces unless coercion elaboration forces it.

## Use Broad Internal-Declaration Predicates in Meta Filters

Metaprogramming filters should exclude all implementation-detail declarations, not just one subtype.

**Do:** Use broad predicates such as `isImplementationDetail` for filtering internal declarations.
**Don't:** Filter only by narrow predicates such as `isAuxDecl` when broader implementation-detail declarations can still leak.

## Remove Deprecated Helpers Once Replacements Exist

Do not keep deprecated aliases that just add noise without providing value.

## Prefer `Simp.Result` over Manual `Expr × Expr` Plumbing

For simp-driven tactics, `Simp.Result` has a rich API and is more readable than manual `Expr × Expr` pairing.

## Thin Wrappers Need Broad Reuse Justification

A definition that is just a simple composition of existing APIs is only worth adding if it has wide reuse.

**Do:** Inline at use sites if only used 1–2 times
**Don't:** Add a named definition for every local composition pattern

## Add Owning-Namespace Wrappers When They Remove Repeated Type Ascriptions

Some wrapper declarations are worthwhile when they restore notation ergonomics and reduce repeated explicit coercion or type-ascription noise.

**Do:** Add canonical wrappers in the owning namespace when repeated explicit base-constructor usage harms readability.
**Don't:** Patch readability with ad hoc local notation or repeated explicit type ascriptions when a stable owning-namespace wrapper is appropriate.

## Keep Mathport Syntax Reachable Through `Mathlib.Mathport.Syntax`

When tactic syntax is moved or removed, preserve mathport entrypoint compatibility.

**Do:** Add compensating imports so mathport-used syntax remains reachable from `Mathlib.Mathport.Syntax`.
**Don't:** Remove or move syntax declarations without updating the mathport syntax entrypoint.

## Use Lean 4 Indexed and Set Lattice APIs

Prefer current indexed and set-lattice API names when writing declarations, proofs, and docs.

**Do:** Use `unionᵢ`, `interᵢ`, `unionₛ`, `interₛ`, `supᵢ`, `infᵢ`, `csupᵢ`, `cinfᵢ`, `supₛ`, and `infₛ`.
**Don't:** Add new code that uses legacy names such as `Union`, `Inter`, `Sup`, `Inf`, `supr`, or `infi`.

## Prefer Stable Identifier APIs Over Name-Based Context Scans

Metaprograms should read local declarations through stable identifier APIs.

**Do:** Access hypotheses through `FVarId` operations such as `getDecl`.
**Don't:** Depend on user-name scans of local context for tactic-state updates.

## Replace Removed Lemmas with Canonical Rewrites

## Reuse Canonical Filter-Set Bridge Lemmas

**Do:** Rewrite neighborhood-set and filter-set equivalences through `set_eventuallyLE_iff_mem_inf_principal`, `set_eventuallyLE_iff_inf_principal_le`, and `set_eventuallyEq_iff_inf_principal`.
**Don't:** Re-prove `nhdsWithin` equivalences with manual filter extensionality when these canonical bridge lemmas already cover the statement.

## Promote Invertibility Transport to Reusable Lemmas

**Do:** Add canonical transport lemmas such as `IsUnit.op` and `IsUnit.unop` once and reuse them downstream.
**Don't:** Duplicate near-identical nonzero-specialized proofs in each downstream file when one reusable invertibility lemma can discharge all variants.

When upstream removes a lemma, migrate to the current canonical rewrite path.

**Do:** Rewrite proofs using maintained canonical lemmas.
**Don't:** Reintroduce removed lemmas as local compatibility shims without strong need.

## Normalize CLI Paths Before Lookup

Cross-platform tooling should normalize user path input before key matching.

**Do:** Convert path strings into normalized `FilePath` values before cache or map lookup.
**Don't:** Compare raw path strings that differ by platform separator conventions.

## No Duplicate Syntax Declarations Across Port and Main Implementations

When promoting a partially ported tactic or command, keep one canonical syntax declaration.

**Do:** Move canonical syntax out of compatibility stubs and let the main implementation own it.
**Don't:** Keep duplicate syntax declarations in both `Mathport.Syntax` and the implementation file.

## Preserve Syntax Shape While Gradually Implementing Behavior

Partial tactic ports should preserve parser compatibility first, then fill behavior incrementally.

**Do:** Keep the full syntax surface and use explicit unsupported-branch handling for options not yet implemented.
**Don't:** Shrink or fork syntax just to match the currently implemented subset.

## Reuse Shared Error-Decoration Helpers

Layered tactic error reporting should reuse shared helper utilities.

**Do:** Use existing shared helpers such as `Std.Tactic.Lint.decorateError` when adding contextual error messages.
**Don't:** Reimplement local error-decoration wrappers before checking existing shared helpers.

## Prefer Dot-Notation Functor Mapping APIs

Functor mapping calls should use the canonical object-oriented call shape once available.

**Do:** Use forms like `F.mapCone c` and `F.mapCocone c`.
**Don't:** Keep legacy call forms such as `Functor.mapCone F c` after dot-notation support is in place.

## Use Namespace-Qualified Forms When Dot Notation Cannot Apply

Dot notation is preferred when available, but some declarations cannot be called by dot notation due argument shape.

**Do:** Use the canonical namespace-qualified declaration form when dot notation does not elaborate.
**Don't:** Force dot notation by reshaping declarations away from the canonical API.

## Instantiate Metavariables Before Goal-Shape Checks

**Do:** Run `instantiateMVars` on goal types before checking predicates such as `isProp` or pattern-matching on target shape.
**Don't:** Decide tactic applicability from raw goal types that still contain unresolved metavariables.

## Clean Annotations Before Head-Symbol Matching

Expression-shape checks should ignore metadata and annotation wrappers.

**Do:** Run `instantiateMVars` and then `cleanupAnnotations` before `getAppFnArgs` or head-symbol pattern matching.
**Don't:** Pattern match on raw expressions that still carry metadata, annotation wrappers, or unresolved metavariables.

## Prefer `Fin.castAdd` and `Fin.natAdd` Over Coercion Chains

**Do:** Use explicit `Fin` transport combinators such as `Fin.castAdd` and `Fin.natAdd` for index arithmetic.
**Don't:** Depend on implicit coercion chains between different `Fin` sizes in reusable API code.

## Keep Quoted Proof Builders Shallow

**Do:** Structure quoted helper proofs so each `q` step applies one focused lemma and uses direct reflexive subproofs where possible.
**Don't:** Build deep quoted proof terms with layered manual plumbing that increases kernel checking depth.

## Keep Automation Behavior Deterministic Across Tool Variants

## Keep Membership Work in Set-Like Structures Until Output

Set-membership checks in utility code should stay in set-like containers through the main algorithm.

**Do:** Keep import or declaration collections in structures like `NameSet` during deduplication and membership testing, then convert to arrays or lists only for final output.
**Don't:** Convert to arrays early and repeatedly run linear membership scans in inner loops.

Automation should produce one predictable output surface across developer machines and CI.

**Do:** Enforce required tool semantics up front or fail with an actionable setup error.
**Don't:** Accept environment-dependent formatting or rewrite behavior across contributors.

## Stage Downloads and Rewrites Through Temporary Paths

External fetches and file rewrites must avoid leaving partial outputs after interruption.

**Do:** Write to temporary paths first and move into place only after successful completion.
**Don't:** Stream directly into final target files when partial writes can corrupt workspace state.

## Normalize Line Endings Before Hashing Source Text

Cross-platform hashing must be invariant under line-ending conversion.

**Do:** Canonicalize source text line endings before computing content hashes.
**Don't:** Hash raw text with platform-specific line endings when hash equality is used for cache keys.

## Route Version-Conditional Tool Calls Through One Helper

Fallback binaries and system binaries should share one invocation path.

**Do:** Call external tools through a single helper that selects the validated binary.
**Don't:** Scatter direct command invocations across call sites when compatibility fallback logic exists.

## Prefer `Term.elabAppArgs` for Dependent Application Elaboration

Tactics that apply expressions to generated arguments should use term-elaborator helpers.

**Do:** Use `runTermElab` with `Term.elabAppArgs`, then synthesize synthetic metavariables before building equalities.
**Don't:** Hand-roll dependent application elaboration with manual `mkAppN` plumbing and ad hoc metavariable checks.

## Run Term Elaboration in Main Context

Tactic elaboration must use the active local context and goal metadata.

**Do:** Wrap tactic term elaboration in `withMainContext` before calls such as `elabTermWithHoles`.
**Don't:** Elaborate tactic terms outside the main context and patch missing locals afterward.

## Respect Documented Core API Return Shapes

Core tactic APIs often return structured tuples with semantic ordering.

**Do:** Destructure tuple results in documented order and thread all required components forward.
**Don't:** Drop or reorder tuple components based on inferred usage shortcuts.

## Filter Non-Specific Discriminator Keys in Search Indexes

Search structures should reject wildcard-only keys that produce low-signal candidates.

**Do:** Skip insertion of fully generic discrimination keys such as star-only patterns.
**Don't:** Index broad wildcard keys that flood search with irrelevant lemma candidates.

## Upstream Shared Compatibility Instances and Remove Local Duplicates

Compatibility instances that belong to `Std` or core should be upstreamed and then cleaned locally.

## Keep Reusable Tactic Kernels in `MetaM`

Reusable tactic machinery should be expressed at the metavariable layer.

**Do:** Implement reusable goal-transforming helpers as `MVarId` based `MetaM` functions and keep `TacticM` wrappers thin.
**Don't:** Build reusable tactic kernels as `TacticM` helpers that mix parser state concerns with core goal transformation logic.

## Pair Lenient and Strict Synthesis APIs

Synthesis helpers should expose explicit behavior for unresolved goals.

**Do:** Provide a lenient variant that returns unresolved goals and a strict variant that fails when goals remain.
**Don't:** Expose only lenient synthesis helpers where users expect complete goal discharge.

**Do:** Land shared instance changes upstream and remove mathlib-local duplicates after dependency bumps.
**Don't:** Keep long-lived duplicate compatibility instances in mathlib once upstream support exists.

## Factor Shared Related-Declaration Logic into One Helper

Attributes that generate companion declarations should share one construction helper.

**Do:** Reuse a common helper for declaration-range tracking, protected-status copying, and attribute forwarding.
**Don't:** Duplicate near-identical declaration-generation logic across attribute implementations.

## Use High Priority in Task-Wrapping Combinators

Task wrappers that race or aggregate tasks should keep completion responsiveness explicit.

**Do:** Use `prio := .max` when mapping and binding tasks in wrappers around `IO.waitAny` and `Task` combinators.
**Don't:** Leave default task priority in wait wrappers when completed tasks can be delayed behind queued work.

## Build Optional Rewrite Locations from Typed `Location` Values

Syntax-generation code should keep location fragments typed until final quotation.

**Do:** Represent optional rewrite targets as typed `Location` values and splice them into tactic quotations once.
**Don't:** Keep location fragments as raw expressions and branch through nested quotation conditionals.

## Stream Long-Running Command Output

**Do:** Spawn processes with piped output and process result lines incrementally.
**Don't:** Buffer full command output first when the workflow needs progress updates or per-item error handling.

## Quote Generated External-Tool Config Values

**Do:** Quote generated file paths and arguments in tool config files.
**Don't:** Emit raw unquoted paths in generated config content for download or cache tooling.

## Build Generated Declarations from Syntax Pipelines

**Do:** Generate declarations through syntax or delaborator pipelines with typed elaboration helpers.
**Don't:** Assemble declarations with ad hoc string concatenation and reparsing.

## Mark Best-Effort Generation Explicitly

**Do:** Emit explicit warnings when generated declaration output is best effort and may require manual edits.
**Don't:** Present generated output as guaranteed copy-paste correct when pretty-printing ambiguity remains.

## Disambiguate Overloaded Root Names with Qualified Constants

**Do:** Use fully qualified constants such as MeasureTheory.Measure when root-level names are overloaded or cause elaboration slowdowns.
**Don't:** Keep ambiguous short constants that rely on overloaded root-name resolution.

## Convert Module Names with Lean Name Components

**Do:** Convert module names to file paths via `Name` components and `FilePath` constructors.
**Don't:** Parse module strings with ad hoc delimiter logic that fails on escaped identifiers.

## Keep Lake Configuration Lightweight

**Do:** Keep `lakefile.lean` focused on package configuration and move heavy traversal or generation logic to dedicated scripts or executables.
**Don't:** Add large workflow code paths to `lakefile.lean` when they run on every `lake` startup.

## Ship Constructor Characterization Lemmas with New Lift APIs

**Do:** Add simp lemmas such as `finLiftOn_mk` and `finRecOn_mk` when adding quotient-family lift or recursion APIs.
**Don't:** Add new lift APIs without constructor-characterization lemmas for direct rewriting and testing.

## Bridge Frequent Type-Synonym Rewrites in the Alias Namespace

**Do:** Add alias-namespace lemmas when generic lemmas on the underlying type are repeatedly needed through a synonym interface.
**Don't:** Rely on repeated `erw` workarounds when a stable alias lemma can expose the same theorem directly.

## Prefer Declaration Attributes Over Detached Pretty-Printer Commands

**Do:** Attach pretty-printer behavior to declarations with attributes such as `@[pp_dot]` or `@[pp_with_univ]`.
**Do not:** Keep detached command-style pretty-printer directives that duplicate declaration metadata.

## Centralize Shared Attribute Registration

**Do:** Register shared simp-attribute infrastructure in dedicated attr modules and annotate concrete lemmas at declaration sites.
**Do not:** Scatter `register_simp_attr` declarations across unrelated feature files.

## State Localization APIs on Universal-Property Interfaces

**Do:** Write reusable localization theorems against interfaces such as `IsLocalization` or `Submonoid.LocalizationMap`.
**Don't:** Tie reusable API statements to one concrete localization model when universal-property interfaces already cover the argument.

## Upstream Reused Localization Rewrites as Shared Lemmas

**Do:** Promote repeated localization rewrites into shared simp lemmas in localization modules before reusing them across proofs.
**Don't:** Duplicate long local rewrite chains in downstream files when one upstream lemma can normalize the pattern.

## Preserve Diagnostic Messages in Tactic Wrappers

**Do:** Save existing message state, capture new messages during wrapped tactic execution, and restore or merge messages correctly on both success and failure.
**Don't:** Drop existing or newly produced diagnostics when a wrapped tactic throws.

## Generalize Map Lemmas to Interface Typeclasses

**Do:** Generalize reusable map lemmas to interface classes such as `SemilinearMapClass` when many call sites otherwise require representational coercion rewrites.
**Don't:** Repeat local `change`-style representational conversions at each call site when one generalized lemma can eliminate them.

## Prefer Canonical Distance Lemmas Before Adding Norm Variants

Before introducing a new norm inequality lemma, check whether an existing canonical distance lemma already gives the result cleanly.

**Do:** justify new lemma surface against existing results like `dist_triangle`.
**Don't:** add near-duplicate norm rewrites when a short derivation from canonical distance APIs is enough.

**Reference (PR 9517, eric-wieser):** reviewer questioned whether the new norm inequality should be derived directly from `dist_triangle`.

## Keep Statement APIs Bundled with Their Well-Posedness Witnesses

When an existing theorem family intentionally bundles a value formula with the assumptions that make it meaningful (for example `HasDerivAt`-style patterns), avoid splitting into "formula only" lemmas unless there is clear downstream value.

**Do:** keep bundled theorem surfaces when split variants would expose values that are not useful without side assumptions.
**Do:** justify any split with concrete downstream gains and confirm affected files remain simpler, not harder.
**Don't:** split a bundled theorem just for local style preference when it creates weaker standalone statements.

**Reference (PR 10004, loefflerd):** reviewer argued the split formula form was "pretty useless ... without knowing that both numbers are actually meaningful."

## Prefer Existing Closure-Class APIs Over New Ad Hoc Subtype Instances

When an API already has a closure class expressing membership stability (for example scalar actions preserving a subtype), reuse that class instead of adding bespoke subtype-instance builders.

**Do:** plug new instances and lemmas into existing abstractions such as `SMulMemClass` and colocate any missing pieces near that API.
**Don't:** add parallel, one-off subtype action constructors that duplicate existing closure-class architecture.

**Reference (PR 10200, adri326 + j-loreaux):** reviewers pointed to existing `SMulMemClass` infrastructure and closed the ad hoc subtype-action approach.
