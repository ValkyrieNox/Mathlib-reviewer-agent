# Rule Lib Workspace

This directory contains the working artifacts for the Mathlib review rule library.

## Intended layers

- `00_registry/`
  Frozen manifests for source documents, review angles, classification axes, and runtime pack templates.
- `10_sources/`
  Raw source mirrors and source-atom indexing.
- `20_clusters/`
  Merge clusters, relation metadata, and conflict graphs.
- `30_canonical/`
  Canonical review/support/policy rule layers.
- `40_runtime/`
  Runtime delivery packs for reviewer and modifier downstream tasks.
- `50_audit/`
  Provenance, unresolved items, and audit traces.

The SQLite database file `mathlib_rulelib.sqlite3` is created by the bootstrap script.
