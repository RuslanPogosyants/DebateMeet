---
name: dev
description: Slash-only controlled implementation (/dev). Executes an approved plan step by step with RED-to-GREEN discipline, anti-test-tampering, mechanical gate verification, and optional parallel worker handoff.
disable-model-invocation: true
---

# /dev — Controlled Implementation

## Preconditions
- An approved plan exists in `docs/tasks/<slug>/plan.md` (or explicit Fast-Track approval for a 1–2 file fix).
- Work on a dedicated feature branch or `git worktree` — never on `main`.

## Execution Rules
1. **Follow the checklist in `plan.md`:** mark each step `[x]` on disk as it completes so progress survives session restarts.
2. **RED → GREEN discipline:** write or run a failing test/repro first when fixing a bug or adding domain behavior, then implement the minimal change to make it pass.
3. **Anti-Test-Tampering:** never weaken assertions, widen timeouts, or skip failing tests to force green. If a test contradicts the spec, stop and escalate.
4. **Parallelism (only when steps have disjoint files):** follow `.agents/agents/worker-contract.md` (`Disjoint File Ownership`). Keep end-to-end integration and final verification in the main session.
5. **Mechanical Gate:** run `just check` (and `just contract` if any backend API route/DTO changed).
6. **Report:** list changed files, what ran on the real local stack vs mocked, and any gaps before suggesting `/review`.
