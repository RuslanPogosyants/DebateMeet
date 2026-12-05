---
name: debug
description: Slash-only scientific debugging (/debug). Enforces >= 2 competing hypotheses, records rejected theories against anchoring bias, builds a minimal repro test, and routes fixes by blast radius.
disable-model-invocation: true
---

# /debug — Scientific Root-Cause Investigation

Strict read-only until root cause is confirmed.

## Steps
1. **Capture the symptom:** exact command, error/status, affected layer, and recent diff (`git log -n 10 --oneline`). Check `.agents/memory/gotchas.md` first.
2. **Form ≥ 2 competing hypotheses:** write down at least two distinct mechanisms that could explain the symptom.
3. **Falsify, don't confirm:** run targeted read-only checks (logs, tests, `rg`, Chrome DevTools MCP) designed to **disprove** hypotheses. Record every **Rejected Theory** with its disproving evidence (prevents *Anchoring Bias*).
4. **3-failure rule:** if 3 probes fail to confirm the cause, step up one architectural layer (e.g., from React component to `MediaSession` or backend API/Postgres).
5. **Minimal repro test:** isolate the smallest failing test (e.g., `uv run pytest tests/round/domain` or Vitest) and search for "twin" bugs in neighboring code.
6. **Route by blast radius → STOP:**
   - **Fast-Track (1–2 files, unambiguous invariant, no auth/DB/guardrails):** propose the minimal fix and wait for approval.
   - **Medium / Full (3+ files, race condition, contract or product change):** hand off to `/plan` or `/spec`.
