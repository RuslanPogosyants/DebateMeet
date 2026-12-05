---
name: plan
description: Slash-only architecture and execution planning (/plan). Searches existing code first, compares 2-3 real options (STOP 1), and writes a restartable 2-layer plan into docs/tasks/<slug>/plan.md (STOP 2).
disable-model-invocation: true
---

# /plan — Two-Layer Restartable Plan (HOW)

Strict read-only phase. **Do not edit source code.**

## Steps
1. **Search before designing:** read `docs/tasks/<slug>/spec.md` (if present), `.agents/rules/tactical-design.md`, and `.agents/memory/stack-facts.md`. Run `rg` to find existing helpers, contracts, and tests so nothing is duplicated.
2. **Compare 2–3 real options → STOP 1:** present a compact comparison table (approach, blast radius, trade-offs, recommendation). Wait for the author's choice.
3. **Write `docs/tasks/<slug>/plan.md`** (git-ignored) in 2 layers:
   - **Layer 1 — Human Brief (≤ 1 screen):** chosen approach, files to touch, **What NOT to touch**, risks, and verification commands.
   - **Layer 2 — Restartable Execution Checklist:** ordered atomic steps with `[ ]` checkboxes, exact file paths, expected RED→GREEN tests, and checkpoint boundaries (so a fresh session or post-compaction agent can resume from disk without relying on chat memory).
4. **STOP 2:** wait for explicit approval before invoking `/dev`.
