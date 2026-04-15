#!/usr/bin/env python3
"""Client for the remote Mathlib reviewer service."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import requests


def _default_output_dir(label: str) -> Path:
    return Path.cwd() / "reviewer_outputs" / label


def _location(finding: dict[str, Any]) -> str:
    file_path = str(finding.get("file") or "unknown")
    line_hint = finding.get("line_hint")
    if isinstance(line_hint, int):
        return f"{file_path}:{line_hint}"
    return file_path


def _render_comment_markdown(payload: dict[str, Any]) -> str:
    summary = payload.get("summary", {})
    findings = payload.get("findings", [])
    lines = [
        "# Reviewer Comments",
        "",
        f"Input kind: `{payload.get('input_kind', 'unknown')}`",
        f"Deep review mode: `{summary.get('deep_review_mode', 'unknown')}`",
        f"Findings: {summary.get('finding_count', len(findings))}",
        "",
    ]
    if not findings:
        lines.append("No findings were emitted.")
        return "\n".join(lines) + "\n"

    for index, finding in enumerate(findings, start=1):
        lines.append(f"{index}. {finding.get('title', 'Untitled finding')}")
        lines.append(f"   location: `{_location(finding)}`")
        lines.append(
            f"   slot: `{finding.get('slot_key', 'unknown')}` | "
            f"severity: `{finding.get('severity', 'unknown')}` | "
            f"confidence: `{finding.get('confidence', 'unknown')}`"
        )
        lines.append(f"   rationale: {finding.get('rationale', '')}")
        lines.append(f"   suggested action: {finding.get('suggested_action', '')}")
    return "\n".join(lines) + "\n"


def _render_summary_markdown(payload: dict[str, Any]) -> str:
    case = payload.get("case", {})
    summary = payload.get("summary", {})
    lines = [
        "# Reviewer Result",
        "",
        f"PR / Case ID: {case.get('pr_id', 'unknown')}",
        f"Title: {case.get('title', '')}",
        f"Input kind: `{payload.get('input_kind', 'unknown')}`",
        f"Deep review mode: `{summary.get('deep_review_mode', 'unknown')}`",
        f"Routing count: {summary.get('routing_count', 0)}",
        f"Candidate count: {summary.get('candidate_count', 0)}",
        f"Finding count: {summary.get('finding_count', 0)}",
        "",
        "## Findings",
    ]
    findings = payload.get("findings", [])
    if not findings:
        lines.append("No findings.")
    else:
        for index, finding in enumerate(findings, start=1):
            lines.append(
                f"{index}. [{finding.get('severity','unknown')}/{finding.get('confidence','unknown')}] "
                f"{finding.get('title','Untitled finding')}"
            )
            lines.append(f"   location: `{_location(finding)}`")
            lines.append(f"   slot: `{finding.get('slot_key', 'unknown')}`")
            lines.append(f"   rationale: {finding.get('rationale', '')}")
            lines.append(f"   suggested action: {finding.get('suggested_action', '')}")
    return "\n".join(lines) + "\n"


def _write_bundle(output_dir: Path, payload: dict[str, Any]) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "review.json").write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (output_dir / "review.md").write_text(
        _render_summary_markdown(payload),
        encoding="utf-8",
    )
    (output_dir / "comment.md").write_text(
        _render_comment_markdown(payload),
        encoding="utf-8",
    )


def _post_json(url: str, payload: dict[str, Any]) -> dict[str, Any]:
    response = requests.post(url, json=payload, timeout=300)
    response.raise_for_status()
    return response.json()


def _post_multipart(
    url: str,
    *,
    files: dict[str, tuple[str, bytes, str]],
    data: dict[str, str],
) -> dict[str, Any]:
    response = requests.post(url, files=files, data=data, timeout=300)
    response.raise_for_status()
    return response.json()


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--service-url", required=True, help="Base URL of the reviewer service, for example http://host:8000")
    subparsers = parser.add_subparsers(dest="command", required=True)

    review_code = subparsers.add_parser("review-code", help="Submit a raw Lean code snippet.")
    review_code.add_argument("--code", required=True)
    review_code.add_argument("--file-path", default="InlineReview.lean")
    review_code.add_argument("--title", default="Inline Lean code review")
    review_code.add_argument("--body", default="")
    review_code.add_argument("--deep-review-mode", choices=["heuristic", "hybrid", "llm"], default="heuristic")
    review_code.add_argument("--output-dir", type=Path)

    review_file = subparsers.add_parser("review-file", help="Upload a local .lean file.")
    review_file.add_argument("--code-file", type=Path, required=True)
    review_file.add_argument("--file-path")
    review_file.add_argument("--title", default="Lean file review")
    review_file.add_argument("--body", default="")
    review_file.add_argument("--imports", default="", help="Comma-separated imports to prepend, if any.")
    review_file.add_argument("--deep-review-mode", choices=["heuristic", "hybrid", "llm"], default="heuristic")
    review_file.add_argument("--output-dir", type=Path)

    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    service_url = args.service_url.rstrip("/")

    if args.command == "review-code":
        payload = _post_json(
            f"{service_url}/v1/review/code",
            {
                "code": args.code,
                "file_path": args.file_path,
                "title": args.title,
                "body": args.body,
                "deep_review_mode": args.deep_review_mode,
            },
        )
        output_dir = args.output_dir or _default_output_dir(Path(args.file_path).stem)
        _write_bundle(output_dir, payload)
        print(json.dumps({"output_dir": str(output_dir)}, indent=2, ensure_ascii=False))
        return 0

    if args.command == "review-file":
        file_bytes = args.code_file.read_bytes()
        payload = _post_multipart(
            f"{service_url}/v1/review/code-file",
            files={
                "code_file": (
                    args.code_file.name,
                    file_bytes,
                    "text/plain",
                )
            },
            data={
                "file_path": args.file_path or args.code_file.name,
                "title": args.title,
                "body": args.body,
                "imports": args.imports,
                "deep_review_mode": args.deep_review_mode,
            },
        )
        output_dir = args.output_dir or _default_output_dir(args.code_file.stem)
        _write_bundle(output_dir, payload)
        print(json.dumps({"output_dir": str(output_dir)}, indent=2, ensure_ascii=False))
        return 0

    raise AssertionError(f"unsupported command: {args.command}")


if __name__ == "__main__":
    raise SystemExit(main())
