# PR Review Hygiene

## PR Title Convention

Use canonical prefixes: `feat:`, `refactor:`, `chore:`, `fix:`. No file paths in titles.

**Do:** `feat: add smooth functions namespace`
**Don't:** `feat (Data/Function/Smooth): add SmoothMap`

## PR Titles Must Be Informative

Titles should summarize the actual mathematical or technical change, not just tracking metadata.

**Do:** Include a concise claim and optionally append source tracking IDs in parentheses.
**Don't:** Use opaque titles like `Match mathlib#...` with no content summary.

## Disambiguate Overloaded Terms in Merge-Bound Titles

Terms like `lift`, `map`, or `equiv` are too vague on their own once they become commit text.

**Do:** Name the concrete object in the title/top message (for example `MonoidLocalization.lift`).
**Don't:** Leave merge-bound titles at ambiguous forms such as `result on composition of lift`.

## Keep Autoport Baselines in a Separate Commit

Reviewers need a clean diff between machine translation and manual edits.

**Do:** Commit the raw autoported file first, then commit manual edits separately.
**Don't:** Mix baseline autoport and manual refactors in a single commit when avoidable.

## Keep Mathport Baseline-to-Head Diff Reviewable

Port review blocks when reviewers cannot isolate manual edits from generated baseline.

**Do:** Rebase or regenerate the branch so reviewers can directly inspect baseline commit versus current head.
**Don't:** Request final review while the baseline-to-head delta is hidden or irrecoverable.

## Keep Scope Tight

Unrelated files and features must be split into separate PRs.

## Honor Explicit Review Holds Before Re-Queueing

When a reviewer posts `bors r-` (or equivalent) to request time for structural review, keep the PR off the queue until that review loop is closed.

**Do:** wait for the requested follow-up review/update before re-issuing merge commands.
**Don't:** re-queue immediately after a structural review hold without resolving the reviewer request.

## Split Cross-File Prerequisites Out of Main Theorem PRs

Large theorem PRs are reviewed faster when reusable or relocatable preliminaries are split first.

**Do:** move broadly reusable decomposition lemmas or file-relocation work to separate PRs when reviewers ask for isolation.
**Don't:** keep unrelated cross-file preliminaries bundled into a single heavy theorem PR when that blocks review velocity.

## One Source File Per Port PR by Default

Port review quality is higher when each PR tracks one source file against mathport baseline.

**Do:** Split independent source-file ports into separate PRs when possible.
**Don't:** Bundle many unrelated file ports into a single PR.

## Split Infrastructure Instances (e.g., `ᵐᵃᵗʳⁱˣ`) from Semantic Changes

When a PR adds both semantic changes and new infrastructure instances (e.g., matrix homomorphism instances), consider splitting the infrastructure into its own PR for focused review.

**Do:** Split `ᵐᵃᵗʳⁱˣ` instances into their own PR — infrastructure PRs are easier to review and benchmark
**Don't:** Bundle opaque infrastructure additions with substantive mathematical content in one review cycle

**Rationale:** Infrastructure instances can have subtle performance implications and are best reviewed separately. Splitting them makes CI benchmarks cleaner and review faster.

**Reference (PR 8638, eric-wieser):**
> "Can you split all these `ᵐᵃᵗʳⁱˣ` instances to their own PR?"

## Split Port-Bookkeeping Fixes from Semantic Ports

Forward-port bookkeeping edits are easiest to review when isolated from semantic code changes.

**Do:** Put port-status and already-ported-file bookkeeping corrections in their own small PR.
**Don't:** Mix bookkeeping-only edits into semantic forward-port diffs.

## Keep Generated Manifest Churn Out of Port PRs

Port PRs should not carry incidental dependency-manifest edits.

**Do:** Revert accidental `lake-manifest.json` changes to the current master version before review.
**Don't:** Include local `lake update` churn unless the PR is explicitly about dependency updates.

## Split Rename-Only Work from Semantic Changes

Large rename passes should land separately from behavior or theorem-content changes.

**Do:** Send rename/casing churn in a dedicated PR when possible.
**Don't:** Mix broad renaming with substantive API/proof changes unless there is a clear blocker.

## Keep Whitespace-Only Cleanup Out of Semantic Ports

Formatting-only churn should be reviewed independently from semantic changes.

**Do:** Submit whitespace-only reflow or editor-format cleanup in a dedicated follow-up PR.
**Don't:** Mix large whitespace churn into a forward-port PR with theorem or API changes.

## Preserve Source Declaration Order in Forward Ports

Forward-port fidelity includes declaration ordering unless a dedicated reorder PR is planned.

**Do:** Keep declaration order aligned with the source file during forward ports, even when not locally sorted.
**Don't:** Reorder declarations for style-only cleanup inside a semantic forward-port PR.

## Keep Parallel API Family Files in Sync

When one member of a synchronized file family changes, sibling files should be reviewed together.

**Do:** Update related parallel files together when shared APIs or theorem families must stay aligned.
**Don't:** Merge one family member in isolation when it leaves sibling files out of sync.

## Move-Only PRs Must Stay Move-Only

When a PR only relocates declarations or files, keep names unchanged in that PR.

**Do:** Preserve declaration names in move-only changes.
**Don't:** Add opportunistic renames inside relocation PRs.

## Split Infra Path Moves from Feature PRs

Large path moves that affect CI, scripts, or cache locations should land first as dedicated setup work.

**Do:** Land repository path moves and CI/script path rewrites in a separate pre-work PR before feature logic changes.
**Don't:** Mix infrastructure path relocation with semantic feature development in one PR.

## Clean Lake Cache Before Fetching on Persistent CI Runners

Persistent runner disks can retain stale cache state across jobs.

**Do:** Run `lake exe cache clean` before `lake exe cache get` in CI jobs that reuse runner storage.
**Don't:** Assume previous cache contents are safe when runner pools persist workspace state.

## Porting PRs: Pure Porting Only

Porting PRs must not include orthogonal refactors. Port to mathlib4-port, not mathlib directly.

If temporary ad-hoc declarations are still needed, move them to an explicit temporary file rather than mixing them into the ported target file.

## Keep Documentation Cleanup Out of Pure Port PRs

Pure ports should focus on semantic parity and unblock review quickly.

**Do:** Keep essential doc fixes that are required for correctness and defer broad doc polish to a follow-up PR.
**Don't:** Mix broad docstring rewriting or module prose cleanup into a pure porting PR.

## Preserve Declaration Kind During Mechanical Ports

Mechanical ports should preserve declaration categories unless a design change is intentional and documented.

**Do:** Keep `def`, `lemma`, `theorem`, and `instance` kinds aligned with source declarations by default.
**Don't:** Change declaration kind opportunistically during routine port cleanup.

## Port First, Upstream Fixes Separately

When a port exposes suspicious legacy behavior, keep the port faithful and track fixes upstream.

**Do:** Open a follow-up upstream/core issue or PR for suspected historical bugs.
**Don't:** Sneak speculative semantic fixes into a port PR.

## Restart Stale Ports from a Fresh Baseline

When a port branch drifts far behind upstream changes, reset the porting baseline.

**Do:** Restart from the latest mathport output and replay manual edits.
**Don't:** Keep layering fixes on an outdated baseline with heavy upstream drift.

## Prefer Imminent Mathport Output Over Manual Interim Ports

When mathport output for the same file is expected soon, avoid landing a manual stopgap port that will be discarded immediately.

**Do:** Wait for or rebase onto the mathport-generated baseline when that baseline is imminent.
**Don't:** Merge a large manual interim port that is expected to be replaced by fresh mathport output.

## Refresh from Latest Port Baseline Before SHA-Only Sync

SHA-sync work should stay diffable against the latest generated baseline.

**Do:** Merge or replay the latest `start_port.sh` output before updating sync SHAs.
**Don't:** Bump SHAs on top of stale port bodies when fresh generated output is already available.

## Sequence Forward-Port Dependencies by File Ownership

Forward ports should be dependency-ordered when multiple open PRs touch the same file.

**Do:** Check port-status before final review and mark dependency edges when another open PR edits the same target file.
**Don't:** Mark a file as up to date while skipping pending changes from an earlier open dependent port.

## Wait for Mathport Baseline After mathlib3 Merge

Sync-sensitive ports should not be merged by timing coordination alone.

**Do:** Wait for the mathlib3 PR merge, wait for fresh mathport output, then replace interim manual code and update SHA metadata.
**Don't:** Request simultaneous merge timing as a substitute for rebasing onto the generated baseline.

## PR Description: Curated Summary, Not Porting Dump

PR descriptions should stay concise and decision-focused.

**Do:** Keep the PR description focused on summary, dependency links, and actionable TODOs.
**Don't:** Paste long debugging transcripts or line-by-line porting diaries into the PR description.

## Forward-Port PR Descriptions Should Include Port-Status Range Links

Review speed improves when port scope is directly traceable to source ranges.

**Do:** Add direct port-status range links for each forward-ported source file in the PR description.
**Don't:** Make reviewers reconstruct source ranges manually from commit history.

## Forward-Port Descriptions Must List All Source PRs

If one mathlib4 PR forwards multiple mathlib3 PRs, reviewers need explicit source mapping.

**Do:** List every forwarded source PR in the description when multiple source PRs are bundled together.
**Don't:** Describe a multi-source forward port as if it came from a single source PR.

## Keep the Top PR Message Merge-Ready

For bors-style merges, the top PR message becomes commit text.

**Do:** Keep the top PR message concise, accurate, and updated before merge.
**Don't:** Leave stale debug narratives or outdated status text in the top PR message.

## Port SHA Metadata Is Opt-In

Porting SHAs in PR descriptions are not default-required metadata.

**Do:** Include SHA metadata only when the current workflow explicitly requires it.
**Don't:** Add stale SHA boilerplate to every port PR description.

## SHA-Only Forward Ports Must Justify No-Forward-Port Scope

Pure SHA-sync PRs still need explicit reasoning for why each touched file requires no semantic forward port.

**Do:** State per file why the change is SHA-only and why no additional forward-port code is needed.
**Don't:** Ask for merge on SHA-only updates without file-level no-forward-port rationale in the description.

## Re-Port PRs Must Prove Non-No-Op Value

When a file appears synced, a re-port PR must show concrete deltas beyond formatting churn.

**Do:** Include explicit semantic or dependency differences that justify reopening the file.
**Don't:** Open re-port PRs that only restyle code or remove porting notes without replacement rationale.

## Avoid Numeric-Only Branch Names

Numeric branch names can be confused with commit hashes in git workflows.

**Do:** Use descriptive branch names with non-numeric prefixes.
**Don't:** Open or maintain PRs from branches named only by digits.

## Avoid Force Pushes on Shared Review Branches

History rewrites during active review break reviewer local state and blur resolved discussion context.

**Do:** Push incremental fix commits on shared branches, or coordinate a new branch before rewriting history.
**Don't:** Force push rebased history to an actively reviewed shared branch without explicit reviewer coordination.

## Coordinate Before Pushing to Another Author Branch

Cross-author branch edits require explicit owner coordination before pushing changes.

**Do:** Ask and receive branch-owner confirmation before pushing commits to another contributor open PR branch.
**Don't:** Push, rebase, or force-push to another contributor branch without explicit agreement.

## Integration Tests Are Required

New files and commands must include integration tests before merge.

## New Tactic Modules Need Dedicated Test Files

**Do:** Add a focused `test/*.lean` file that exercises each new tactic or elaborator module, including at least one edge-case or mixed-typing example.
**Don't:** Merge new tactic modules with only import-registration changes and no dedicated behavioral test coverage.

## Behavior Claims Must Have Committed Examples

Claims like works now or matches Lean 3 behavior need runnable examples in the PR diff.

**Do:** Add committed tests or examples for new tactic and command behavior.
**Don't:** Rely on local uncommitted experiments as proof of correctness.

## Tactic Bugfix PRs Must Include Reporter Reproduction Cases

When a tactic fix is motivated by real failing examples, those examples should become tests.

**Do:** Add regression tests from the motivating user or chat reproductions in the same PR.
**Don't:** Merge tactic normalization fixes without preserving the original failing examples as tests.

## New `@[csimp]` Rewrites Need Runtime Witness Tests

`@[csimp]` changes are performance-sensitive and need executable evidence.

**Do:** Add a focused test under `test/` that evaluates a representative term and exercises the new rewrite path.
**Don't:** Merge new `@[csimp]` rewrites without executable regression or performance witness coverage.

## CLI Changes Must Cover Missing-Input Behavior

User-facing command changes must specify and test behavior for unmatched paths and unavailable artifacts.

**Do:** Add examples and tests for no-match paths and missing-cache scenarios, including explicit error messages.
**Don't:** Merge CLI updates that only document the happy path.

## Porting Bootstrap Scripts Must Avoid Unintended Working-Tree Mutation

Port-start helpers should fail safely and isolate generated commits from the user current branch state.

**Do:** Build bootstrap commits in an isolated temporary work tree and check duplicate-port conditions before checkout.
**Don't:** Rewrite tracked files in the active working tree as a side effect of running setup scripts.

## Port Bootstrap Commits Must Stage `Mathlib.lean`

Bootstrap commit generation must include module-registration changes when a new file is added.

**Do:** Stage both the target ported file and `Mathlib.lean` when constructing synthetic bootstrap commits.
**Don't:** Create bootstrap commits that add a module file but omit its `Mathlib.lean` registration update.

