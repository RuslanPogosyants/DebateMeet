# DebateMeet — Agent Entrypoint

Web platform for British Parliamentary debate rounds (FastAPI + Postgres + LiveKit + React/TS).
Single source of truth for the AI harness: `.agents/`.

## Hard Boundaries (always on)
- **No code edits during discussion, diagnosis or planning** — wait for explicit approval.
- **No secrets in repo or stdout:** never read, print or commit `.env*` or private keys.
- **Real Local Stack First:** never claim "fixed" on mocks alone when the bug touches Postgres, LiveKit, or browser UI; report both what ran on real stack and what was mocked.
- **Keep working artifacts local:** store task specs and plans in git-ignored `docs/tasks/`.
- **Do not touch guardrails silently:** `.agents/hooks/`, `.claude/settings.json`, `.opencode/plugins/`, `lefthook.yml`, `tools/git/` require human review.
- **Language:** chat and docs in Russian; code, identifiers, comments and commit messages in English.

## Core Commands
- `just check` — mechanical gate (lint, types, layer rules, fast domain tests, OpenAPI drift).
- `just test-harness` — unit tests and regression evals for `.agents/hooks/` and harness scripts.
- `just test` / `just test-e2e` — full backend+frontend suite / Playwright E2E with real Postgres & LiveKit.
- `just contract` — regenerate `frontend/src/contract/` from backend OpenAPI.

## Rule & Memory Router (load on demand)
| When working on | Read |
|---|---|
| Product logic, debate rules, UX visibility | `.agents/rules/product-behavior.md`, `docs/spec.md` |
| Backend (`backend/**`), Postgres, OpenAPI | `.agents/rules/backend-domain.md`, `docs/architecture.md` |
| Frontend (`frontend/**`), LiveKit, MediaSession | `.agents/rules/frontend-media.md`, `docs/design.md` |
| Non-trivial design, refactoring, review | `.agents/rules/tactical-design.md` |
| Git branches, commits, PRs | `.agents/rules/git-pr-policy.md` |
| Debugging or planning (known pitfalls & versions) | `.agents/memory/gotchas.md`, `.agents/memory/stack-facts.md` |

## Workflow Skills (slash-only)
`/spec` → `/plan` → `/dev` → `/review` → `/pr` · `/debug` · `/session-retro` (all in `.agents/skills/`).
