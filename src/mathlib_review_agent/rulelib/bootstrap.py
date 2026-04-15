"""Bootstrap helpers for the Mathlib rule database."""

from __future__ import annotations

import argparse
import json
import shutil
import sqlite3
from pathlib import Path

from .manifests import (
    ACTION_INTENTS,
    CLASSIFICATION_AXES,
    DOMAIN_SCOPES,
    EXECUTION_CLASSES,
    OBJECT_KINDS,
    PACK_TEMPLATES,
    REVIEW_ANGLES,
    SCHEMA_VERSION,
    SOURCE_DOCUMENTS,
    SOURCE_LAYERS,
    TARGET_SCOPES,
)


SCHEMA_SQL = """
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS schema_meta (
    key TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS classification_axes (
    axis_key TEXT PRIMARY KEY,
    display_name TEXT NOT NULL,
    description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS review_angles (
    angle_key TEXT PRIMARY KEY,
    display_name TEXT NOT NULL,
    order_index INTEGER NOT NULL UNIQUE,
    summary TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS object_kinds (
    value_key TEXT PRIMARY KEY,
    display_name TEXT NOT NULL,
    description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS source_layers (
    value_key TEXT PRIMARY KEY,
    display_name TEXT NOT NULL,
    description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS action_intents (
    value_key TEXT PRIMARY KEY,
    display_name TEXT NOT NULL,
    description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS target_scopes (
    value_key TEXT PRIMARY KEY,
    display_name TEXT NOT NULL,
    description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS domain_scopes (
    value_key TEXT PRIMARY KEY,
    display_name TEXT NOT NULL,
    description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS execution_classes (
    value_key TEXT PRIMARY KEY,
    display_name TEXT NOT NULL,
    description TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS source_documents (
    source_key TEXT PRIMARY KEY,
    display_name TEXT NOT NULL,
    source_layer TEXT NOT NULL REFERENCES source_layers(value_key),
    object_kind TEXT NOT NULL REFERENCES object_kinds(value_key),
    path TEXT NOT NULL,
    notes TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS source_atoms (
    atom_id TEXT PRIMARY KEY,
    source_key TEXT NOT NULL REFERENCES source_documents(source_key),
    object_kind TEXT NOT NULL REFERENCES object_kinds(value_key),
    primary_review_angle TEXT REFERENCES review_angles(angle_key),
    action_intent TEXT REFERENCES action_intents(value_key),
    target_scope TEXT REFERENCES target_scopes(value_key),
    primary_domain_scope TEXT REFERENCES domain_scopes(value_key),
    source_path TEXT NOT NULL,
    start_line INTEGER,
    end_line INTEGER,
    title TEXT,
    raw_text TEXT NOT NULL,
    metadata_json TEXT NOT NULL DEFAULT '{}',
    status TEXT NOT NULL DEFAULT 'active'
);

CREATE TABLE IF NOT EXISTS merge_clusters (
    cluster_id TEXT PRIMARY KEY,
    object_kind TEXT NOT NULL REFERENCES object_kinds(value_key),
    primary_review_angle TEXT REFERENCES review_angles(angle_key),
    title TEXT NOT NULL,
    summary TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT 'open'
);

CREATE TABLE IF NOT EXISTS cluster_members (
    cluster_id TEXT NOT NULL REFERENCES merge_clusters(cluster_id) ON DELETE CASCADE,
    atom_id TEXT NOT NULL REFERENCES source_atoms(atom_id) ON DELETE CASCADE,
    relation_type TEXT NOT NULL,
    relation_note TEXT NOT NULL DEFAULT '',
    PRIMARY KEY (cluster_id, atom_id)
);

CREATE TABLE IF NOT EXISTS canonical_rules (
    rule_id TEXT PRIMARY KEY,
    cluster_id TEXT REFERENCES merge_clusters(cluster_id) ON DELETE SET NULL,
    title TEXT NOT NULL,
    canonical_statement TEXT NOT NULL,
    object_kind TEXT NOT NULL REFERENCES object_kinds(value_key),
    primary_review_angle TEXT NOT NULL REFERENCES review_angles(angle_key),
    primary_source_layer TEXT NOT NULL REFERENCES source_layers(value_key),
    action_intent TEXT NOT NULL REFERENCES action_intents(value_key),
    target_scope TEXT NOT NULL REFERENCES target_scopes(value_key),
    primary_domain_scope TEXT NOT NULL REFERENCES domain_scopes(value_key),
    execution_class TEXT NOT NULL REFERENCES execution_classes(value_key),
    confidence_class TEXT NOT NULL,
    severity_default TEXT NOT NULL,
    official_basis INTEGER NOT NULL DEFAULT 0,
    trigger_signals_json TEXT NOT NULL DEFAULT '[]',
    exceptions_json TEXT NOT NULL DEFAULT '[]',
    metadata_json TEXT NOT NULL DEFAULT '{}',
    status TEXT NOT NULL DEFAULT 'draft'
);

CREATE TABLE IF NOT EXISTS canonical_rule_secondary_angles (
    rule_id TEXT NOT NULL REFERENCES canonical_rules(rule_id) ON DELETE CASCADE,
    angle_key TEXT NOT NULL REFERENCES review_angles(angle_key),
    PRIMARY KEY (rule_id, angle_key)
);

CREATE TABLE IF NOT EXISTS canonical_rule_variants (
    rule_id TEXT NOT NULL REFERENCES canonical_rules(rule_id) ON DELETE CASCADE,
    atom_id TEXT NOT NULL REFERENCES source_atoms(atom_id) ON DELETE CASCADE,
    citation_priority INTEGER NOT NULL DEFAULT 100,
    PRIMARY KEY (rule_id, atom_id)
);

CREATE TABLE IF NOT EXISTS rule_conflicts (
    rule_id TEXT NOT NULL REFERENCES canonical_rules(rule_id) ON DELETE CASCADE,
    conflicts_with_rule_id TEXT NOT NULL REFERENCES canonical_rules(rule_id) ON DELETE CASCADE,
    conflict_kind TEXT NOT NULL,
    note TEXT NOT NULL DEFAULT '',
    PRIMARY KEY (rule_id, conflicts_with_rule_id)
);

CREATE TABLE IF NOT EXISTS runtime_pack_templates (
    pack_key TEXT PRIMARY KEY,
    consumer TEXT NOT NULL,
    display_name TEXT NOT NULL,
    description TEXT NOT NULL,
    slots_json TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS runtime_packs (
    pack_id TEXT PRIMARY KEY,
    template_key TEXT REFERENCES runtime_pack_templates(pack_key),
    consumer TEXT NOT NULL,
    display_name TEXT NOT NULL,
    description TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'draft'
);

CREATE TABLE IF NOT EXISTS runtime_pack_slots (
    pack_id TEXT NOT NULL REFERENCES runtime_packs(pack_id) ON DELETE CASCADE,
    slot_key TEXT NOT NULL,
    display_name TEXT NOT NULL,
    slot_order INTEGER NOT NULL,
    angle_keys_json TEXT NOT NULL,
    PRIMARY KEY (pack_id, slot_key)
);

CREATE TABLE IF NOT EXISTS runtime_pack_rules (
    pack_id TEXT NOT NULL REFERENCES runtime_packs(pack_id) ON DELETE CASCADE,
    rule_id TEXT NOT NULL REFERENCES canonical_rules(rule_id) ON DELETE CASCADE,
    sort_order INTEGER NOT NULL DEFAULT 1000,
    enabled INTEGER NOT NULL DEFAULT 1,
    PRIMARY KEY (pack_id, rule_id)
);

CREATE INDEX IF NOT EXISTS idx_source_atoms_source_key ON source_atoms(source_key);
CREATE INDEX IF NOT EXISTS idx_source_atoms_review_angle ON source_atoms(primary_review_angle);
CREATE INDEX IF NOT EXISTS idx_merge_clusters_review_angle ON merge_clusters(primary_review_angle);
CREATE INDEX IF NOT EXISTS idx_canonical_rules_review_angle ON canonical_rules(primary_review_angle);
CREATE INDEX IF NOT EXISTS idx_canonical_rules_execution_class ON canonical_rules(execution_class);
"""