## Reset Temporary Git Environment Before Repository Queries

Temporary git environment overrides must not leak into follow-up repository checks.

**Do:** Unset `GIT_WORK_TREE` and `GIT_INDEX_FILE` before running post-bootstrap `git cat-file` and branch-state checks.
**Don't:** Run repository queries against leftover temporary index or work-tree settings.

## Update `Mathlib.lean` for New Files

New modules must be added to `Mathlib.lean` in the root directory.

## Porting Metadata: Update After Merge

After merging a port, update the port-status wiki to prevent duplicate work.

## Check Port-Status Claims Before Opening a Port PR

Before starting a file port, verify claim/ownership in the port-status tracker to avoid duplicate PRs.

## Port-Status Tooling Must Include Every Sync-Header File

Port-status automation should treat sync headers as authoritative, independent of directory.

**Do:** Include any file that carries a sync header when generating port-status data.
**Don't:** Hard-code directory exclusions that silently drop synced files from tracking.

## Open Port PRs from the `start_port.sh` Link

Port bootstrap tooling emits the canonical PR creation link and metadata context.

**Do:** Use the PR link printed by `start_port.sh` when opening new port PRs.
**Don't:** Manually construct a fresh PR URL that bypasses bootstrap metadata.

## Check Existing Open PRs Before Starting a Forward Port

Port-status checks are necessary but not sufficient for avoiding duplicate work.

**Do:** Confirm there is no active mathlib4 PR already carrying the same forward-port chunk before starting.
**Don't:** Open overlapping forward-port PRs for the same file range when an active PR already exists.

## Skip Internal-Detail Lemmas Unless They Carry Public Value

Pure ports should prioritize user-facing and dependency-relevant declarations.

**Do:** Skip internal implementation-detail lemmas unless they are required for public API behavior, downstream proofs, or compatibility.
**Don't:** Port internal helper lemmas by default when they provide no user-facing value.

## Link Deferred Blockers to a Tracking Issue

When a PR leaves a known technical blocker unresolved, the blocker must be linked to a concrete tracker.

**Do:** Link an existing issue or open a new issue and reference it in the PR discussion.
**Don't:** Leave unresolved blocker notes without a trackable issue link.

## Keep Commit-Relevant Description Text Above the Separator

For bors-style workflows, only the top PR description content is preserved into merge history.

**Do:** Put final summary and rationale above the separator line in the PR description.
**Don't:** Put essential summary text below the separator where merge history drops it.

## Extend Existing Linked Sync PRs Instead of Opening Parallel Ones

When the upstream commit history already points to an existing sync PR, continue on that PR.

**Do:** Push follow-up sync commits to the already-linked open PR when the source commit message identifies it.
**Don't:** Open a parallel PR for the same sync chunk that splits review history and metadata lineage.

## Re-Sync Port Branches Before Final Merge Approval

Before final approval on a port PR, verify that upstream mathlib3 changes and newly added files are reflected.

**Do:** Rebase or merge latest upstream changes and confirm no new source files are missing from the port.
**Don't:** Approve a stale port branch without re-checking upstream drift and file coverage.

## Justify Parallel API Additions in PR Description

When a PR introduces a second API for the same concept, reviewers need concrete motivation.

**Do:** Explain why existing APIs are insufficient and provide specific downstream use cases for each retained surface.
**Don't:** Ask for merge of duplicate-looking API layers without explicit necessity and tradeoff analysis.

## Pair Automation Changes with Test Refresh

Changes to automation priorities or rule sets must come with matching regression coverage.

**Do:** Add or update tests in the relevant `test/` files and un-comment stale tests that now pass after automation fixes.
**Don't:** Merge automation-priority changes without proving behavior on representative examples.

## Use a New PR for Post-Merge Fixups

Once a PR is merged, follow-up corrections should be tracked in a fresh PR.

**Do:** Open a new PR for post-merge fixes and keep review context linear.
**Don't:** Reopen or mutate an already merged PR as the primary vehicle for additional fixes.

## Superseding PRs Must Summarize Delta from Prior Attempts

When replacing an earlier PR with a new branch, reviewers need an explicit delta summary.

**Do:** Add a concise changed-since-last-PR summary in the top PR message.
**Don't:** Ask reviewers to manually reconstruct differences across multiple large PRs.

## Source-Divergent Helper Lemmas Need Explicit Porting Context

**Do:** Add a local `Porting note:` when introducing helper lemmas that do not exist in the source file, including why they are needed.
**Don't:** Add source-divergent helper lemmas silently in a pure-port PR.

## Module Relocations Must Move and Rewire Tests in the Same PR

**Do:** Move or rename related `test/*.lean` files and update their imports when relocating tactic or command modules.
**Don't:** Relocate modules while leaving tests on stale paths or stale import targets.

## Remove Resolved Workaround Notes with the Workaround

Porting notes and temporary comments should not outlive the code they describe.

**Do:** Delete associated workaround comments and `Porting note:` lines in the same commit that removes the workaround.
**Don't:** Keep stale workaround notes after the code path is restored.

## Re-Enable Temporary Locale and Namespace Workarounds Before Merge

Temporary disables used to bypass upstream bugs should be removed once upstream fixes are available.

**Do:** Merge latest master and re-enable temporarily disabled locale or namespace behavior before final merge when the blocker is fixed.
**Don't:** Leave avoidable temporary disables in merged code after upstream fixes land.

## Keep mathlib3-pair Changes Explicitly Paired

When a PR is expected to track a mathlib3 counterpart, keep the pairing explicit.

**Do:** Link or land the matching mathlib3 backport or forward-port context before merge.
**Don't:** Merge unpaired sync-sensitive changes without an explicit pairing plan.

## Port-Status Updates Must Include SHA and PR Link

Port-status bookkeeping must preserve traceability in both directions.

**Do:** Record both the mathlib3 SHA and the matching `mathlib4#PR` reference when updating port-status lines.
**Don't:** Request merge with one of these fields missing.

## `#align` Placement: Immediately After the Declaration

Place each `#align` right after the corresponding declaration, not in a distant block.

## `#align` Location: Companion File First, `Init.Align` as Last Resort

If the Lean 3 companion file already exists in mathlib4, put the `#align` there.
Use `Mathlib.Init.Align` only for unported files or pure-alignment holding areas.

## Renames and `#align`s Should Land Together

When renaming during a port, add the `#align` in the same pass.
Delaying `#align`s until later is error-prone and makes review harder.

## `#align` Cleanup PRs Must Stay `#align`-Only

When a PR is opened to repair broken or phantom alignments, keep the scope on alignment metadata.

**Do:** Fix incorrect or missing `#align` entries and defer unrelated renames, privacy changes, and refactors to follow-up PRs.
**Don't:** Mix declaration-name changes or unrelated semantic edits into a dedicated `#align` cleanup PR.

## Additive Counterparts Need Their Own `#align`

When a change introduces additive counterparts, align each counterpart explicitly.

**Do:** Add explicit `#align` entries for additive and multiplicative declarations.
**Don't:** Assume one `#align` entry implicitly covers additive counterparts.

## `to_additive` Requires Manual `#align` Audit

Generated additive declarations still need explicit alignment bookkeeping.

**Do:** Use `to_additive?` to inspect generated names and add missing additive `#align` entries manually.
**Don't:** Assume `to_additive` will generate the required `#align` statements.

## Force Explicit `to_additive` Targets on Name Collisions

Automatic additive-name inference can point at unrelated declarations.

**Do:** Provide an explicit additive target when automatic `to_additive` inference collides with an unrelated declaration.
**Don't:** Accept inferred additive targets that map different theorem meanings together.

## Use `to_additive existing` for Pre-Existing Additive Declarations

When the additive counterpart already exists, ports should link to it explicitly.

**Do:** Use `to_additive existing existingName` when the additive declaration is already present.
**Don't:** Rely on plain `to_additive` and expect duplicate-existing targets to resolve automatically.

## Pass Attributes Explicitly Through `to_additive`

When multiplicative declarations carry operational attributes, ensure additive counterparts receive the same attributes.

**Do:** Use `@[to_additive (attr := ...)]` when additive declarations must keep attributes like `simp`, `ext`, or `simps`.
**Don't:** Rely on `@[simp, to_additive]`-style ordering and assume attribute propagation will always match intent.

## `#align` Names Must Be Fully Qualified

Use fully qualified names on both sides of `#align`.

**Do:** `#align reflexive.set_pairwise_iff Reflexive.set_pairwise_iff`
**Don't:** Use `_root_` prefixes in `#align` entries.

## `#align ...ₓ` Needs a Short Reason Comment

If an `ₓ` alignment marker is unavoidable, add a short inline reason (`reordered implicits`, `mismatching universes`, etc.).

**Do:** Leave a concise reason next to the exceptional alignment.
**Don't:** Add unexplained `ₓ` markers.

## `#align` Targets Must Already Exist

Only add `#align` entries when the target mathlib4 declaration is present.

**Do:** Coordinate merge order across paired PRs so target declarations exist before alignment.
**Don't:** Add speculative `#align` entries against declarations that are not yet in tree.

## Validate Lean 3 Side of `#align` Manually

`#align` checking does not prove the Lean 3 source name exists.

**Do:** Cross-check each new `#align` Lean 3 source name against the source file, port-status data, or a linked backport PR.
**Don't:** Treat compile success as proof that the Lean 3 side of `#align` is correct.

## Keep Existing `#align` Entries During Cleanup

Cleanup PRs should preserve valid alignment metadata.

**Do:** Keep working `#align` entries when removing duplicate declarations or refactoring nearby code.
**Don't:** Drop valid `#align` entries during cleanup-only edits.

## If Std/Core Already Has the Declaration, Keep Alignment and Drop Duplicate Code

When a ported declaration already exists upstream in `Std` or Lean core, keep the mapping metadata and remove duplicate local declarations.

**Do:** Keep the `#align` (and a short `Porting note:` if helpful) while deleting duplicate local theorem bodies.
**Don't:** Reintroduce duplicate declarations that shadow existing `Std`/core definitions just to preserve source similarity.

## Use `#noalign` for Intentional Non-Correspondence

When a Lean 3 declaration no longer has a direct Lean 4 counterpart, mark that explicitly.

**Do:** Use `#noalign` with a nearby `Porting note:` when declarations are removed or intentionally replaced.
**Don't:** Keep broken, misleading, or speculative `#align` entries for non-corresponding declarations.

## Keep Additive Alignments Instead of Convenience `#noalign`

Expected additive counterparts should remain aligned.

**Do:** Keep additive `#align` mappings when additive declarations exist.
**Don't:** Replace expected additive `#align` entries with `#noalign` for convenience.

## Mark Temporary `to_additive` Drift With Local Porting Notes

When additive names or alignments are temporarily out of sync with upstream during a forward port, make that drift explicit.

**Do:** Add a nearby `Porting note:` on each temporary `to_additive` workaround and remove it after the upstream sync lands.
**Don't:** Leave temporary additive drift undocumented while waiting for upstream alignment work.

## `needs-mathlib-SHA` Must Match the Actually Ported Base

When filling porting SHA metadata, report the latest mathlib commit actually incorporated into the ported file.
Do not claim a newer SHA than the content you have ported.

## Porting Workarounds Must Be Documented In Source

Porting workarounds and known elaboration issues must be documented next to the affected code.

**Do:** Add a `Porting note:` comment beside workaround code with the blocker context.
**Don't:** Leave workaround context only in PR comments or chat logs.

## Porting Notes Must Name Their Target

Porting breadcrumbs must be unambiguous when multiple nearby declarations exist.

**Do:** State explicitly which declaration or proof a `Porting note:` refers to.
**Don't:** Leave generic notes that can be misread as applying to unrelated nearby code.

## Porting Notes Must Explain the Local Diff

Porting breadcrumbs should be readable against nearby code without reopening the full PR thread.

**Do:** Write each `Porting note:` so reviewers can see what changed and why from the surrounding lines.
**Don't:** Leave porting notes whose intent cannot be matched to the local diff.

## Porting Notes for Proof Rewrites Must Record Before and After

Proof-level breadcrumbs should preserve tactical intent for follow-up cleanup.

**Do:** Record the replaced proof step and the new step when porting changes proof tactics.
**Don't:** Leave vague proof-rewrite notes that omit what was replaced.

## Porting Notes Must Sit Immediately Above the Affected Code

Porting breadcrumbs are only useful when they are local to the code they explain.

**Do:** Place each `Porting note:` directly above the declaration, theorem, or line it explains.
**Don't:** Collect active porting notes at the end of a file or far from their target code.

## Porting Notes for Lint Suppressions Must Name the Lint and Sit Adjacent

When a lint suppression is intentionally kept, the nearby breadcrumb must be grep-friendly and local.

**Do:** Place the `Porting note:` immediately above the related `@[nolint ...]` and name the specific lint in the note text.
**Don't:** Separate suppression notes from the suppressed declaration or omit the lint name from the note.

## Performance Regressions Need Source-Level Porting Notes

When a port compiles with significant elaboration slowdown, leave an explicit in-source breadcrumb.

**Do:** Add a `Porting note:` near the affected declarations describing the slowdown and linking issue context.
**Don't:** Keep performance-regression context only in review threads or chat logs.

## Moved Supporting Declarations Need Porting Breadcrumbs

When attributes/helpers are moved to another file during a port, leave a local breadcrumb.

**Do:** Add a `Porting note:` in the original file that points to the new declaration location.
**Don't:** Move declarations silently without source-level traceability.

