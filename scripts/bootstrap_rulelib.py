#!/usr/bin/env python3
"""Entry point for bootstrapping the Mathlib rule library."""

from __future__ import annotations

import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
SRC_ROOT = REPO_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from mathlib_review_agent.rulelib.bootstrap import main


if __name__ == "__main__":
    raise SystemExit(main(["--repo-root", str(REPO_ROOT), *sys.argv[1:]]))