def _repo_rulelib_root(repo_root: Path) -> Path:
    return repo_root / "rulelib"


def _default_db_path(repo_root: Path) -> Path:
    return _repo_rulelib_root(repo_root) / "mathlib_rulelib.sqlite3"


def _wipe_rulelib_generated_outputs(rulelib_root: Path) -> None:
    for directory in [
        rulelib_root / "10_sources" / "raw",
        rulelib_root / "10_sources" / "atom_index",
        rulelib_root / "20_clusters",
        rulelib_root / "30_canonical",
        rulelib_root / "40_runtime",
        rulelib_root / "50_audit",
    ]:
        if directory.exists():
            shutil.rmtree(directory)


def _ensure_directory_layout(rulelib_root: Path) -> None:
    directories = [
        rulelib_root / "00_registry",
        rulelib_root / "10_sources" / "raw" / "official",
        rulelib_root / "10_sources" / "raw" / "official_supplement",
        rulelib_root / "10_sources" / "raw" / "mined",
        rulelib_root / "10_sources" / "raw" / "curated",
        rulelib_root / "10_sources" / "raw" / "workflow",
        rulelib_root / "10_sources" / "raw" / "policy",
        rulelib_root / "10_sources" / "atom_index",
        rulelib_root / "20_clusters",
        rulelib_root / "30_canonical",
        rulelib_root / "40_runtime" / "reviewer" / "scalpels",
        rulelib_root / "40_runtime" / "reviewer" / "support",
        rulelib_root / "40_runtime" / "reviewer" / "policy",
        rulelib_root / "40_runtime" / "modifier" / "safe",
        rulelib_root / "40_runtime" / "modifier" / "guarded",
        rulelib_root / "40_runtime" / "modifier" / "manual_only",
        rulelib_root / "50_audit",
    ]
    for directory in directories:
        directory.mkdir(parents=True, exist_ok=True)


