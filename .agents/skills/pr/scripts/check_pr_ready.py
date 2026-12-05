#!/usr/bin/env python3
"""Tier 3 pre-flight checker for the /pr skill.

Verifies branch safety, absence of leaked local artifacts (docs/tasks/, .env*),
commit subject format via tools/git/check_message.py, and runs tools/check.py.
Prints a compact PASS/FAIL report to stdout so script code stays out of LLM context.
"""

from __future__ import annotations

import argparse
import importlib.util
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]


def run_git(*args: str) -> tuple[int, str]:
    proc = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=False)
    return proc.returncode, proc.stdout.strip()


def load_check_message():
    mod_path = ROOT / "tools" / "git" / "check_message.py"
    spec = importlib.util.spec_from_file_location("check_message", mod_path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.check_message


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Pre-flight check for /pr skill")
    parser.add_argument("--base", default="main", help="Base branch (default: main)")
    args = parser.parse_args(argv)

    failures: list[str] = []

    _, branch = run_git("branch", "--show-current")
    if branch in ("", "main", "master"):
        failures.append(f"branch: refusing PR from {branch or 'detached HEAD'}")
    else:
        print(f"[PASS] branch: {branch}")

    _, staged_raw = run_git("diff", "--cached", "--name-only")
    _, tracked_raw = run_git("diff", "--name-only", f"{args.base}...HEAD")
    all_files = sorted({f for f in (staged_raw + "\n" + tracked_raw).splitlines() if f.strip()})

    leaked = [
        f
        for f in all_files
        if f.startswith("docs/tasks/")
        or Path(f).name == ".env"
        or (Path(f).name.startswith(".env.") and not f.endswith(".example"))
    ]
    if leaked:
        failures.append(f"leaked_files: {', '.join(leaked)}")
    else:
        print(f"[PASS] clean_diff: {len(all_files)} file(s), 0 leaked secrets/tasks")

    check_msg = load_check_message()
    _, subjects_raw = run_git("log", f"{args.base}..HEAD", "--format=%s")
    bad_commits = []
    for subj in [s for s in subjects_raw.splitlines() if s.strip()]:
        err = check_msg(subj)
        if err:
            bad_commits.append(f"{subj!r} ({err})")
    if bad_commits:
        failures.append(f"commit_format: {'; '.join(bad_commits)}")
    else:
        print("[PASS] commit_format: all commits match 'type: description'")

    gate = subprocess.run(
        [sys.executable, str(ROOT / "tools" / "check.py"), "--base", args.base],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    if gate.returncode != 0:
        failures.append(f"mechanical_gate: failed\n{gate.stdout.strip()}")
    else:
        print("[PASS] mechanical_gate: tools/check.py passed")

    if failures:
        for item in failures:
            print(f"[FAIL] {item}")
        print("PR PRE-FLIGHT: FAIL")
        return 1

    print("PR PRE-FLIGHT: PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
