#!/usr/bin/env python3
"""Zero-token telemetry scanner for /session-retro.

Reads .agents/metrics/counters.json, checks .agents/memory/gotchas.md line budget,
and optionally parses a JSONL session trace to surface tool errors, hook blocks,
and repeated file reads without spending LLM tokens on raw logs.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
COUNTERS_PATH = ROOT / ".agents" / "metrics" / "counters.json"
GOTCHAS_PATH = ROOT / ".agents" / "memory" / "gotchas.md"
GOTCHAS_MAX_LINES = 80


def scan_counters() -> dict[str, object]:
    if not COUNTERS_PATH.exists():
        return {"status": "missing", "over_threshold": []}
    data = json.loads(COUNTERS_PATH.read_text(encoding="utf-8"))
    rules = data.get("rules", {})
    c_thr = int(rules.get("caught_in_review_threshold", 3))
    e_thr = int(rules.get("escaped_after_review_threshold", 1))
    alerts = []
    for cat, vals in data.get("categories", {}).items():
        caught = int(vals.get("caught_in_review", 0))
        escaped = int(vals.get("escaped_after_review", 0))
        if escaped >= e_thr:
            alerts.append({"category": cat, "reason": f"escaped={escaped} >= {e_thr}", "priority": "P0"})
        elif caught >= c_thr:
            alerts.append({"category": cat, "reason": f"caught={caught} >= {c_thr}", "priority": "P1"})
    return {"status": "ok", "over_threshold": alerts}


def scan_gotchas() -> dict[str, object]:
    if not GOTCHAS_PATH.exists():
        return {"status": "missing", "lines": 0, "limit": GOTCHAS_MAX_LINES}
    lines = len(GOTCHAS_PATH.read_text(encoding="utf-8").splitlines())
    return {
        "status": "over_budget" if lines > GOTCHAS_MAX_LINES else "ok",
        "lines": lines,
        "limit": GOTCHAS_MAX_LINES,
    }


def scan_trace(path: Path) -> dict[str, object]:
    turns = 0
    tool_errors = 0
    hook_blocks = 0
    read_counts: Counter[str] = Counter()
    for raw in path.read_text(encoding="utf-8").splitlines():
        raw = raw.strip()
        if not raw:
            continue
        event = json.loads(raw)
        if event.get("type") == "turn":
            turns += 1
        if event.get("status") == "error":
            tool_errors += 1
        if event.get("status") == "blocked" or event.get("exit_code") == 2:
            hook_blocks += 1
        if event.get("tool") == "Read" and event.get("path"):
            read_counts[str(event["path"])] += 1
    repeated_reads = {p: c for p, c in read_counts.items() if c >= 3}
    return {
        "file": str(path),
        "turns": turns,
        "tool_errors": tool_errors,
        "hook_blocks": hook_blocks,
        "repeated_reads": repeated_reads,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Zero-token scanner for /session-retro")
    parser.add_argument("--trace", type=Path, help="Optional JSONL session trace to analyze")
    args = parser.parse_args(argv)

    report: dict[str, object] = {
        "counters": scan_counters(),
        "gotchas": scan_gotchas(),
    }
    if args.trace:
        if not args.trace.exists():
            print(f"Trace not found: {args.trace}", file=sys.stderr)
            return 2
        report["trace"] = scan_trace(args.trace)

    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