## Remove Stale Porting Notes Once Blockers Are Gone

Porting breadcrumbs are temporary and should be cleaned when they stop describing a live issue.

**Do:** Delete or rewrite `Porting note:` comments after the referenced blocker, workaround, or TODO is resolved.
**Don't:** Keep obsolete porting notes that no longer match the current code.

## Revert Temporary Workarounds After Upstream Fixes Land

Temporary proof or elaboration workarounds should not outlive their blocker.

**Do:** Remove workaround-only edits once the upstream fix merges and keep only minimal compatibility adjustments.
**Don't:** Keep workaround-heavy rewrites after the canonical upstream behavior is available.

## Use `runLinter --update` for Nolints

When bulk ports change lint outputs, use `runLinter --update` to update the nolints file — do not edit manually.

## New Linter Suppressions Must Be Local and Justified

For new temporary lint suppressions, prefer explicit local `@[nolint ...]` with a reason and upstream tracking link.

**Do:** Add local suppression plus a removal path.
**Don't:** Hide new suppressions in global nolints history without context.

## Validate Linter Findings Before Refactoring for Them

Some lint diagnostics are false positives in porting contexts.

**Do:** Confirm the lint finding is semantically valid; if not, keep the correct code and add local `@[nolint ...]` with a `Porting note:`.
**Don't:** Distort theorem statements or rewrite structure solely to satisfy an unverified linter warning.

## Forward Ports Must Not Add Source-Missing Features

**Do:** Forward-port source changes first, then add new attributes or cleanup in a paired source PR and re-forward-port.
**Don't:** Mix feature additions such as new attrs into a forward-port diff when they are absent from the source baseline.

## Mechanical Style Sweeps Need Manual Exception Passes

**Do:** After bulk style rewrites, run a manual pass for misleading indentation and argument-layout exceptions before merge.
**Don't:** Merge codemod output unchanged when review flags readability regressions in local layouts.

## Label Protocol

When addressed review feedback: remove `awaiting-author`, add `awaiting-review`.

## Mark `awaiting-review` Only When the Diff Is Review-Ready

Review labels should reflect actual review readiness, not intermediate cleanup state.

**Do:** Set `awaiting-review` only after removing raw mathport leftovers, placeholder chunks, and unresolved local-only lint appeasements.
**Don't:** Mark a PR `awaiting-review` while obvious baseline cleanup work is still pending.

## Resolve Review Threads with Ownership Discipline

Thread resolution should reflect whether the topic is a mechanical fix or an open discussion.

**Do:** Authors resolve straightforward fix threads after applying the requested change.
**Don't:** Resolve active design/discussion threads before both sides agree.

## Stale PRs: Close and Re-Open

Long-inactive PRs without passing CI are closed and expected to be re-opened fresh.

## Keep Porting Diffs Merge-Ready

Committed diffs should not contain commented-out placeholders, parked declarations, or unresolved `sorry`.

**Do:** Keep failing code visible and fix it before merge.
**Don't:** Comment out chunks to silence errors or use `Porting note:` as a bookmark for unfinished code.

## Delete Obsolete Temporary Code Instead of Commenting It Out

Temporary compatibility code that is no longer needed should be removed outright.

**Do:** Delete obsolete lemmas, tests, and stopgap lines once blockers are gone.
**Don't:** Keep dead temporary code as commented-out history in committed diffs.

**Reason:** Commented-out code silently diverges from actual code. Git history preserves it; committed dead code does not. PR 6045.

## No Whitespace-Only Changes in Unrelated Files in Large PRs

In large PRs with many changed files, avoid making whitespace or formatting changes to files that are not otherwise modified.

**Do:** Keep unrelated file changes strictly scoped to the PR's purpose
**Don't:** Mix whitespace reformatting of untouched files into a large PR

**Reason:** Large PRs are already hard to review; unrelated whitespace churn adds noise without benefit. PR 6071.

## Delete Obsolete Temporary Code Instead of Commenting It Out

Temporary compatibility code that is no longer needed should be removed outright.

**Do:** Delete obsolete lemmas, tests, and stopgap lines once blockers are gone.
**Don't:** Keep dead temporary code as commented-out history in committed diffs.

## Remove Trailing Whitespace

Keep PR surface clean. Run whitespace checks before submitting.

## Remove Obsolete TODOs Before Merge

Temporary TODO markers are useful only while a blocker is active.

**Do:** Delete or rewrite TODOs once the issue is resolved.
**Don't:** Leave stale TODOs that no longer match the code.

## Merge Only on Green CI

Final merge commands should run only after required checks pass.

**Do:** Wait for successful build and lint checks before final merge approval.
**Don't:** Merge while required CI checks are failing.

## CI Must Fail on Unexpected Stdout Noise

**Do:** Add CI checks that fail when build logs contain unexpected stdout marker lines.
**Don't:** Allow stdout-noise regressions to pass CI silently.

## Test Files Belong in Test Directory

Tests must be placed in the appropriate test directory, not alongside implementation.

## Heavy Optional Dependencies: Opt-In

Do not make heavy dependencies download-and-build by default. Make them opt-in.

## Mixed-Concern PRs: Split

If a PR touches multiple concerns (e.g., a tactic and an unrelated refactor), split it.

## Post-Review Extras Belong in Follow-Up PRs

After substantive review has started, keep new changes narrowly tied to existing review feedback.

**Do:** Open a follow-up PR for additional cleanup or extra fixes discovered later.
**Don't:** Keep expanding an already-reviewed PR with unrelated new edits.

## Keep Commit History Reviewable

Dependency updates and review rewrites should preserve a readable commit graph.

**Do:** Rebase, squash, or rewrite dependency tangles so commits tell a clear progression.
**Don't:** Leave unreadable dependency spaghetti that obscures what changed.

## Remove Foreign Commits Before Merge

Port branches should contain only commits intended for that PR.

**Do:** Interactive-rebase away commits that belong to other authors or other PRs before final merge.
**Don't:** Leave borrowed or accidental foreign commits in a merge-ready port branch.

## Revert Unintended File Edits Before Merge

Incidental file changes outside the stated scope must not ride along.

**Do:** Revert accidental edits in unrelated files and keep the diff aligned with the PR intent.
**Don't:** Merge PRs with unintended collateral file changes.

## Doc-Only Forward Ports Still Need SHA Sync

Forward-port metadata requirements still apply when the visible change is mostly documentation.

**Do:** Update port header commit SHAs and clear `needs-mathlib-SHA` before merge on doc-only or comment-only forward ports.
**Don't:** Skip SHA metadata updates because the code-level diff is small.

## Keep Porting Notes for Active Blockers Only

Porting notes should track unresolved blockers, not routine translation cleanup.

**Do:** Keep `Porting note:` comments for active regressions, workarounds, or non-obvious elaboration failures.
**Don't:** Add or keep `Porting note:` comments for straightforward mathport-output corrections that now match source behavior.

## Rebase Branches Without Follow-Up Merge Commits

After rebasing a port branch, keep history linear.

**Do:** Push the rebased branch with `git push --force-with-lease`.
**Don't:** Merge master into a branch that has already been rebased.

## Keep Post-Review Updates as Incremental Commits

Reviewers need a stable commit-to-comment mapping after review starts.

**Do:** Add follow-up commits for review feedback and reserve force-push for required rebase or sync steps.
**Don't:** Force-push ordinary review-fix updates when incremental commits preserve review context.

## Remove Temporary Attempt Markers from Titles Before Merge

Final PR titles should be stable and release-quality.

**Do:** Remove retry counters and scratch markers before merge approval.
**Don't:** Merge titles containing attempt numbers or temporary debugging labels.

## Justify New Imports During Review

Each newly added import should have a concrete declaration-level reason.

**Do:** Explain which declarations require the import when reviewers ask.
**Don't:** Keep unmotivated imports after dependent code is removed.

## No-Match Behavior Must Be Explicit for Search Tactics

Tactic refactors must specify no-match semantics for each mode.

**Do:** Define and test no-match behavior for recursive and non-recursive forms.
**Don't:** Leave no-match handling implicit or untested.

## Disabled Tests Must Carry Explicit Capability Limits

Temporarily disabled tests require visible rationale.

**Do:** Annotate each disabled test with the missing backend capability and keep active tests for shipped behavior.
**Don't:** Comment out blocks of tests without recording why they are disabled.

## Keep `#align` Attached with No Spacer Lines

`#align` entries should be visually and semantically attached to their declaration.

**Do:** Place each `#align` immediately after the declaration with no blank separator line.
**Don't:** Insert spacer lines between declaration endings and `#align` entries.

## Keep `#align` Statements on One Line

`#align` entries are easier to grep and audit when each entry is one physical line.

**Do:** Keep each `#align` entry on a single line even when the name is long.
**Don't:** Wrap one `#align` entry across multiple lines for formatting.

## Do Not `#align` Private Declarations

`#align` metadata is for cross-file name mapping.

**Do:** Add `#align` entries for non-private declarations that need cross-file mapping.
**Don't:** Add `#align` entries for private declarations.

## Porting Notes Must Record Exact Error Kinds

Porting breadcrumbs should preserve the real failure category for future debugging.

**Do:** Record the exact compiler error kind and representative message in unresolved-error notes.
**Don't:** Rewrite unknown-constant failures as instance failures, or instance failures as unknown constants.

## Unresolved Linter Workarounds Must Record Tried Alternatives

Temporary lint workarounds should preserve debugging history for follow-up cleanup.

**Do:** Record at least one attempted canonical rewrite, simplification strategy, or option check when a lint workaround remains.
**Don't:** Keep unresolved linter workarounds without noting what was already tried.

## Utility Scripts Need Purpose Headers

Automation scripts should state rewrite intent at the top of the file.

**Do:** Add a short header comment describing what the script changes.
**Don't:** Merge scripts whose behavior must be inferred from implementation details.

## Remove Local Artifact Files Before Review

PR diffs should not include editor backups or workstation-specific helper files.

**Do:** Remove accidental files such as `.orig` backups and local one-off scripts before requesting review.
**Don't:** Leave machine-local artifacts in committed port PR diffs.

## Skip Ports That Are Intentionally Deferred Upstream

Some Lean 3 modules are intentionally deferred because Lean 4 replacements are in flight.

**Do:** Defer such ports, keep tracking metadata explicit, and use `#noalign` when there is intentional non-correspondence.
**Don't:** Spend review bandwidth on short-lived manual ports when upstream alternatives are already planned.

## Keep Forward-Port Diffs Baseline-Shaped

Forward ports are easiest to review and sync when they stay close to source and mathport shape.

**Do:** Keep proof and declaration structure close to baseline during the forward port and defer golf-only cleanup.
**Don't:** Mix optional golfing or stylistic rewrites into a forward-port PR that should primarily track upstream changes.

## Avoid File Renames in Active Dashboard-Tracked Port Ranges

Renames during active port tracking reduce dashboard traceability and complicate dependency mapping.

**Do:** Keep file paths stable during active forward-port ranges or isolate the rename in a dedicated move-only PR.
**Don't:** Rename and semantically port the same tracked file in one PR when port-status traceability is needed.

## Revert Known Upstream Mistakes as Pure Sync Updates

When source changes are later confirmed as mistakes, forward ports should mirror the correction cleanly.

**Do:** Revert mistaken semantic changes and keep the forward-port PR focused on synchronization metadata updates.
**Don't:** Preserve known-bad source behavior in mathlib4 for historical fidelity once the source side has corrected it.

## Use `start_port.sh` for New Port Branches

Canonical bootstrap history keeps port review and dependency replay predictable.

**Do:** Initialize new port branches with `start_port.sh` so baseline and manual-fix commits follow expected structure.
**Don't:** Open fresh port PRs from ad hoc history that skips the standard bootstrap commits.

## Open Port PRs from Repository Branches With CI Access

Port workflow depends on full CI and cache integration.

**Do:** Open port PRs from repository branches that run the full project CI workflow.
**Don't:** Keep active port PRs on fork-only branches that cannot run the expected CI pipeline.

## Pair `awaiting-review` With `awaiting-CI` Until Checks Finish

Queue labels should encode both author readiness and CI readiness.

**Do:** Add `awaiting-CI` when setting `awaiting-review` before required checks finish.
**Don't:** Leave a pre-CI PR labeled only `awaiting-review`.

## Rename Declarations Instead of Rewriting `#align` Targets

Alignment metadata should stay stable while declaration names converge.

**Do:** Keep established `#align` targets and rename the Lean 4 declaration when alignment is wrong.
**Don't:** Rewrite established `#align` targets as a shortcut for mismatched declaration names.

## Timeout Porting Notes Must Enumerate Added Binders

Timeout workarounds are reviewable only when structural edits are explicit.

**Do:** List each added local helper such as new `let` binders in the nearby timeout `Porting note:`.
**Don't:** Leave timeout notes that mention performance issues without naming the exact structural edits.

## Split Bootstrap Script Edits from Semantic Ports

Port bootstrap and workflow scripts should be reviewed as infra changes.

**Do:** Land `start_port.sh` or workflow-script edits in a dedicated infra PR.
**Don't:** Mix incidental script edits into theorem or tactic port PRs.

## Require Consensus Before Sweeping Naming Renames

Convention-level rename campaigns should be agreed before code churn starts.

**Do:** Reach naming consensus on Zulip and link it in the PR before large rename batches.
**Don't:** Start sweeping convention renames without established reviewer consensus.