def _upsert_rows(
    conn: sqlite3.Connection,
    table: str,
    rows: list[dict[str, object]],
    key_fields: list[str],
) -> None:
    if not rows:
        return

    columns = list(rows[0].keys())
    placeholders = ", ".join(f":{column}" for column in columns)
    update_columns = [column for column in columns if column not in key_fields]
    update_clause = ", ".join(f"{column}=excluded.{column}" for column in update_columns)
    sql = (
        f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({placeholders}) "
        f"ON CONFLICT ({', '.join(key_fields)}) DO UPDATE SET {update_clause}"
    )
    conn.executemany(sql, rows)


def _seed_database(conn: sqlite3.Connection) -> None:
    _upsert_rows(conn, "classification_axes", CLASSIFICATION_AXES, ["axis_key"])
    _upsert_rows(conn, "review_angles", REVIEW_ANGLES, ["angle_key"])
    _upsert_rows(conn, "object_kinds", OBJECT_KINDS, ["value_key"])
    _upsert_rows(conn, "source_layers", SOURCE_LAYERS, ["value_key"])
    _upsert_rows(conn, "action_intents", ACTION_INTENTS, ["value_key"])
    _upsert_rows(conn, "target_scopes", TARGET_SCOPES, ["value_key"])
    _upsert_rows(conn, "domain_scopes", DOMAIN_SCOPES, ["value_key"])
    _upsert_rows(conn, "execution_classes", EXECUTION_CLASSES, ["value_key"])
    _upsert_rows(conn, "source_documents", SOURCE_DOCUMENTS, ["source_key"])
    pack_rows = [
        {
            "pack_key": row["pack_key"],
            "consumer": row["consumer"],
            "display_name": row["display_name"],
            "description": row["description"],
            "slots_json": json.dumps(row["slots"], ensure_ascii=True),
        }
        for row in PACK_TEMPLATES
    ]
    _upsert_rows(conn, "runtime_pack_templates", pack_rows, ["pack_key"])
    _upsert_rows(
        conn,
        "schema_meta",
        [{"key": "schema_version", "value": SCHEMA_VERSION}],
        ["key"],
    )


def _write_json(path: Path, payload: object) -> None:
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


def _export_registry_files(rulelib_root: Path, db_path: Path) -> None:
    registry_root = rulelib_root / "00_registry"
    _write_json(registry_root / "source_manifest.json", SOURCE_DOCUMENTS)
    _write_json(registry_root / "review_angle_manifest.json", REVIEW_ANGLES)
    _write_json(
        registry_root / "classification_axes.json",
        {
            "axes": CLASSIFICATION_AXES,
            "values": {
                "object_kind": OBJECT_KINDS,
                "source_layer": SOURCE_LAYERS,
                "action_intent": ACTION_INTENTS,
                "target_scope": TARGET_SCOPES,
                "domain_scope": DOMAIN_SCOPES,
                "execution_class": EXECUTION_CLASSES,
            },
        },
    )
    _write_json(registry_root / "runtime_pack_templates.json", PACK_TEMPLATES)
    _write_json(
        registry_root / "bootstrap_state.json",
        {
            "schema_version": SCHEMA_VERSION,
            "database_path": str(db_path),
            "source_count": len(SOURCE_DOCUMENTS),
            "review_angle_count": len(REVIEW_ANGLES),
            "pack_template_count": len(PACK_TEMPLATES),
        },
    )


def bootstrap_rulelib(repo_root: Path, db_path: Path | None = None) -> Path:
    return bootstrap_rulelib_with_options(repo_root=repo_root, db_path=db_path, reset=False)


def bootstrap_rulelib_with_options(
    repo_root: Path,
    db_path: Path | None = None,
    *,
    reset: bool,
) -> Path:
    repo_root = repo_root.resolve()
    rulelib_root = _repo_rulelib_root(repo_root)

    db_path = (db_path or _default_db_path(repo_root)).resolve()
    if reset:
        if db_path.exists():
            db_path.unlink()
        if rulelib_root.exists():
            _wipe_rulelib_generated_outputs(rulelib_root)
    _ensure_directory_layout(rulelib_root)
    conn = sqlite3.connect(db_path)
    try:
        conn.executescript(SCHEMA_SQL)
        _seed_database(conn)
        conn.commit()
    finally:
        conn.close()

    _export_registry_files(rulelib_root, db_path)
    return db_path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Bootstrap the Mathlib rule library database.")
    parser.add_argument(
        "--repo-root",
        type=Path,
        required=True,
        help="Repository root where the rulelib directory should be created.",
    )
    parser.add_argument(
        "--db-path",
        type=Path,
        default=None,
        help="Optional SQLite database path. Defaults to <repo-root>/rulelib/mathlib_rulelib.sqlite3.",
    )
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Delete and recreate generated outputs and database before bootstrapping.",
    )
    args = parser.parse_args(argv)

    db_path = bootstrap_rulelib_with_options(
        repo_root=args.repo_root,
        db_path=args.db_path,
        reset=args.reset,
    )
    print(f"Bootstrapped rule library database at {db_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
