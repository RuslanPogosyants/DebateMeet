#!/usr/bin/env python3
"""PostToolUse hook for Edit / Write: fast single-file deterministic sensor.

Runs `ruff check` for a modified .py file or `oxlint` for a modified .ts/.tsx file
when the tool is installed, returning compact diagnostics immediately after edit.
Never blocks on missing local tools (advisory sensor). Stdlib only, Python 3.9+.
"""

from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except ValueError:
        return 0

    tool_input = payload.get("tool_input") or {}
    file_path = str(tool_input.get("file_path") or tool_input.get("path") or "")
    if not file_path:
        return 0

    path = Path(file_path)
    if not path.exists():
        return 0

    cmd: list[str] | None = None
    if path.suffix == ".py" and shutil.which("ruff"):
        cmd = ["ruff", "check", "--quiet", str(path)]
    elif path.suffix in (".ts", ".tsx") and shutil.which("oxlint"):
        cmd = ["oxlint", "--quiet", str(path)]

    if not cmd:
        return 0

    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=15, check=False)
    if proc.returncode != 0:
        out = (proc.stdout + "\n" + proc.stderr).strip()
        print(f"post-edit-lint ({path.name}):\n{out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