## Rebuild Hard-To-Trace Port Files from Fresh Baseline

When diff provenance is unclear, reset to a known generated baseline first.

**Do:** Replace the file with fresh mathport output and replay only minimal required edits.
**Don't:** Continue stacking manual edits on top of a file that no longer matches a known baseline.

## Resolve Obsolete Review Threads Promptly

Review state should reflect current code state.

**Do:** Resolve conversations after requested changes are applied and verified.
**Don't:** Leave obsolete resolved threads open during active review.

## PR Titles Must Match Landed Scope

**Do:** Keep the PR title aligned with declarations and files that actually land.
**Don't:** Claim unported features or future follow-up work in the PR title.

## Follow Dashboard Coordination Requests Before Porting

**Do:** Ping listed owners or blockers before porting a file when the dashboard requests coordination.
**Don't:** Start parallel work on a dashboard-claimed file without that coordination.

## Keep `#align` Out of Tactic-Internal Declarations

**Do:** Keep `#align` coverage on stable user-facing declarations.
**Don't:** Add `#align` entries for tactic-internal helper declarations.

## Keep Stacked Port PRs Independently Mergeable

Ports should be reviewable and mergeable without unrelated blockers whenever possible.

**Do:** Keep port PRs independent, and explicitly document the blocker when temporary stacking is unavoidable.
**Don't:** Stack unrelated semantic ports on top of notation or infrastructure PRs without an explicit dependency reason.

## Use Temporary Example Comment-Outs with Restoration Notes

When only examples are blocked by a known porting gap, keep theorem/API work moving with explicit local breadcrumbs.

**Do:** Temporarily comment out blocked examples with a nearby `Porting note:` that names the blocker and restoration trigger.
**Don't:** Silently drop failing examples or rewrite unrelated theorem statements just to bypass one blocked example.

## Refresh Long-Lived Branches Against `master`

Long-running PR branches must stay conflict-manageable for reviewers.

**Do:** Rebase or merge `master` regularly and keep conflict status visible in the PR discussion.
**Don't:** Leave long-lived branches stale until conflict volume blocks review.

## Put Pure File Moves in an Isolated First Commit

**Do:** Make the first commit move files without semantic edits, then stack semantic commits.
**Don't:** Mix path moves and semantic refactors in the same commit when reviewers need to verify relocation separately.

## Delay Merge While Parallel PRs Duplicate the Same Declaration

**Do:** Hold merge, rebase after the dependency lands, and confirm duplicate declarations are removed.
**Don't:** Merge while parallel PRs still define the same declaration family in different files.

## Use `git revert` for Reviewed Rollbacks

**Do:** Use `git revert` to undo reviewed commits while preserving branch history.
**Don't:** Rewrite history to erase reviewed commits during active review.

## Preserve Canonical Port Header Text

**Do:** Keep the standard port header block intact and update only source module and upstream commit id fields.
**Don't:** Edit, reorder, or delete canonical port header lines during routine cleanup.

## Close Superseded PRs Explicitly

**Do:** Add `closes #...` in replacement PR descriptions when superseding earlier PRs.
**Don't:** Leave superseded PR chains open without explicit closure linkage.

## Credit Borrowed PR Code Explicitly

When a PR reuses substantial code from another contributor branch, preserve attribution in the merge commit text.

**Do:** Add `Co-authored-by:` lines for substantial borrowed patch chunks.
**Don't:** Merge large borrowed code blocks without co-author attribution.

## Add Align Entries for Simps-Generated Lemmas

Generated helper lemmas are part of the ported surface and need explicit mapping when they correspond to Lean 3 names.

**Do:** Add align entries for relevant simps-generated helper lemmas in the same PR.
**Don't:** Align only primary declarations while leaving generated helper lemmas untracked.

## Universe Reorders Need Explicit Porting Intent

Universe-level reorder edits can silently diverge from source structure in forward ports.

**Do:** Keep universe-parameter order aligned with the source in routine ports.
**Don't:** Reorder universe binders silently; if reorder is required, add a nearby Porting note and tie it to upstream sync context.

## Include Motivation for Non-Obvious Utility APIs

**Do:** Explain concrete downstream use cases in the PR description when introducing a new utility API whose value is not immediately obvious.
**Don't:** Ask for merge on abstraction-heavy APIs without a stated motivating workflow or sample application.

## Keep `#align_import` Baselines Updated During Forward Ports

**Do:** Update `#align_import` commit hashes when rebasing onto newer mathlib3 baselines or when source-range provenance changes.
**Don't:** Leave stale `#align_import` hashes after syncing a forward port to a new upstream baseline.

## Keep Large Mechanical Syntax Sweeps Script-Generated and Isolated

**Do:** Put broad syntax-only or punctuation-only rewrites in a dedicated PR and document the script or command that generated the edits.
**Do:** Keep large mechanical sweeps semantically unsurprising so reviewers can sample-check safely.
**Do not:** Mix large manual reflow or formatting churn with semantic theorem or API changes in the same PR.

## Use `#align_import` in Forward Ports to Preserve History

When forward-porting from a mathlib3 SHA that is not HEAD, use `#align_import` to record the source commit and preserve the alignment history.

**Do:**
```lean
#align_import field_theory.normal from "leanprover-community/mathlib"@"9fb8964792b4237dac6200193a0d533f1b3f7423"
```
**Don't:** Skip `#align_import` in forward-port PRs — keeping it helps people porting from HEAD who don't know to change their imports.

**Reference (PR 6273):**
> "In an effort to help people porting from HEAD who don't know to change their imports: `#align_import`..."

## Copyright Attribution: Use Real Author Name

In copyright headers, use the actual author's name, not a generic pseudonym or another contributor's name.

**Do:** `Copyright (c) 2023 Jz Pan` — the person who actually wrote the code
**Don't:** Attribute code to "Kenny" or another contributor when a different author wrote the actual code

**Reference (PR 6285, kbuzzard):**
> "My instinct is that we should stick to the standard syntax and just have copyright 2023 Jz Pan. Kenny did lots of great things for mathlib but he did not write this code — you did!"

## Update Module Docstring Year When Making Substantive Changes

When a PR makes significant changes to a file, update the copyright year in the module docstring to reflect the current year.

**Do:** Update the year in the module docstring header when making substantive changes.
**Don't:** Leave the copyright year unchanged when a file has been significantly revised.

**Reference (PR 6236):**
> "Should this be `2023`?" — TwoFX noted a copyright year discrepancy in a newly created file.

## Do Not Add `library_note` for Temporary Removal Hypotheses

When a library is in flux and hypotheses are being removed/added frequently, avoid adding `library_note` comments for temporary changes.

**Do:** "We're continuously changing the library now, such notes are not necessary."
**Don't:** Add `library_note` entries for hypothesis removals that are part of an ongoing refactor.

**Reference (PR 6220, ocfnash):**
> "We're continuously changing the library now, such notes are not necessary."

## Verify Revert PRs Don't Revert Content That Should Stay

When a PR reverts an earlier change, verify that the content being reverted should actually be removed — not content that was corrected and needs to remain.

**Do:** Check that the revert target was a genuine error, not a needed correction that happened to cause a merge conflict.
**Don't:** Revert content without verifying the original removal was correct.

**Reference (PR 6254):**
> "The changes in this file should definitely not be reverted." — eric-wieser on `ULiftable.lean` changes.

## Defer Dependency-Blocked Suggestions Cleanly

**Do:** Revert or defer reviewer suggestions that are blocked by missing dependencies, and record the follow-up target explicitly.
**Don't:** Merge half-applied dependency-blocked suggestions that leave temporary API churn in the current PR.

## Mark Generalization Refactors as No-Align or After-Port

**Do:** Use `#noalign` or explicit after-port labeling when a refactor generalizes a ported declaration beyond direct Lean 3 correspondence.
**Don't:** Keep direct `#align` mappings on declarations whose statement or abstraction level no longer matches source intent.

## Keep Placeholder Port Headers and No-Align Inventory in Sync

**Do:** Update placeholder-file port header commit ids together with the current `#noalign` inventory when syncing upstream placeholder modules.
**Don't:** Bump placeholder port header hashes without reviewing and refreshing intentional non-correspondence markers.

## Keep Refactors API-Nonregressive

**Do:** Preserve existing user-facing declarations during refactors, or land explicit compatibility replacements in the same PR.
**Don't:** Merge refactors that remove established definitions or lemmas with a plan to restore them later.

## Keep One-Off Migration Scripts Temporary

**Do:** Add a short purpose header and planned removal window to one-off migration scripts, then remove them after the migration lands.
**Don't:** Keep temporary migration scripts as permanent repository tooling without lifecycle notes.

## Don't Remove `#align` Lines When Moving Files

When relocating files, preserve all valid `#align` lines — removing them during move-only PRs is extra churn that serves no purpose.

**Do:** Keep existing `#align` entries during file moves.
**Don't:** Delete or modify `#align` lines in a move-only PR.

(PR 3966)

## Don't Mix Cleanup into Forward-Port PRs

Forward-port PRs should stay close to the source shape. Golf-only or cleanup-only changes in the same PR obscure the actual forward-port delta.

**Do:** Keep forward-port PRs focused on porting source changes; send golf or style cleanup as separate follow-up PRs.
**Don't:** Mix cleanup/golf changes into forward-port diffs.

(PR 3888: "Please don't mix cleanup with forward-porting")

## Don't Move SHA Labels Backward

When updating forward-port SHA metadata, use the newest available mathlib3 SHA — never move backward to an older SHA.

**Do:** Use the latest mathlib3 SHA for the port base.
**Don't:** Move SHA labels backward or use stale commit references.

(PR 3449: moving SHA backwards during rebase criticized)

## Fix Underlying Lemma Names Instead of Editing `#align` Targets

When `#align` causes `norm_cast` complaints or duplicate alignment issues, fix the lemma name — don't rewrite the `#align` target.

**Do:** Fix the underlying lemma name so the `#align` correctly points to it.
**Don't:** Edit the `#align` target itself to work around the issue.

**Exception:** When the mathlib3 name was a documented bug, add a porting note. (PR 3671)

## Set Explicit Priorities on `ext` Lemmas That Need to Fire First

When the wrong extensionality lemma fires and manual `ext` calls are needed, add a local priority attribute instead.

**Do:** `@[ext high]` or `@[ext 1100]` on the preferred lemma.
**Don't:** Repeat manual `ext` calls when a priority attribute resolves the issue.

(PR 3441: ext lemma priority set)

## Porting Notes Should Be Precise: Explain What Was Added vs. Preserved

Generic porting notes don't help future reviewers. Be specific about what changed and why.

**Do:** "Added because `simp` no longer proves this; `simp only [← lemma1, lemma2]` needed."
**Don't:** "Porting note:" without explaining what was added and what the mathlib3 behavior was.

(PR 3431, PR 3443)

## Maintain Import Ordering from mathlib3

Import ordering can affect elaboration in subtle ways. Keep the same import order as mathlib3.

**Do:** Keep the mathlib3 import sequence during ports.
**Don't:** Reorder imports for style when the order affects elaboration behavior.

(PR 3609: import ordering issue raised)

## Add `-- Porting note: new` for Newly Added Declarations in Ports

When a declaration is added during porting that doesn't correspond to a mathlib3 declaration, mark it explicitly.

**Do:** `-- Porting note: new` above the declaration.
**Don't:** Add new declarations without marking them as porting additions.

(PR 3457)

## `noncomputable` Markers Need Porting Notes

Lean 4's `simp` no longer flags unnecessary `noncomputable` markers the way Lean 3 did. When `noncomputable` is kept for porting reasons, document why.

**Do:** Add a porting note explaining why `noncomputable` is kept when it could be removed in Lean 4.
**Don't:** Leave unexplained `noncomputable` that were needed in mathlib3 but may not be needed in Lean 4.

(PR 3537)

## `dot` Notation Breaks with Structure Changes; Use `dsimp only` Workaround

When dot notation on projections (e.g., `Function.update`) stops working after structure changes, `dsimp only` before the problematic tactic can restore it.

**Do:** `dsimp only` before `apply_fun` or other tactics that need to see through projection notation.
**Don't:** Keep failing dot-notation tactics without trying `dsimp only` first.

(PR 3466, PR 3651: `dsimp only` before `apply_fun`)

## Re-Benchmark Performance Patches When Lean Core Updates

When a performance-related patch may depend on Lean core internals, bench the patch again after bumping Lean to a new version.

**Do:** Re-run benchmarks after mathlib is bumped to a new Lean RC before merging performance patches
**Don't:** Assume a heartbeat or compilation-speedup patch still applies after core changes

**Reference (PR 6530, jcommelin):**
> "I would like to see whether this patch is still needed after recent (and upcoming) changes to Lean. So I suggest we bench again when mathlib is bumped to the next rc."

## Use Full Module Paths in Docstrings for Linking

When referring to other mathlib declarations in docstrings, use full module paths so doc-gen can link them.

**Do:** `the lemma is in \`Mathlib.LinearAlgebra.Matrix.Determinant\``
**Don't:** Short names that don't link in generated documentation

**Reference (PR 6577, eric-wieser):**
> "Can you change this to use the full path? It will be easier to teach doc-gen how to link those."

## Performance Patches: Leave Headroom on `maxHeartbeats`

When reducing `maxHeartbeats` to fix a slow proof, leave some margin rather than cutting to exactly the observed minimum.

