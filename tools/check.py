#!/usr/bin/env python3
"""Mechanical verification gate for DebateMeet (`just check`).

Selects proportionate local checks based on changed files (or runs the fast
core suite) and prints a compact status matrix. Supports `--json` for
Design-for-Testability / automated verification.

Stdlib only, Python 3.9+.
"""

from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


@dataclass
class CheckResult:
    name: str
    status: str  # PASS | FAIL | SKIPPED
    detail: str


def run_cmd(cmd: list[str], cwd: Path = ROOT) -> tuple[int, str]:
    proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, check=False)
    output = (proc.stdout + "\n" + proc.stderr).strip()
    lines = output.splitlines()
    summary = lines[-1] if lines else ""
    return proc.returncode, summary


def changed_files(base: str) -> list[str]:
    proc = subprocess.run(
        ["git", "diff", "--name-only", base],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    files = [line.strip() for line in proc.stdout.splitlines() if line.strip()]
    status = subprocess.run(
        ["git", "status", "--porcelain"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    for line in status.stdout.splitlines():
        if len(line) > 3:
            path = line[3:].strip()
            if path and path not in files:
                files.append(path)
    return files


def check_harness_tests() -> CheckResult:
    code, summary = run_cmd([sys.executable, "-m", "unittest", "discover", "-s", "tools/git"])
    if code != 0:
        return CheckResult("harness_unit_tests", "FAIL", summary)
    eval_script = ROOT / ".agents" / "evals" / "run_harness_evals.py"
    if eval_script.exists():
        ecode, esummary = run_cmd([sys.executable, str(eval_script)])
        if ecode != 0:
            return CheckResult("harness_unit_tests", "FAIL", esummary)
        return CheckResult("harness_unit_tests", "PASS", f"{summary}; {esummary}")
    return CheckResult("harness_unit_tests", "PASS", summary)


def check_backend_domain() -> CheckResult:
    if not shutil.which("uv"):
        return CheckResult("backend_domain_tests", "SKIPPED", "uv not installed")
    code, summary = run_cmd(["uv", "run", "pytest", "-q", "tests/round/domain"], cwd=ROOT / "backend")
    return CheckResult("backend_domain_tests", "PASS" if code == 0 else "FAIL", summary)


def check_frontend_tests() -> CheckResult:
    if not shutil.which("pnpm"):
        return CheckResult("frontend_unit_tests", "SKIPPED", "pnpm not installed")
    code, summary = run_cmd(["pnpm", "test"], cwd=ROOT / "frontend")
    return CheckResult("frontend_unit_tests", "PASS" if code == 0 else "FAIL", summary)


def check_openapi_drift() -> CheckResult:
    if not shutil.which("uv"):
        return CheckResult("openapi_contract_drift", "SKIPPED", "uv not installed")
    contract_path = ROOT / "frontend" / "src" / "contract" / "openapi.json"
    if not contract_path.exists():
        return CheckResult("openapi_contract_drift", "SKIPPED", "openapi.json not found")
    before = contract_path.read_text(encoding="utf-8")
    tmp_out = ROOT / ".openapi.check.tmp.json"
    try:
        code, summary = run_cmd(
            ["uv", "run", "python", "-m", "debatemeet.openapi", str(tmp_out)],
            cwd=ROOT / "backend",
        )
        if code != 0:
            return CheckResult("openapi_contract_drift", "FAIL", summary)
        after = tmp_out.read_text(encoding="utf-8")
        if before != after:
            return CheckResult(
                "openapi_contract_drift",
                "FAIL",
                "frontend/src/contract/openapi.json is stale — run `just contract`",
            )
        return CheckResult("openapi_contract_drift", "PASS", "in sync")
    finally:
        if tmp_out.exists():
            tmp_out.unlink()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="DebateMeet mechanical verification gate")
    parser.add_argument("--base", default="HEAD", help="Git ref to diff against (default: HEAD)")
    parser.add_argument("--all", action="store_true", help="Run all fast local checks regardless of diff")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Output structured JSON")
    args = parser.parse_args(argv)

    files = changed_files(args.base)
    touches_backend = args.all or any(f.startswith("backend/") for f in files)
    touches_frontend = args.all or any(f.startswith("frontend/") for f in files)
    touches_api = args.all or any(
        f.startswith(("backend/src/debatemeet/round/api", "backend/src/debatemeet/openapi.py"))
        for f in files
    )

    results: list[CheckResult] = [check_harness_tests()]
    if touches_backend:
        results.append(check_backend_domain())
    else:
        results.append(CheckResult("backend_domain_tests", "SKIPPED", "no backend/ changes"))

    if touches_api:
        results.append(check_openapi_drift())
    else:
        results.append(CheckResult("openapi_contract_drift", "SKIPPED", "no backend API changes"))

    if touches_frontend:
        results.append(check_frontend_tests())
    else:
        results.append(CheckResult("frontend_unit_tests", "SKIPPED", "no frontend/ changes"))

    failed = any(r.status == "FAIL" for r in results)
    if args.as_json:
        payload = {"ok": not failed, "changed_files": files, "checks": [asdict(r) for r in results]}
        print(json.dumps(payload, indent=2, ensure_ascii=False))
    else:
        for r in results:
            print(f"[{r.status:7}] {r.name}: {r.detail}")
        print(f"RESULT: {'FAIL' if failed else 'PASS'}")

    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
