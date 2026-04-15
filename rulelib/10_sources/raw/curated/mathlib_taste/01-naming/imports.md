# Import Conventions

## Alphabetical Order

Keep imports alphabetically ordered within a file. Non-alphabetical imports require strong justification.

## Use `LC_ALL=C` Ordering for `Mathlib.lean`

Regenerate `Mathlib.lean` imports with ASCII ordering.

**Do:** Run import-list regeneration with `LC_ALL=C sort`.
**Don't:** Hand-sort with locale-dependent ordering.

## Precise Imports Only

Use precise, specific imports. Avoid umbrella imports like `import Std` or `import Mathlib`.

## Run `#find_home` and Import Exploration in Scratch Files

Exploratory import discovery often needs broad imports, but production files should stay lean.

**Do:** run `#find_home` and similar exploration in a dedicated scratch/test file that can import `Mathlib`.
**Don't:** add broad exploratory imports to production files when the final declaration can be placed with precise local imports.

## `prelude` Is Reserved for Init-Mirror Ports

Keep normal mathlib files on explicit imports. Use `prelude` only in files that intentionally mirror Lean `Init` modules.

**Do:** Use explicit imports in regular `Mathlib/*` files; keep `prelude` only in `Mathlib/Init/*` mirror ports when required.
**Don't:** Add `prelude` to ordinary non-Init mathlib files.

## No Redundant Imports

Remove imports that are transitively included by other imports already present in the same file.

## Tactic Imports at the End

When imports are sorted, tactic-related imports come after non-tactic imports within their alphabetical position.

## Centralize Shared Utility Imports

Move commonly-used utility imports (e.g., `Mathport.Rename`, `Tactic.SimpTrace`) into a single low-level file (e.g., `Logic.Basic`) to keep leaf files clean.

## Keep `Mathlib.Util` Independent from `Mathlib.Tactic`

**Do:** In `Mathlib/Util/*`, depend on `Mathlib.Lean.*` or `Std.Tactic.*` when tactic primitives are needed.
**Don't:** Import `Mathlib.Tactic.*` modules into `Mathlib/Util/*` files.

## Mathport Import Blocks Are a Draft, Not Canon

Treat mathport-generated import lists as a starting point only. Audit and adjust imports to match mathlib4's actual module graph.

## New Modules Must Register in `Mathlib.lean`

When adding a new module, add its import to `Mathlib.lean` in the root directory. Missing registration blocks the build.

**Do:** Regenerate `Mathlib.lean` with the repository script from `README` after adding or renaming modules.
**Don't:** Hand-edit one import line and assume no other registration updates are needed.

## Register New Modules in the Correct Root Aggregator

**Do:** Add new `Mathlib/*` modules to `Mathlib.lean`, `Archive/*` modules to `Archive.lean`, and `Counterexamples/*` modules to `Counterexamples.lean`.
**Don't:** Route every new module registration through `Mathlib.lean` when the file lives outside `Mathlib/*`.

## Register New Tactic Modules in Both Aggregators

**Do:** Add each new `Mathlib/Tactic/*` module to both `Mathlib.lean` and `Mathlib/Tactic.lean`.
**Don't:** Register a new tactic module in only one aggregator and leave tactic import surfaces inconsistent.

## Verify `Mathlib.lean` Registration Before Merge

Large forward-port PRs often touch multiple files, so missed registrations are easy to miss in review.

**Do:** Re-run registration generation and check that every newly added Lean file appears in `Mathlib.lean`.
**Don't:** Merge a PR with known missing `Mathlib.lean` entries.

## Every New Import Needs Concrete Usage Justification

Each added import must correspond to declarations used in the file.

**Do:** Keep a new import only when specific required identifiers come from it and explain that dependency in review context.
**Don't:** Leave exploratory imports once dependent code is removed.

## Quantify Incremental Import Cost in Review

Import discussions should state the concrete dependency delta, not only that an import compiles.

**Do:** Report exactly which additional modules become new dependencies when adding an import.
**Don't:** Give vague import-cost answers when reviewers ask how much extra dependency load a file now pulls in.

## Forward-Port Imports Must Match Live Source Baseline

Forward ports should not keep imports that do not exist in the active mathlib3 or fresh mathport baseline.

**Do:** Re-run mathport or restart from the latest baseline when a forward-port import path is stale.
**Don't:** Patch stale forward ports by adding imports that are absent from the current source baseline.

## Preserve Source Import Order During Forward Ports

Import order can affect elaboration and should remain source-aligned during semantic forward ports.

**Do:** Keep import order aligned with the source baseline while forward-porting a file.
**Don't:** Opportunistically reorder imports inside a semantic forward-port PR; do reorder-only cleanup separately.

## Keep `Mathlib.Mathport.Syntax` as a Compatibility Entrypoint

Implementation files should import concrete Lean and mathlib modules directly.

**Do:** Define syntax in owning tactic files and keep `Mathlib.Mathport.Syntax` as the compatibility entrypoint.
**Don't:** Import `Mathlib.Mathport.Syntax` into implementation files when precise direct imports are available.

## Re-Audit Temporary Forward-Port Imports After Dependency Ports Land

Temporary imports added to unblock a port should be removed once prerequisite ports are merged.

**Do:** Re-test without temporary imports after dependency PRs land and keep only direct required imports.
**Don't:** Keep compatibility-only imports after the upstream dependency path is available.