**Do:** Set `maxHeartbeats` to a value with ~2x headroom above the observed baseline
**Don't:** Set `maxHeartbeats` to the minimum observed value — subsequent changes can break it

**Reference (PR 6564, ocfnash):**
> "Just that we should leave some headroom on `maxHeartbeats` to avoid annoying brittleness to subsequent changes."

## `Submodule.Pcomap`: Add Complementary Lemma When Adding `Submodule.map`

When adding a lemma involving `Submodule.map`, consider whether the complementary `Submodule.pcomap` lemma should also be added or documented.

**Do:** Consider whether the complementary `Submodule.Pcomap` (pullback of a submodule) should be defined alongside `map`
**Don't:** Leave only one direction of a submodule map/correspondence without noting the complement

**Reference (PR 6590, ADedecker):**
> "Would it be worth defining `Submodule.Pcomap` that does this kind of things?"

## Update Module Docstrings When File Content Changes

When a file's content changes materially (adding/removing theorems, changing imports), update the module docstring to reflect the new content.

**Do:** Update the module docstring to mention new results or removed imports when file content changes
**Don't:** Keep stale module docstrings that describe old file content

**Reference (PR 6562, eric-wieser):**
> "This docstring and the module docstring should be updated to reflect the new generality."

## Splitting Files Is Reversible; Merging Is Not — Prefer Splitting When Uncertain

When uncertain about whether to split a new file or add to an existing one, prefer splitting. Merging two files is much harder than later joining split files.

**Do:** Create a new file for new results when the file structure is unclear — you can always merge later
**Don't:** Add significant new content to an existing file when a split is cleaner and more aligned with the directory structure

**Reference (PR 6666, Vierkantor):**
> "Splitting is reversible, merging is not."

## Ask About Import Necessity During Review

When reviewing a PR that adds imports, ask whether all imports are actually necessary — unused imports indicate the code may not be using the intended API.

**Do:** "Are all these imports necessary?" when reviewing new imports
**Don't:** Accept imports without questioning whether they are used directly

**Reference (PR 6657, riccardobrasca):**
> "Are all these imports necessary?"

## Ask About Universe Polymorphism Feasibility

When reviewing a declaration with explicit universe parameters, ask whether universe polymorphism is feasible and would improve generality.

**Do:** "I think you should try to make everything universe polymorphic, if possible."
**Don't:** Accept non-universe-polymorphic declarations without questioning whether polymorphism is feasible

**Reference (PR 6500, tb65536):**
> "I think you should try to make everything universe polymorphic, if possible."

## Ask About Explicit Types on `def` Declarations

When reviewing `def` declarations, ask whether explicit types are placed on definitions — propositions should be `theorem`, not `def`.

**Do:** Verify that definitions use `theorem` for propositions rather than `def`
**Don't:** Accept `def` for propositional declarations when `theorem` is more idiomatic

**Reference (PR 6658, eric-wieser):**
> "`forall_sum_pi` and `exists_sum_pi` should be `theorem`s, not `def`s."

## Do Not Commit `.olean` Files in Feature PRs

Compiled `.olean` files should not be checked into the repository in feature or refactor PRs.

**Do:** Ensure the PR only contains source code changes; `.olean` files belong in CI cache, not the repo
**Don't:** Commit `.olean` files as part of a feature or refactor PR

When experimentation requires `.olean` files for communication, clearly mark the intent and revert before merging.

(PR 6965, jcommelin: "You checked in an `.olean` file. I guess that isn't what you intended.")

## Explain Performance Improvement Methodology in PR Description

When a PR makes performance improvements (especially to structure instances), explain how the changes were discovered and whether they are expected to be comprehensive.

**Do:** Describe the discovery process (e.g., "used a Lean.Linter to check for syntactic equality overlaps") and whether all instances were caught
**Don't:** Submit a performance PR without explaining the methodology

Reviewers need to assess completeness: is this a systematic fix or a sample? Future work to systematize the approach should be mentioned.

(PR 6965, mattrobball, sgouezel on "I expanded. Please let me know how it reads. What I did was kinda hacky.")

## Use `assert_not_exists` as Import Regression Guard

