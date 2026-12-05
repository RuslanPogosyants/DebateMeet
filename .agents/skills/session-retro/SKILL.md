---
name: session-retro
description: Slash-only harness retrospective (/session-retro). Runs zero-token trace & metrics scanner, checks gotchas.md budget (Auto Dream), applies Active Pruning, and proposes minimal harness upgrades after human approval.
disable-model-invocation: true
---

# /session-retro — Harness Telemetry & Evolution

**Never edit harness files silently.** Propose changes and wait for explicit human confirmation, then run `just test-harness`.

## Steps
1. **Run the zero-token Tier 3 scanner:**
   ```bash
   python3 .agents/skills/session-retro/scripts/retro_scan.py --trace <path-to-trace.jsonl>
   ```
   *(If no trace path is passed, the script scans `.agents/metrics/counters.json` and `.agents/memory/gotchas.md`.)*
2. **Inspect thresholds in `.agents/metrics/counters.json`:**
   - `caught_in_review >= 3` → strengthen writer rule or mechanical check.
   - `escaped_after_review >= 1` → strengthen mechanical gate or reviewer checklist immediately.
3. **Apply the Treatment Hierarchy (cheapest & most deterministic first):**
   1. **Mechanical gate / hook / unit test** (0% randomness, 0 tokens).
   2. **Fact memory** (`.agents/memory/gotchas.md` ≤ 80 lines or `stack-facts.md`).
   3. **Targeted rule refinement** (`.agents/rules/*.md` — first explain *why* the old rule failed).
   4. **Skill / subagent prompt** (last resort).
4. **Hygiene passes:**
   - **Auto Dream (`gotchas.md`):** remove stale items, promote repeated pitfalls into `just check` or hooks.
   - **Active Pruning:** before adding any new instruction line, check what existing line can be compressed or deleted.
5. **STOP:** present evidence-backed proposals (0–3 items, no artificial quota). Apply only approved edits and verify with `just test-harness`.
