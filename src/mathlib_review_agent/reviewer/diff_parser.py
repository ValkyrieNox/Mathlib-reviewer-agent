"""Unified diff parsing for reviewer cases."""

from __future__ import annotations

import re

from .models import DeclarationChange, DiffFile, DiffHunk, DiffLine


HUNK_RE = re.compile(r"^@@ -(?P<old_start>\d+)(?:,(?P<old_count>\d+))? \+(?P<new_start>\d+)(?:,(?P<new_count>\d+))? @@(?P<tail>.*)$")
DECLARATION_RE = re.compile(
    r"^(?:@\[[^\]]+\]\s*)*(?:(?:protected|private|nonrec|unsafe|scoped|local|noncomputable)\s+)*(?P<kind>theorem|lemma|def|abbrev|instance|class|structure|inductive)\s+(?P<name>[A-Za-z0-9_'.]+)"
)


def _strip_path_prefix(path: str) -> str:
    if path.startswith("a/") or path.startswith("b/"):
        return path[2:]
    return path


def parse_unified_diff(diff_text: str) -> list[DiffFile]:
    """Parse a unified diff into structured file and hunk objects."""
    files: list[DiffFile] = []
    current_file: DiffFile | None = None
    current_hunk: DiffHunk | None = None
    old_lineno: int | None = None
    new_lineno: int | None = None

    def flush_hunk() -> None:
        nonlocal current_hunk, current_file
        if current_file is not None and current_hunk is not None:
            current_file.hunks.append(current_hunk)
        current_hunk = None

    def flush_file() -> None:
        nonlocal current_file
        flush_hunk()
        if current_file is not None:
            files.append(current_file)
        current_file = None

    for raw_line in diff_text.splitlines():
        if raw_line.startswith("diff --git "):
            flush_file()
            parts = raw_line.split()
            current_file = DiffFile(
                old_path=_strip_path_prefix(parts[2]),
                new_path=_strip_path_prefix(parts[3]),
            )
            old_lineno = None
            new_lineno = None
            continue

        if current_file is None:
            continue

        if raw_line.startswith("--- "):
            current_file.old_path = _strip_path_prefix(raw_line[4:])
            current_file.is_new_file = raw_line[4:] == "/dev/null"
            continue

        if raw_line.startswith("+++ "):
            current_file.new_path = _strip_path_prefix(raw_line[4:])
            current_file.is_deleted_file = raw_line[4:] == "/dev/null"
            continue

        hunk_match = HUNK_RE.match(raw_line)
        if hunk_match:
            flush_hunk()
            old_start = int(hunk_match.group("old_start"))
            new_start = int(hunk_match.group("new_start"))
            old_count = int(hunk_match.group("old_count") or "1")
            new_count = int(hunk_match.group("new_count") or "1")
            current_hunk = DiffHunk(
                header=raw_line,
                old_start=old_start,
                old_count=old_count,
                new_start=new_start,
                new_count=new_count,
            )
            old_lineno = old_start
            new_lineno = new_start
            continue

        if current_hunk is None:
            continue

        if raw_line.startswith("\\ No newline at end of file"):
            continue

        kind = "ctx"
        text = raw_line
        line_old = old_lineno
        line_new = new_lineno
        if raw_line.startswith("+"):
            kind = "add"
            text = raw_line[1:]
            line_old = None
            current_file.additions += 1
            new_lineno = (new_lineno or 0) + 1
        elif raw_line.startswith("-"):
            kind = "del"
            text = raw_line[1:]
            line_new = None
            current_file.deletions += 1
            old_lineno = (old_lineno or 0) + 1
        else:
            if raw_line.startswith(" "):
                text = raw_line[1:]
            old_lineno = (old_lineno or 0) + 1
            new_lineno = (new_lineno or 0) + 1

        current_hunk.lines.append(
            DiffLine(
                kind=kind,
                text=text,
                old_lineno=line_old,
                new_lineno=line_new,
            )
        )

    flush_file()
    return files


def detect_added_declarations(diff_files: list[DiffFile]) -> list[DeclarationChange]:
    """Find added declaration headers in changed Lean files."""
    changes: list[DeclarationChange] = []
    for diff_file in diff_files:
        if not diff_file.is_lean_file:
            continue
        for line in diff_file.all_added_lines():
            stripped = line.text.strip()
            match = DECLARATION_RE.match(stripped)
            if not match:
                continue
            kind = match.group("kind")
            name = match.group("name")
            signature_hint = stripped.split(":=", 1)[0].split(" where", 1)[0]
            changes.append(
                DeclarationChange(
                    kind=kind,
                    name=name,
                    file_path=diff_file.path,
                    line=line.new_lineno,
                    header=stripped,
                    signature_hint=signature_hint,
                )
            )
    return changes