## Regenerate Aggregator Import Files with CI Ordering

Aggregator import files must be generated by the same pipeline used in CI.

**Do:** Regenerate files such as `Mathlib.lean`, `MathlibExtras.lean`, and `Mathlib/Tactic.lean` with `find ... | LC_ALL=C sort`.
**Don't:** Hand-edit aggregator import lists or rely on local non-CI ordering.

## Keep Port Tooling Root-Aware

**Do:** Keep port bootstrap and port-status scripts aware of `Mathlib`, `Archive`, and `Counterexamples` roots.
**Don't:** Hardcode tool filters that silently skip tracked Lean files outside `Mathlib/*`.

## Keep Import-Coverage CI as a Required Merge Check

**Do:** Keep the import-coverage job in required merge statuses so missing aggregator registrations block merge.
**Don't:** Allow merge queues to bypass import-coverage checks.

## Keep Heavy Imports in the Narrowest Owning File

**Do:** Move specialized imports to the specific leaf file that uses them.
**Don't:** Keep broad upstream imports that pull heavy dependencies into unrelated files.

## Module Path Moves Must Update All Import Surfaces

**Do:** Rewrite downstream imports and update `Mathlib.lean`, `Mathlib/Tactic.lean`, and `Mathlib/Mathport/Syntax.lean` when moving tactic modules.
**Don't:** Merge module-path moves that leave stale imports in aggregator or compatibility entrypoints.

## Use Blank Lines Between Logical Import Groups

When multiple import groups exist in a file, separate them with blank lines to improve readability and signal logical structure.

**Do:** Group imports logically and leave a blank line between groups (e.g., one blank line between tactic imports and regular imports).
**Don't:** Run import groups together without any visual separation.

**Reference (PR 6354, eric-wieser):**
> "Missing blank lines between import groups."

## Port New Files as Ports, Not Forward-Ports

When porting a file that has no mathlib3 equivalent, use `start_port.sh` rather than treating it as a forward-port.

**Do:** Review port quality carefully, as fresh ports lack a live mathlib3 baseline to compare against.
**Don't:** Apply forward-port conventions (e.g., `Porting note:` blocks) to genuinely new files.

**Reference (PR 6339, eric-wieser):**
> "This is a port of a file that is not in mathlib3. I believe it should be reviewed as a port rather than a forward-port, using `start_port.sh`."

## Prioritize Non-Foundational Import Removal in Refactoring

When removing imports from a module (especially as part of a refactoring PR), prioritize removing non-foundational imports (like `Algebra.Order`) before foundational ones (like `Algebra.Group` or `Powers`). Foundational imports affect more downstream files and should be removed later.

**Do:** Remove `Algebra.Order`, `Algebra.Star`, and other domain-specific imports before removing core foundational imports
**Don't:** Try to kick out "foundational" constructs like `Powers` before addressing less foundational imports

**Why:** Foundational imports (`Algebra.Group`, `Powers`) are used broadly across the codebase. Removing them causes cascading import failures in many downstream files. Non-foundational imports (domain-specific ones like `Algebra.Order` or `Algebra.Star`) are more isolated and easier to remove first.

**Reference (PR 7200, YaelDillies):**
> "I'm surprised you're trying to kick powers out (which are pretty foundational) rather than Prime and Irreducible (much less foundational)."

## Minimize Import Fan-Out When Relocating Lemmas

Moving declarations to earlier/foundational files is good only if dependency boundaries remain clean.

**Do:** if relocation introduces a heavy new dependency, first move the minimal prerequisite definition to a lighter module or keep the lemma in the higher module.
**Don't:** accept a broad new import edge into foundational files just to co-locate theorem names.

**Reference (PR 9503, kim-em/YaelDillies):** review explicitly flagged new `Logic.Equiv.Basic` dependency fan-out from cast-lemma moves.

## Use Shared `Basic` Modules to Fix Counterintuitive Import Direction

When review reveals that a specialized file imports a more advanced file, extract shared prerequisites into a `Basic` layer consumed by both.

**Do:** factor common prerequisites into a dedicated shared module and point both specialized files to it.
**Don't:** keep surprising import direction (for example one-variable file importing two-variable file) if a clean shared core exists.

**Reference (PR 9666):** reviewers suggested a shared basic file to avoid counterintuitive theta-function import layering.

## For New Modules, Run `#minimize_imports` and Regenerate Aggregator Files

New-file onboarding should use repository tooling rather than manual import guessing.

**Do:** run `#minimize_imports` in the new file and regenerate `Mathlib.lean` (and related aggregator files) with the repo script before requesting review.
**Don't:** guess import lists manually or submit a new module without aggregator regeneration.

**Reference (PR 10834, loefflerd):**
> "You can get Lean to calculate a minimal set of imports for you, by putting the command `#minimize_imports` at the end of the file."
> "There is a shell command ... which automatically updates the master `Mathlib.lean` file to add your new file to it."

## Verify All Imports Are Necessary

Reviewers check whether all imports in a port are actually used.

**Do:** Remove unnecessary imports from port PRs
**Don't:** Add imports without verifying they are all necessary

**Reference (PR 9413, reviewer):**
> "Are all these imports necessary?"

## Import Init Before Stdlib

When both Init modules and standard library modules are needed, import Init modules first.

**Reference (PR 9559):**
> "Init modules now imported before standard library modules"