When a chore PR removes an import dependency (e.g., ensuring `Ring/Defs` doesn't depend on `Group/Basic`), add an `assert_not_exists` declaration as a regression guard.

**Do:** `assert_not_exists (H : Function.Injective (Ring.subone : R →* Group))` to prevent re-introduction of the dependency
**Don't:** Remove the import without adding a regression guard

This documents the intended import boundary and prevents future accidental re-introduction.

(PR 6956, alexjbest: "Maybe we can add an `assert_not_exists` call to ensure this doesn't regress?")

## Archive Files Should Reflect Current Best Practices

`Archive/` entries should demonstrate the best way to do things with *current* mathlib, not just historical solutions.

**Do:** Replace Archive proofs with modern best-practice proofs when the Archive was written against an older library version
**Don't:** Preserve historical proofs in Archive when the current library can express the result more cleanly

The Archive is a demonstration space, not a historical leaderboard. Users should learn good Lean style from Archive examples.

(PR 6907, eric-wieser: "My view is that `Archive` should be demonstrations of the best way to do things with *current* mathlib, not just a historical leaderboard.")

## Handle New Lemmas Introduced by Merged Code

When a merge introduces new lemmas that require statement updates, the author who triggered the merge is responsible for handling those updates.

**Do:** Update lemma statements as needed after a merge, before requesting re-review
**Don't:** Request maintainer merge while merge-introduced lemma statement changes are still pending

If the merge introduced changes that need updating, handle them proactively rather than leaving them for the reviewer to catch.

(PR 6996, eric-wieser: "There's a new lemma that came in with the merge, that will need its statement updating." — handled by mans0954)

## Split Large Multi-File PRs for Faster Review

Large multi-file PRs should be split into smaller focused PRs to speed up review.

**Do:** For a PR with multiple files, consider cutting a focused first PR with only the first file, then submitting subsequent PRs for remaining files.
**Don't:** Submit a large undifferentiated PR when the reviewer can only effectively review one part at a time.

**Reference (PR 7074, sgouezel):**
> "It would probably speed up the review process if you cut the PR in two, with only the first file in the first PR."

## Use `protected def` for Structure Projection Names in Helper Namespaces

When defining a helper `def` inside a namespace that coincides with a structure projection name, make it `protected def` so `#print` doesn't show it by default.

**Do:** `protected def pointwiseSetSMulSubmodule` when the helper shares a name with a structure projection
**Don't:** Plain `def` for helpers that overlap with projection names — they'll pollute `#print` output

**Reference (PR 7140, eric-wieser):**
> "One minor drive-by suggestion: this could be a `protected def`."

## Add Docstrings to Notation Declarations So `#print` Is Useful

Notation declarations should have docstrings so that `#print` gives useful output.

**Do:** Add a docstring above notation declarations so `#print notation_name` outputs something informative
**Don't:** Leave notation declarations undocumented — `#print` output is empty or unhelpful without a docstring

**Reference (PR 7183, eric-wieser):**
> "`#print` without a docstring is not useful for documentation purposes."


## Don't Rely on `rw [a, b, c]` Equaling `rw [a]; rw [b]; rw [c]`

While `rw [a, b, c]` is syntactically equivalent to sequential `rw` calls, the equivalence is not always semantically transparent — especially in complex goal states where later rewrites can affect earlier rewrite results.

**Do:** Use explicit sequential `rw` calls when the rewrite order matters, or when the goal state changes in non-obvious ways between rewrites
**Don't:** Assume that `[a, b, c]` always rewrites correctly when written as one call vs. three separate calls

**Rationale:** Sequential rewrites can interact in subtle ways. Explicit sequential calls make the intent clear and prevent unexpected behavior.

**Reference (PR 7531, eric-wieser):**
> "I prefer to avoid `rw [a, b, c]` when possible."

## Non-Commutative Generalizations Need Separate PRs with Zulip Discussion

When a PR proposes to remove commutativity assumptions (e.g., generalizing from `CommRing` to `Ring`), this is a significant API change that requires careful review. Split such generalizations into separate PRs and discuss on Zulip first.

**Do:** Open a separate PR for the non-commutative generalization with clear motivation and examples
**Don't:** Bundle non-commutative generalizations with other changes in a single PR

**Rationale:** Non-commutative generalizations can require different definitions, proofs, or API surfaces. Separating them makes review tractable and changes reversible.

## Forward-Port Comments Must Reference Original Lean 3 PR

In forward-port PRs, when leaving comments about issues that existed in the original Lean 3 PR, reference the original PR number so future readers can trace the discussion.

**Do:** "Forward port of mathlib#18629" or "See https://github.com/leanprover-community/mathlib/pull/18629"
**Avoid:** Comments that only exist in the mathlib4 PR without noting the original Lean 3 discussion

**Rule:** If a comment is a follow-up from Lean 3, note the original Lean 3 PR number. Forward-port PRs should not duplicate Lean 3 design discussions — they should be handled in follow-up PRs referencing the original.

**Reference (PR 8009, eric-wieser):** "Since this is a forward-port PR, I think this is best left to a follow-up. The ideal place for this comment would have been https://github.com/leanprover-community/mathlib/pull/18629!"

**Reference (PR 7581, eric-wieser):**
> "For noncommutative rings this requires a different definition... a separate PR would be cleaner."

## Delaborator/Unexpander Demos Must Land as Tests

Delaborator and unexpander behavior examples should be preserved as tests, not left as temporary reviewer scaffolding in source files.

**Do:** Add committed tests using `#check` and `#guard_msgs` in a test file.
**Do:** Keep purely explanatory snippets in the PR description when they are not intended as tests.
**Don't:** Add temporary in-file demo examples that are expected to be deleted before merge.

**Rationale:** If behavior is worth showing during review, it is usually worth preserving as a regression test.

## Rename-Heavy PRs Must Enumerate Renamed Theorems in Commit Messages

Large rename passes are easier to review when reviewers can quickly audit the rename surface from commit text.

**Do:** Include an explicit list (or machine-generated summary) of renamed declarations in commit messages for rename-focused PRs.
**Don't:** Leave rename scope implicit when many declarations are renamed.

**Rationale:** Explicit rename inventory reduces reviewer friction and helps downstream porting/alignment work.

## Keep Feature PRs Free of Unrelated Cosmetic Churn

Feature PRs should not include broad style cleanups unrelated to the feature itself.

**Do:** Keep cosmetic rewrites (`$`/`<|`, parentheses, formatting-only edits) in dedicated style PRs.
**Don't:** Mix feature logic with unrelated cosmetic edits across untouched lines.

**Rationale:** Reviewers need to focus on semantic changes; unrelated style churn slows review and hides regressions.

**Reference (PR 8820, kmill):**
> "In a feature PR, do not make unrelated cosmetic changes or style improvements."

## Rebase or Merge Master to Shrink Artificial Diffs Before Final Review

Cherry-picks and stale branches can inflate diffs with already-merged changes.

**Do:** Rebase or merge `origin/master` before final review when GitHub shows unrelated historical changes.
**Don't:** Request full review on an inflated diff that obscures the true patch.

**Rationale:** Review quality drops when reviewers cannot isolate the real change set.

**Reference (PR 8887, eric-wieser):**
> "Please run `git merge origin/master` to shrink the diff on this PR."

## Use PR-Template `depends on: #...` Metadata for Stacked PRs

When a PR depends on another open PR, record the dependency explicitly in the template dependency checklist.

**Do:** Add `depends on: #NNNN` entries in the PR description for prerequisite branches.
**Don't:** Rely on comment threads alone to communicate stacking dependencies.

**Rationale:** Explicit dependency metadata prevents accidental out-of-order merges and helps reviewers follow stacked work.

**Reference (PR 8887, eric-wieser):**
> "You should write `#9005` in the PR description in the dependent PRs section, as described in the PR template."

## Rename-Only PRs Must Preserve Declaration Kind and Formatting Scope

Pure rename PRs should stay token-focused.

**Do:** Keep declaration kinds (`theorem`/`lemma`) unchanged unless there is explicit design intent.
**Do:** Limit edits to the naming change and required mechanical fallout.
**Don't:** Add opportunistic theorem-kind rewrites or broad line reflow in rename-only PRs.

**Rationale:** Rename PRs are already large and mechanical; extra semantic-style churn hides the actual rename diff.

**Reference (PR 8927, alreadydone + eric-wieser):**
> "Why all the changes from theorem to lemma?"
> "Rewrapping lines ... seems unnecessary for a PR that just replaced `S` with `s`."

## Split File-Rename Churn from Semantic Refactors

File renames and path moves can dominate diffs and should usually be isolated.

**Do:** Land file-rename-only changes in a separate PR (or at least a clearly isolated commit) before semantic refactors.
**Don't:** Mix broad rename/path churn with behavioral changes in one review pass.

**Rationale:** Reviewers need to read semantic changes without scrolling through rename noise.

**Reference (PR 9012, erdOne):**
> "Can you split the file rename into a separate PR so that the diff looks better?"

## Update Regression Tests When Rewrite/Tactic Output Changes

Behavior-affecting theorem changes can alter `rw?`, `simp`, or rewrite-search outputs.

**Do:** Update affected golden/regression tests in the same PR when output surfaces change.
**Don't:** Merge output-surface changes while leaving expectation files stale.

**Rationale:** These test suites are API contracts for developer tooling behavior.

**Reference (PR 9083, YaelDillies):**
> "You changed what lemmas `rw?` finds and the tests expect a specific output."

## Keep Review-Queue Labels Current

PRs should not sit unlabeled during active development/review.

**Do:** Use labels like `awaiting-review`, `awaiting-author`, or `WIP` to reflect current status.
**Don't:** Leave PRs without status labels; they can silently miss reviewer queues.

**Rationale:** Label hygiene is operational infrastructure for reviewer triage.

**Reference (PR 9163, RemyDegenne):**
> "Basically never leave a PR without a label."

## Split Prerequisites into Preliminary PRs and Declare Dependencies

When a main theorem PR needs preparatory lemmas or definitions, separate them.

**Do:** Open prerequisite PRs first and mark dependency links in the main PR description.
**Don't:** Bundle broad prerequisites and final theorem together when they can be reviewed independently.

**Rationale:** Smaller dependency steps unblock review and isolate contentious design choices.

**Reference (PR 9163, YaelDillies):**
> "You would get better feedback if you split off the prerequisites."

## Stage Large Refactors in Reviewable Passes

For big API refactors, sequence work into mechanical and semantic phases.

**Do:** Prefer sequence: rename+deprecate, then add new lemmas, then refactor call sites.
**Don't:** Submit one monolithic PR with renames, new API, and semantic refactors mixed together.

**Rationale:** Staging reduces stale-review risk and shortens review turnaround.

**Reference (PR 9145, joneugster):**
> "Make one PR for renaming ... a second for new lemmas ... and a third for refactors using them."

## Explain Temporary Upstream Workarounds in the PR Description

Compatibility patches that intentionally mirror temporary upstream behavior need explicit context.

**Do:** State why the workaround exists and when it is expected to be removed.
**Don't:** Land temporary compatibility code with no description of its transient nature.

**Rationale:** Without context, reviewers cannot judge whether temporary churn is intentional.

**Reference (PR 9176, eric-wieser):**
> "Can you add to the PR description explaining why this is temporary?"

## Parser and Metadata Migrations Need Targeted Regression Tests

Small parser or metadata cleanups can have non-obvious tooling fallout.

**Do:** Add focused tests for parser fixes and metadata deduplication checks (for example `#align` collision prevention).
**Don't:** Treat parser/metadata changes as trivial chores without regression coverage.

**Rationale:** Failures often surface only in CI-scale workflows, not local spot checks.

**References:** PR 9128, PR 9178.

## Batch 92 Signals: Merge-Queue Discipline for Ongoing Review

Even after `bors` interaction starts, reviewers expect active maintenance of description quality and quick conflict/build follow-up.

**Do:** Update the top PR message when asked, and resolve conflict/import/build issues before requesting final merge.
**Don't:** Leave stale commit-message text or unresolved queue blockers while asking for merge.

**Reference (PR 9200, PR 9210):** commit-message update request and conflict/build follow-up before final merge.

## Batch 92 Signals: Mechanical Sweeps Need Selective Rollback When Needed

Large mechanical style sweeps should prioritize reviewability over total churn completion.

**Do:** Revert contentious sub-slices when tooling or binder constraints make the style rewrite fragile.
**Don't:** force a full-scope mechanical rewrite through review when one area is not robust.

**Reference (PR 9215):** rollback of `Data/List` subset after binder-name limitations.

## Batch 92 Signals: Large Feature PRs Can Merge Without Exhaustive Follow-Up Lemmas

For deep feature PRs with heavy thread traffic, reviewers may approve a coherent core and explicitly defer extra lemmas to follow-ups.

**Do:** converge on a stable core theorem/API set, then spin off additional lemma requests to subsequent PRs.
**Don't:** block merge on every optional extension once reviewers agree the current feature slice is sound.

**Reference (PR 9210):** reviewer agreement to merge now and defer additional lemmas.

## Land Core Result First, Queue API Expansion Follow-Up

When a theorem PR becomes dense with secondary refactors and generalizations, keep the central result mergeable and move optional expansions to follow-up PRs.

**Do:** Merge the core theorem/API and explicitly track follow-up improvements in new PRs.
**Don't:** Keep adding speculative extensions to an already review-heavy PR after key design concerns are resolved.

**Rationale:** This keeps review cycles short and avoids mixing acceptance of the core theorem with unresolved extension design.

**Reference (PR 9210):** reviewers explicitly suggested deferring additional `IsLocalizedModule` improvements to follow-up work.

## Non-Obvious Abstractions Need Concrete Motivation in the PR Body

PRs introducing new abstractions (typeclasses, hierarchy nodes, framework layers) should state the concrete downstream problem they solve.

**Do:** name the target theorem/generalization and why existing abstractions are insufficient.
**Don't:** rely on a bare discussion link or abstract "might be useful" rationale.

**Reference (PR 9307):** review stalled until concrete motivation and payoff were clarified.

## Keep Review-State Labels Accurate on Long-Running PRs

Long-running PRs should keep `awaiting-author` and `awaiting-review` labels synchronized with actual readiness.

**Do:** flip labels as soon as a revision is ready for reviewer pass.
**Don't:** leave stale labels that hide review-ready status.

**Reference (PR 9317, fpvandoorn):** reviewer explicitly requested label correction before continuing review.

## Separate Mechanical Codemods from Tooling Incubation PRs

Repository-wide mechanical rewrites and the script/tool under development should be reviewed as separate artifacts.

**Do:** land pure codemod churn with clear scope/RFC context, and keep evolving scripts in dedicated WIP/tooling PRs until safety constraints are settled.
**Don't:** couple broad mechanical churn with actively changing script behavior in one review unit.

**Reference (PRs 9319 and 9320):** style codemod merged separately while script work remained WIP.

## Batch 93 Signals (PRs 9300-9399)

### Use reviewdog for Automated Style and Import Checks
reviewdog provides automated lint-style and import checks on PR diffs.

**Do:** Address reviewdog-reported lint-style issues (redundant `← smul_eq_mul`, argument order, etc.) before requesting merge.
**Don't:** Ignore automated lint reports that suggest concrete code improvements.

**Reference (PR 9334):** reviewdog lint-style suggestions on `mul_assoc, mul_comm` rewrite patterns.

### Match File Placement to Existing Module Conventions
When adding to a module family, follow existing file organization patterns.

**Do:** Place `PiTensorProduct` additions in `RingTheory.PiTensorProduct` to match `RingTheory.TensorProduct` layout.
**Don't:** Create new file locations that break established module organization conventions without discussion.

**Reference (PR 9395, eric-wieser):** "I think this should go in `RingTheory.PiTensorProduct` to match `RingTheory.TensorProduct`."

### Relax Assumptions as Part of Generalization-Focused Review
When reviewing generalization PRs, actively ask whether assumptions can be weakened.

**Do:** Request assumption relaxation when the generalized version is clearly feasible (e.g., `Ring (A i)` instead of `Module R (A i)` for tensor product).
**Don't:** Approve under-generalized statements when stronger results are straightforward.

**Reference (PR 9395):** "Can you relax these assumptions? For instance, you should be able to show that `⨂[R] i, A i` is a Ring when `∀ i, Ring (A i)`."

### Flag Unused Code in PR Review
Reviewers should identify declarations or imports that are no longer used after PR changes.

**Do:** Point out unused imports, variables, or declarations during review.
**Don't:** Let unused code slip through when it is detectable from the diff or local build.

**Reference (PR 9365):** "This `let` should be inside the `match`" and "This is unused."

### Code Structure: Bindings Inside Match Arms
Local bindings that are only used within a match arm should be placed inside that arm.

**Do:** Place `let` bindings inside the `match` arm where they are used.
**Don't:** Lift local bindings out of match arms when they are only referenced within one arm.

**Reference (PR 9365):** structural suggestion to move `let` inside match arm.

## Batch 93 Signals: Re-Queue Only After Latest Green Build

For delegated/queue-driven PRs, merge commands should target the latest post-fix head, not an older successful run.

**Do:** after merge-conflict or repair pushes, wait for green checks on the newest commit before `bors r+`.
**Don't:** issue final merge commands based on stale green runs from previous heads.

**Reference (PR 9309, Vierkantor):** reviewer explicitly asked to wait for successful rebuild before final queue command.

## Batch 94 Signals (PRs 9400-9499)

### Recover Reviewer Context After Accidental Branch Rewrites

When branch history is rewritten mid-review and prior suggestions disappear, the author should explicitly restore reviewer context before asking for another pass.

**Do:** acknowledge the lost context, recover or replay reviewer edits where possible, and avoid repeated force-push churn during active review.
**Don't:** continue normal review flow as if no reviewer work was lost.

**Reference (PR 9408, loefflerd/JADekker):** accidental branch reset destroyed in-progress review edits; discussion focused on restoring the review baseline.

### Time-Critical Infra Patches Need Explicit Follow-Up Ownership

Emergency CI/cache patches can merge quickly, but they should carry explicit follow-up ownership for cleanup or partial revert if regressions appear.

**Do:** merge urgent infrastructure fixes with a tracked follow-up plan and clear owner.
**Don't:** treat emergency queue merges as final if known cleanup remains.

**Reference (PRs 9409 and 9419):** urgent cache-bucket switch followed by partial revert to re-enable Azure cache path.

### Large Refactor PRs Need Motivation and Review Map Early

When posting a deliberately scary multi-file refactor diff, include motivation and review map before final polishing.

**Do:** state why the refactor is being staged now, how commits/modules should be reviewed, and what split/follow-up plan is expected.
**Don't:** open large refactors with minimal context and defer all review guidance until late in the cycle.

**Reference (PR 9411):** reviewers requested motivation/prose and split guidance to make a large deletion/refactor diff reviewable.

### Formula-Heavy Feature PRs Need Source-Provenance Notes

When code includes large generated formulas, reviewers expect provenance notes either in docstrings or nearby comments.

**Do:** state where formulas came from (paper/CAS script) and whether they are directly cited or generated.
**Don't:** leave large symbolic formulas with no provenance trail for future maintainers.

**Reference (PR 9417, riccardobrasca/kbuzzard):** review requested contextual docstring for projective-operation formulas.

## Split Foundational Prerequisites from Feature Payload

Large foundational PRs review faster when low-level prerequisites land first and feature files follow separately.

**Do:** split prerequisite topology/category or infra changes into earlier PRs, then submit focused feature PRs on top.
**Don't:** bundle low-level prep and high-level API additions into a single review-heavy PR when they can be staged.

**Reference (PR 9513, TwoFX):** review feedback explicitly requested splitting low-level topology changes from added feature files.

## Close Blocked Refactors with Explicit Dependency Context

When a PR is blocked by parent dependencies or conflict drift, closure comments should preserve restart context for future reopening.

**Do:** state the parent blocker PR and why the branch is being paused/closed.
**Don't:** silently close large refactors without dependency context.

**Reference (PRs 9514-9515):** authors closed blocked branches with explicit parent/dependency status updates.

## Treat File-Length Linter Hits as Scope Signals

When a file-size linter triggers, reviewers treat that as a cue to plan a structural split, not as a reason to add more exceptions.

**Do:** split oversized modules into coherent follow-up files (or stage a dedicated split PR) and call out the split plan in review.
**Don't:** keep extending one oversized file while only adding linter exceptions.

**Reference (PR 9602):** reviewers repeatedly requested splitting `Perm/Cycle/Basic.lean` after large-file lint feedback.

## Cache and CI Behavior Changes Need Reproducibility Checks

Infrastructure patches that change cache upload/download behavior must show what happens on repeated runs, not only a single green run.

**Do:** include a second-run or `pack!`-path validation note/test when changing cache decision logic.
**Don't:** merge cache-path changes based only on first-run success.

**Reference (PR 9687, digama0):** review focused on reproducibility and second-run behavior for cache upload filtering.

## Refactor PR Descriptions Must Quantify Dependency Wins

Refactors marketed as dependency cleanup need concrete motivation and measurable outcomes in the PR description.

**Do:** state the exact dependency edges removed (or intended to remove) and why the reorganization is worthwhile.
**Don't:** use vague goals like "reduce imports" without dependency-level justification.

**Reference (PR 9606, YaelDillies):** reviewer requested concrete rationale and dependency detail, not only broad refactor intent.

## Batch 97 Signals (PRs 9700-9799)

### Keep Specialized APIs Lightweight Before Cross-Domain Integration

When a specialized function is useful on its own but a full conceptual integration would pull large imports, reviewers prefer merging the lightweight API first and staging the integration in a follow-up file.

**Do:** keep the first PR focused on the lightweight API and explicitly schedule the general-theory bridge in a separate PR/file.
**Don't:** force heavy upstream imports into a broad file just to connect to a more general abstraction immediately.

**Reference (PR 9734, dupuisf):** "it would make the imports of this file *much* heavier ... add the connection in a separate file later."

### Large Mechanical Rename Sweeps Need Scripted Coverage Checks

Repository-wide rename PRs should include automation or explicit grep-style checks for naming variants that human scanning can miss.

**Do:** run scripted checks for declaration and instance-name variants (`inst*`, projection-style names, generated names) before merge.
**Don't:** rely only on manual UI scanning for large token renames.

**Reference (PR 9785, kbuzzard):** reviewer repeatedly noted manual instance-name hunting and suggested automated fixing/checking.

### Dependency-Cleanup PRs Need Explicit Import-Delta Reporting

PRs marketed as import cleanup should state exactly whether imports became weaker, stronger, or unchanged.

**Do:** report concrete before/after import changes in the PR description when moving declarations across files.
**Don't:** merge dependency-cleanup PRs without clarifying what import burden changed.

**Reference (PR 9737, kim-em):** reviewer asked whether imports were actually weaker and requested exact added imports if not.

### CI Script Changes Need Fresh-Environment Validation Plan

When changing installation scripts or environment bootstrap logic, reviewers expect a plan for reproducible testing on a clean machine.

**Do:** add or file a concrete CI check for fresh-environment script execution when touching install/bootstrap scripts.
**Don't:** treat one local run as sufficient evidence for environment-setup scripts.

**Reference (PR 9784, Julian):** review asked for CI that verifies the installer on a fresh Ubuntu system.

## Batch 98 Signals (PRs 9800-9899)

### Keep File-Split and Move PR Histories Commit-Reviewable

When a PR mostly moves declarations across files, reviewers often read it commit-by-commit and need a clean history to track motion versus edits.

**Do:** rebase locally when needed, keep move-only commits isolated, and explicitly note when the PR is best reviewed commit-by-commit.
**Don't:** push tangled history with repeated fixup churn that obscures what was moved.

**Reference (PR 9824, j-loreaux):** reviewer asked for clean history so moves could be reviewed commit-by-commit.

### Re-Run Mechanical Scripts After Rebasing Onto `master`

Script-generated cleanup PRs can go stale quickly after upstream changes.

**Do:** merge/rebase onto latest `master`, rerun the mechanical script, and refresh the generated diff before final review or queue.
**Don't:** request merge with stale script output that no longer reflects the current baseline.

**Reference (PR 9830, urkud):** reviewer explicitly asked to merge `master` and “shake it again” for import cleanup output.

### CI-Only Maintenance Scripts Must Be Labeled as CI-Only

Automation intended only for CI should not look like a normal local developer tool.

**Do:** name/location-tag CI-only maintenance scripts clearly and document that they are CI-operated.
**Don't:** leave CI-only scripts with ambiguous names that suggest humans should run them locally.

**Reference (PR 9857, kim-em):** “Humans shouldn't be running this locally” review feedback on nolint-update automation.

## Batch 99 Signals (PRs 9900-9999)

### Split Performance Refactors into Benchmarkable Phases

When a refactor mixes instance-construction rewrites with notation or structural cleanup, reviewers repeatedly ask for phase splits so each step can be benchmarked independently.

**Do:** split changes into measurable phases (for example \"parents first\", then \"construction-pattern rewrite\") and attach benchmark evidence for each phase.
**Don't:** merge all performance-related rewrites in one bundle when reviewers cannot isolate which change moved the benchmark.

**Reference (PR 9938, mattrobball):** "It would nice to split out the changes into two steps..."

### Keep High-Discussion Notation PRs Merge-Ready with Explicit Resolution Notes

Notation-heavy PRs can accumulate long discussion threads; maintainers expect explicit closure signals before queueing (`maintainer merge`/`bors`) to show unresolved design points were handled.

**Do:** summarize final notation/scope decisions before queue commands on long-review PRs.
**Don't:** move to queue commands on long notation debates without an explicit wrap-up comment.

**Reference (PR 9940, kmill):** "Creating a new notation for a new concept is a difficult first PR ... now in a good enough state to merge."

## Batch 100 Signals (PRs 10000-10099)

### Require Independent Final Approval When Reviewer Wrote Major Patch Content

If a reviewer authored substantial code in review suggestions or direct pushes, final merge approval should come from another maintainer/reviewer.

**Do:** request another reviewer to run final merge approval when the main reviewer says they contributed most of the patch.
**Don't:** treat a self-acknowledged reviewer-authored patch as fully independently reviewed.

**Reference (PR 10000, MichaelStollBayreuth):** "LGTM, but since it is mostly the code I proposed myself, somebody else should have a look."

### Keep PR Summary Aligned with the Actual Final Diff

After review-driven direction changes (split/revert/rebundle), the PR description should be refreshed to match the current patch.

**Do:** update the top PR summary before final queueing when the effective scope changed during review.
**Don't:** leave stale summary text that describes superseded design choices.

**Reference (PR 10004, Ruben-VandeVelde):** "Please update the PR summary to reflect the current state of the changes"

## Batch 101 Signals (PRs 10100-10199)

### New Theory Directions Need Explicit Reviewer/Maintainer Coverage

Large PRs that open new theory areas should confirm technical-review and maintenance ownership before extended review cycles.

**Do:** secure at least one technically competent reviewer (and ideally a future maintainer) early when introducing a new domain.
**Don't:** keep a large new-domain PR in limbo without ownership, then discover at the end that nobody can maintain it.

**Reference (PR 10186, kim-em + kbuzzard):**
> "Currently it seems we can't find a technical reviewer for this one..."
> "Sadly we can find nobody to review or maintain this theory so I think it's best if we close this PR."

### Split Subparts to Match Reviewer Competence

When a PR mixes domain-heavy and domain-light files, reviewers may ask for a split so available reviewers can unblock the parts they can assess.

**Do:** split reviewable subfiles into focused follow-up PRs and request the reviewer who explicitly offered competency there.
**Don't:** keep one monolithic PR when competent reviewers can only evaluate a strict subset.

**Reference (PR 10190, YaelDillies):**
> "Would you mind splitting it to a separate PR and request my review there?"

### Keep `docs/100.yaml` Fully Qualified and Synchronized with Archive Namespaces

Archive PRs that move declarations under namespaces must update `docs/100.yaml` names accordingly and verify CI visibility.

**Do:** use fully qualified declaration names in `docs/100.yaml` after namespace changes and validate with CI.
**Don't:** assume unqualified names or stale yaml entries will resolve through `Archive.lean` imports.

**Reference (PR 10189, YaelDillies + enricozb):**
> "declaration names in the yaml files need to be fully qualified"
> "I wonder if `100.yaml` doesn't have visibility into the files imported by `Archive.lean`?"

## Batch 102 Signals (PRs 10200-10299)

### Publish Cumulative Benchmark Narratives for Linter/Perf PRs

Long-running linter or performance PRs tend to run many benchmark permutations; reviewers need one cumulative summary before merge decisions.

**Do:** post a compact running summary of benchmark hypotheses/results and what each new benchmark run changes in decision confidence.
**Don't:** leave benchmark evidence scattered across many comments with no final synthesis.

**Reference (PR 10235, grunweg):** reviewer thread repeatedly consolidated benchmark hypotheses and outcomes before merge.

### After Failed Bors Runs, Explicitly Reset PR State Before Re-Queue

When a queue run fails and the patch is rebased or renamed, reviewers expect an explicit “fixed + rebased” state reset before re-queueing.

**Do:** post a short state-reset comment (for example “fixed name and rebased”), then re-issue queue commands.
**Don't:** silently push fixups after queue failure and immediately requeue without clarifying what changed.

**Reference (PR 10298, mo271):** explicit “fixed the name and rebased” comment preceded successful re-queue.

### Notation/Precedence PRs Need Docstring + Parsing Notes Before Merge

Notation rollouts that change precedence should ship with explicit parsing guidance in module/operator docs.

**Do:** include precedence rationale and parsing examples in the relevant docstrings/module docs, then request reviewer double-check.
**Don't:** merge notation-precedence changes while leaving docs at old parsing behavior.

**Reference (PR 10297, eric-wieser + kmill):** reviewers requested module doc + `mulVec` docstring precedence notes before queueing.

## Batch 104 Signals (PRs 10400-10499)

### `maintainer merge` Is Final-Review Intent, Not Immediate Queue Lock

`maintainer merge` indicates maintainer intent to perform the final merge step; it does not mean no more review edits are allowed on the PR.

**Do:** continue applying requested fixes after `maintainer merge`, then ask the maintainer to finalize when ready.
**Don't:** treat `maintainer merge` as if the PR has already been sent to bors and cannot be updated.

**Reference (PR 10456, RemyDegenne):**
> "`maintainer merge` asks for a final validation from a maintainer, it does not send the PR to bors right away"

### Intentional Forward-Port Omissions Need `#noalign` Plus Description Rationale

When a forward port deliberately omits a source declaration, the omission must be explicit in code and in the PR narrative.

**Do:** add `#noalign` and explain in the PR description why the aligned declaration is absent.
**Don't:** silently drop source declarations without an in-code marker and merge-note explanation.

**Reference (PR 10458, eric-wieser):**
> "It should either be present, or `noalign` along with an explanation of its absence living in the PR description."

### CI Knob Changes Should Link Design Discussion in Commit Text

Small CI config changes (for example `bors.toml` tuning) still need provenance for why the chosen value is justified.

**Do:** link the relevant Zulip/design discussion in the commit message for CI/config toggles.
**Don't:** merge CI parameter changes with no discussion trail in commit metadata.

**Reference (PR 10499, urkud):**
> "Please link a relevant Zulip discussion in the commit message."

## Batch 105 Signals (PRs 10500-10599)

### Split Orthogonal Style Churn from Semantic Refactors

When a PR changes hierarchy/semantics, orthogonal style normalization should be split out.

**Do:** move broad style rewrites (for example `where` vs `{}` cleanup) into a dedicated PR.
**Don't:** bundle large style churn with hierarchy or class-structure refactors.

**Reference (PR 10560, eric-wieser):**
> "Can you split this `where` vs `{}` cleanup to another PR? ... it seems orthogonal to adjusting the hierarchy."

### Keep Legacy Syntax During Migration If Immediate Removal Breaks Teaching Material

Syntax modernization should include a transition window when current users depend on old syntax.

**Do:** keep old spellings temporarily and provide a migration path (for example a rewrite/code-action hint) before full removal.
**Don't:** force immediate syntax removal when maintainers flag downstream teaching-material breakage.

**Reference (PR 10534, eric-wieser):**
> "I'd rather leave it in for now so as not to break anyone's teaching material. Perhaps we can have it raise a code action that rewrites it to the new style."

## Batch 106 Signals (PRs 10600-10699)

### After Edited/Deleted Status Comments, Post an Explicit Readiness Reset

When review-state comments are edited or deleted (especially after notification emails were already sent), reviewers can get conflicting readiness signals.

**Do:** post an explicit follow-up comment stating the current state (`not ready for review` vs `ready for review`) after status-message churn.
**Don't:** rely on silently deleted/edited comments to communicate readiness transitions.

**Reference (PR 10603, sgouezel/RemyDegenne):**
> "I got an email ... but I can't see your message on github ... can you confirm ..."
> "I wrote that message too fast ... then deleted the message ... The PR is not ready for review."

### Use Exact Queue Command Spelling Expected by Bots

Queue command variants that look equivalent to humans can be ignored by automation.

**Do:** use the exact merge command syntax expected by the bot (for example `maintainer merge`).
**Don't:** use punctuation variants like `maintainer-merge` unless bot docs explicitly confirm support.

**Reference (PR 10698, adomani/kbuzzard):**
> "Maybe maintainer merge with no dash?"

### Justify Why a Large Refactor Cannot Be Split

Reviewers accept large PRs more readily when the author explains concrete coupling constraints.

**Do:** state exactly why replacement pieces must land together (for example old-file dismantling requires all replacement modules in one PR) and identify what can follow later.
**Don't:** ship a large bundled refactor without explicit splitability rationale.

**Reference (PR 10603, RemyDegenne):**
> "if I dismantle the old disintegration file I have to have all the replacements in the PR ..."

## Batch 107 Signals (PRs 10700-10799)

### Avoid No-Op Pushes While a PR Is Already Queued

When a PR is in the bors queue, pushing a no-op merge commit can cancel a healthy run and delay the whole batch.

**Do:** push only after resolving a real merge conflict; if a sibling batch conflict is suspected, explicitly pause/requeue after conflict resolution.
**Don't:** push "just in case" merge commits when merging `master` introduces no conflict.

**Reference (PR 10762, fpvandoorn):**
> "If there is no merge conflict with master, then there is no point pushing (and it might cancel a bors run)."

### Prefer Syntax-Aware Enforcement for "No `#` Commands in Library Files"

Text-only CI checks can misclassify comments/doc code blocks as commands.

**Do:** enforce the policy with parser/linter logic that understands command nodes.
**Don't:** rely on naive grep-like checks that cannot distinguish comments from executable commands.

**Reference (PR 10773, kmill):**
> "These checks mean that `#guard[_msgs]` can't even appear in a code block in a comment, right?"

### Defer Specialized Side Modules to Focused Follow-Up PRs

If a module is only future-useful and not required for the current payload, reviewers prefer splitting it out.

**Do:** keep the current PR limited to immediately used results, then open a dedicated follow-up PR for specialized side material.
**Don't:** widen a feature PR with speculative side modules "for later."

**Reference (PR 10728, riccardobrasca):**
> "Yes, let's defer those, you can even open a separate PR with only those results."

## Batch 108 Signals (PRs 10800-10899)

### Do Not Combine Contradictory Readiness Labels

Review-state labels should encode one clear state at a time.

**Do:** keep labels mutually consistent (for example `WIP` while drafting, `awaiting-review` once review-ready).
**Don't:** leave contradictory combinations such as `WIP` + `awaiting-review` at the same time.

**Reference (PR 10834, loefflerd):**
> "usually the \"WIP\" tag is read as \"ignore this, it isn't ready for other people to look at yet\". So the tags \"awaiting-review\" and \"WIP\" are an odd combination."

### Split Large PRs by Quick-Reviewable Chunks First

When review load is super-linear in PR size, isolate easy components into smaller PRs.

**Do:** split off independent low-risk chunks that can be reviewed and merged quickly before the full feature lands.
**Don't:** keep all independent components bundled when reviewers explicitly request splitting for throughput.

**Reference (PR 10853, grunweg):**
> "Reviewing time is very much super-linear in the PR size, so splitting off easy pieces makes this job easier and usually faster."

## Recover Reviewer Context After Accidental Branch Rewrites

When branch history is rewritten (force-push, reset) during active review, acknowledge lost context and restore review baseline.

**Do:** Explicitly acknowledge lost reviewer edits, restore baseline before requesting another pass
**Don't:** Continue as if no reviewer work was lost

**Reference (PR 9408, loefflerd):**
> "We should restore the review baseline to the commit before the reset."

## Emergency Infra Patches Need Explicit Follow-Up Ownership

Treat urgent queue merges with known cleanup as pending follow-up, not final.

**Do:** Carry explicit follow-up ownership for any cleanup or partial revert
**Don't:** Treat urgent merges as final when known regressions remain possible

**Reference (PRs 9409/9419, digama0):**

## Large Refactor/Deletion PRs Need Motivation and Review Map Upfront

Large PRs without motivation prose block reviewer velocity.

**Do:** Include motivation prose and review map (which files/modules to review first) before final polishing
**Don't:** Open large refactors with minimal context

**Reference (PR 9411, reviewer request for motivation/prose before large deletion/refactor):**

## Large Files Need Style Exception, Compression, or Split

Files exceeding ~1500 lines need either style-exception, compression (group lemmas tightly), or split.

**Do:** Add to style-exceptions, compress related lemmas, or split into follow-up PRs
**Don't:** Leave files >1500 lines with no action

**Reference (PR 9436, alreadydone):**
> "Seems we need to add Jacobian.lean to style-exceptions (or compress it, or split it up)."

## Push Back on `private` Lemmas

Reviewers question `private` on lemmas that might be needed downstream.

**Do:** Have a concrete reason to believe a lemma will never be needed externally
**Don't:** Make lemmas private without strong justification

**Reference (PR 9433, kbuzzard):**
> "Why is this private? You're guaranteeing that nobody else will ever need this?"

## DRY Across Coordinate Files When Introducing Shorthand Notations

When introducing a shorthand for a complex expression, use it consistently across `dblX`, `dblY`, etc.

**Do:** Use shorthand uniformly across all related functions
**Don't:** Introduce shorthand in one place but not in similar functions

**Reference (PR 9435, alreadydone):**
> "Since you are now introducing a shorthand for it, maybe use it there as well?"

## Missing Conditions in Docstrings Should Be Added

When a docstring is missing a necessary condition, add it.

**Do:** `docstring: ... requires P x * Q z ^ 2 = Q x * P z ^ 2`
**Don't:** Leave required conditions unstated

**Reference (PR 9435, alreadydone):**
> "You are missing the condition `P x * Q z ^ 2 = Q x * P z ^ 2` in the docstring."

## Lint-Style Bot = Legitimate Style Authority

The `lint-style` bot (reviewdog) filings are treated as authoritative style corrections that must be addressed before merging, not just automated noise.

**Reference (PR 9550):**
> `lint-style` bot suggestions for `dsimp; simp` → `simp only [...]` rewrites and `reassoc_of%` are treated as real reviewer requirements.

## Maintainer Self-Merge via `bors d+` Delegation

Delegated maintainer merges use `bors d+` (delegated approval), not the maintainer's own `bors r+`.

**Reference (PR 9550, 9551):**

## Co-Authored "Whoops" Commits = Pair-Programming Style

Maintainers directly edit contributor PRs for minor fixes via co-authored "whoops" commits rather than leaving review comments.

**Reference (PR 9551):**
> jcommelin co-authored multiple "whoops" cleanup commits on contributor PRs

## Unrelated Lemmas in PR: Mention in Commit Message

Reviewers accept scope creep if the unrelated additions are mentioned in the commit message.

**Reference (PR 9534):**
> "It's okay now that you mentioned it in PR commit message."

## "File Getting Huge, Split in Another PR"

When a `Basic.lean` file exceeds reasonable length, treat it as a module-splitting signal — defer cleanup to a follow-up PR rather than blocking feature PRs.

**Reference (PR 9613, riccardobrasca):**
> "The file `FractionalIdeal.Basic` is getting huge, we should split it... but in another PR, thanks!"

## Keep Reusable Subproofs When Justified

When authoring bijectivity proofs, keeping explicit `injective`/`surjective` sublemmas is justified if they'll be used in future proofs, even if reviewer suggests inlining.

**Reference (PR 9618, jjaassoonn):**
> "I think I will keep them, I remembered using them in future proofs"

## Proof Golf Required Before Adding Lemmas

Before adding new lemmas, golf the proof first — reviewers expect proof-level quality before new API is added.

**Reference (PR 9613, riccardobrasca):**
> Explicit lemma extraction and golfing to <100 lines before accepting new API

## Generalize to Weakest Assumptions Before Merging

Proactively generalize theorem families to weakest assumptions when reviewers confirm viability.

**Reference (PR 9613, 9624, alreadydone):**
> "Why not generalize this to `hf : Inducing f`?"

## Rename with Deprecation over Silent Rename

When renaming, use `@[deprecated] alias oldName := newName` rather than silently breaking downstream code.

**Reference (PR 9605, urkud):**
> "Please also add `#align` for the deprecated lemma"

## `aesop_cat` Automation as PR Deliverable

When asked whether `aesop_cat` can handle proofs, adding or improving `aesop_cat` rules is an acceptable PR deliverable.

**Reference (PRs 9629, 9631, jcommelin):**
> "Can we teach `aesop_cat` to take care of these proofs?"

## Theorem Strengthening Obligation

Reviewers won't let weaker theorems merge when stronger forms are provable — author has obligation to strengthen before merge.

**Reference (PR 9697, alreadydone):**

## Commit Message Must Reflect All Changes

Commit messages should list all significant changes in the PR, not just the main feature.

**Reference (PR 9718, eric-wieser):**
> "Please mention this in the commit message"

## Remove Unnecessary `noncomputable` Markers

Unnecessary `noncomputable` markers should be removed.

**Reference (PR 9718, eric-wieser):**

## No Code-Style Changes in Doc-Only PRs

Doc PRs should not contain code-style changes like `set_option autoImplicit` — keep them separate.

**Reference (PR 9766, j-loreaux):**
> "please remove the `autoImplicit` commit so that these PRs can just be handled separately"

## Orthogonal Changes Must Be Separate PRs

Mixed orthogonal changes must be split into separate PRs.

**Reference (PR 9734, YaelDillies):**
> "Please open a separate PR for these changes"

## No Lemmas "Just in Case"; Wait for Downstream Demand

Don't add lemmas speculatively — wait for actual downstream use before adding.

**Reference (PR 9734, YaelDillies):**
> "I indeed doubt anyone will use it. Let's not have this lemma until someone needs it"

## Stale Linter Comments Must Be Paired with Actual Attributes

Comments about lower instance priority must be paired with explicit `priority` attribute.

**Reference (PR 9746):**
> "There is `-- see Note [lower instance priority]` here, but no priority is set for the instance?"

## Demonstrate Dot-Notation Utility Before Keeping Specialized Lemmas

Specialized lemmas should demonstrate dot-notation utility before being kept in the API.

**Reference (PR 9747):**
> "Is it useful for dot notation?" — if not, remove the specialized lemma

## Coordinated PR Conflict Hygiene

When multiple related PRs have merge conflicts, explicit comments about resolution before requeue.

**Reference (PR 9777/9778/9779):**

## `[@deprecated]` Alias Mandatory on Renames

When renaming theorems, always add `[@deprecated]` alias for the old name.

**Reference (PR 9800, YaelDillies):**
> "Could you please add the `[@deprecated]` attribute?"

## Author Resolves Conflicts Proactively

Maintainers expect author to merge master and fix errors before approval — not the maintainer's job.

**Reference (PRs 9843/9846/9848, grunweg+sgouezel):**
> "merge master and fix the errors"

## CI Ship-and-Fix Pragmatism

"Getting CI right is very hard: I would recommend merging and fixing issues along the way."

**Reference (PR 9857, adomani):**

## Machine-Generated Refactors Need ≥2 Maintainer Sign-off

Large scripted changes (shake/noshake) require at least two maintainers to explicitly agree before merging.

**Reference (PR 9825):**

## Fewer Imports Preferable to More

Accept explicit type annotations over adding transitive imports.

**Reference (PR 9825):**

## Dependency Ordering Awareness

When splitting PRs, be aware of merge order across related PRs — coordinate which PR should merge first.

**Reference (PR 9854, riccardobrasca):**
> "should we wait to merge the other PR before splitting?"

## Meta-Doc: Describe File Splits in PR Body

When splitting files, describe the split rationale in the PR description so reviewers understand the organization.

**Reference (PR 9854, riccardobrasca):**

## Import Ordering Follows Mathlib.lean

Imports for newly added files should follow the same order as in `Mathlib.lean`.

**Reference (PR 9825):**

## Theorem Over `lemma` for Top-Level Declarations

Prefer `theorem` over `lemma` for declarations visible at the top level of a theory file.

**Reference (PR 9814):**

## Linter Root-Cause Diagnosis

Fix the upstream `simp` attribute causing linter issues, not per-lemma suppressions.

**Reference (PR 9994, ocfnash):**
> "The linter is flagging this because of the `simp` attribute on `Ideal.submodule_span_eq`"

## Instance Removal Preference over Retention

Prefer removing unnecessary instances over keeping them.

**Reference (PR 9990, dagurtomas):**

## `@[deprecated]` Is Mandatory on All Renames

`@[deprecated]` is not optional — it must be added on all renames to detect downstream uses of old names.

**Reference (PRs 10076, 10077, j-loreaux):**
> "The deprecated theorems don't have the `@[deprecated]` attribute, which makes them essentially useless for detecting uses of the old name in downstream code"

## `suggestions from review` as Commit Message

Common commit message for incorporating reviewer suggestions.

**Reference (PR 10080):**

## `proof_wanted` for Unproven Theorems

Use `proof_wanted` instead of `sorry` for theorems that should be proven but aren't yet.

**Reference (PR 10026):**

## Coordinate with Dependent/Overlapping PRs

**Reference (PR 10140, 10141):**

## Run `lake exe shake --fix` Before Merging Lie Algebra PRs

**Reference (PR 10158):**

## Don't Merge Before CI Finishes

**Reference (PR 10147):**

## Bench Verification for Instance-Removal PRs

Even small instance removals warrant `!bench` checks.

**Reference (PR 10116, kbuzzard):**

## Leave TODO When Dot-Notation Refactor Is Deferred

When a suggested improvement is declined, leave an explicit TODO.

**Reference (PR 10135, YaelDillies):**

## `CoeHead` Migration: Dedicated Follow-Up PR

Type-abstraction migrations should be split into dedicated PRs rather than mixed with local refactors.

**Reference (PR 10238):**

## PRs Doing Too Many Things → Split

**Reference (PR 10256):**

## Title/Commit Must Reflect Removals

**Reference (PR 10256):**

## Defer Naming Decisions to Mathlib-Wide Consensus

When a naming question affects multiple files, defer rather than making unilateral choices.

**Reference (PR 10214, YaelDillies):**

## Reviewers Proactively Flag Outdated Doc Comments

**Reference (PR 10218, Ruben-VandeVelde):**

## Deprecation over Deletion

Prefer deprecating old names over deleting them.

**Reference (PR 10280, sgouezel):**

## `bors r-` for Explicit Review Hold

Maintainers use `bors r-` to explicitly hold review time on large structural PRs.

**Reference (PR 10329, kmill):**

## Silent Approval by Silent Merge

Reviewers sometimes do thorough review without commenting and silently merge.

**Reference (PR 10312, kmill):**

## Avoid Heavy Tactics for Trivial Goals

**Reference (PR 10377, loefflerd):**

## No Sorry in Merged PRs

**Reference (PR 10379, eric-wieser):**

## Generalize Lemmas to Be Independently Useful

When golfing or refactoring, generalize lemmas so they're independently useful.

**Reference (PR 10377, loefflerd):**

## Split Large PRs

Large PRs should be split into smaller pieces.

**Reference (PR 10377, loefflerd):**

## Import Cycle Prevention with `assert_not_exists`

Use `assert_not_exists Field` pattern to prevent import cycles.

**Reference (PR 10392):**

## Prefer Tiny New Files Over Changing Imports in Basic Files

**Reference (PR 10390, dagurtomas):**
> "I prefer creating tiny new files rather than modifying import chains in basic files"

## `Trans` Instance for Custom Relations

Add `Trans` instance for custom relations to enable `trans` syntax.

**Reference (PR 10494):**

## "When in Doubt, Create a New File"

Heuristic for file organization: when declarations are too general for their current location, create a new file.

**Reference (PR 10419, jcommelin):**
> "When in doubt, create a new file"

## Prefer Structured Variables over Ad-hoc Names

Prefer structured variables like `c₁ : Cofan f₁` over `X₁`, `g₁` etc.

**Reference (PR 10419, joelriou):**

## `open scoped Classical` Only Around Definitions Needing It

Never open `Classical` globally; scope it narrowly around definitions that need it in their statement.

**Reference (PR 10436, sgouezer):**
> "you should never do this globally: only do `open scoped Classical in` before definitions or lemmas that need it in the statement"
