#!/usr/bin/env python3
"""PreToolUse hook for Read / Edit / Write:
1. Blocks reading or editing local secret files (.env, .env.*, *.pem, *.key)
   while allowing .env.example templates.
2. Protects harness guardrails (.agents/hooks/, .claude/settings.json,
   .opencode/plugins/, lefthook.yml) from silent edits by the agent.

Fail-closed on invalid JSON. Exit 2 blocks the tool call. Stdlib only, Python 3.9+.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

WRITE_TOOLS = {"Edit", "Write", "MultiEdit", "edit", "write"}
SECRET_ALLOWLIST = {".env.example", ".env.template", ".env.sample"}
PROTECTED_HARNESS_PREFIXES = (
    ".agents/hooks/",
    ".agents/hooks.json",
    ".claude/settings.json",
    ".opencode/plugins/",
    "lefthook.yml",
)


def normalize_rel(file_path: str, cwd: str) -> str:
    p = Path(file_path)
    if p.is_absolute():
        try:
            return p.resolve().relative_to(Path(cwd).resolve()).as_posix()
        except ValueError:
            return p.as_posix()
    rel = p.as_posix()
    while rel.startswith("./"):
        rel = rel[2:]
    return rel


def check_access(tool_name: str, file_path: str, cwd: str = ".") -> str | None:
    if not file_path:
        return None
    name = Path(file_path).name
    if name not in SECRET_ALLOWLIST:
        if name == ".env" or name.startswith(".env.") or name.endswith((".pem", ".key")):
            return f"access to secret file {file_path!r} is blocked"

    if tool_name in WRITE_TOOLS:
        rel = normalize_rel(file_path, cwd)
        for prefix in PROTECTED_HARNESS_PREFIXES:
            if rel == prefix or rel.startswith(prefix):
                return f"editing harness guardrail {rel!r} requires explicit human approval"

    return None


def main() -> int:
    try:
        payload = json.load(sys.stdin)
    except ValueError as exc:
        print(f"BLOCKED by .agents/hooks/secret-and-harness-guard.py (fail-closed): {exc}", file=sys.stderr)
        return 2

    tool_name = str(payload.get("tool_name") or "")
    tool_input = payload.get("tool_input") or {}
    file_path = str(tool_input.get("file_path") or tool_input.get("path") or "")
    cwd = str(payload.get("cwd") or ".")

    reason = check_access(tool_name, file_path, cwd)
    if reason:
        print(f"BLOCKED by .agents/hooks/secret-and-harness-guard.py: {reason}.", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
