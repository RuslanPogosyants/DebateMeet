#!/usr/bin/env python3
"""Deterministic regression eval runner for the DebateMeet AI harness.

Executes `.agents/evals/harness-cases.json` against `.agents/hooks/*.py`
with 0 LLM tokens and exits non-zero on any mismatch.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CASES_PATH = Path(__file__).resolve().parent / "harness-cases.json"
HOOKS = {
    "git-guard": ROOT / ".agents" / "hooks" / "git-guard.py",
    "secret-guard": ROOT / ".agents" / "hooks" / "secret-and-harness-guard.py",
}


def run_case(case: dict[str, object]) -> tuple[bool, str]:
    hook = HOOKS[str(case["hook"])]
    if "raw_stdin" in case:
        stdin = str(case["raw_stdin"])
    elif case["hook"] == "git-guard":
        stdin = json.dumps({"tool_input": {"command": case["command"]}, "cwd": str(ROOT)})
    else:
        stdin = json.dumps(
            {
                "tool_name": case["tool_name"],
                "tool_input": {"file_path": case["file_path"]},
                "cwd": str(ROOT),
            }
        )
    proc = subprocess.run(
        [sys.executable, str(hook)], input=stdin, capture_output=True, text=True, check=False
    )
    expected = int(case["expect_exit"])  # type: ignore[arg-type]
    ok = proc.returncode == expected
    detail = f"got exit {proc.returncode}, expected {expected}"
    return ok, detail


def main() -> int:
    data = json.loads(CASES_PATH.read_text(encoding="utf-8"))
    cases: list[dict[str, object]] = data["cases"]
    passed = 0
    failures: list[str] = []
    for case in cases:
        ok, detail = run_case(case)
        if ok:
            passed += 1
        else:
            failures.append(f"{case['id']} ({case['hook']}): {detail}")

    if failures:
        for f in failures:
            print(f"[FAIL] {f}", file=sys.stderr)
        print(f"HARNESS EVALS: {passed}/{len(cases)} passed (FAIL)")
        return 1

    print(f"HARNESS EVALS: {passed}/{len(cases)} passed (PASS)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
