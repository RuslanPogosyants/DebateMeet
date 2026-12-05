# Operational Gotchas (hard limit: <= 80 lines)
<!-- On-demand only: read in /debug and /plan. Do NOT auto-load in every session. -->
<!-- Add entries only after human confirmation. Prune or promote to lint/tests in /session-retro. -->

## Tooling & Hooks
- `git-guard.py` historically failed to parse `gh pr merge` when stdout/stderr redirection (`2>&1`) was attached — covered by regression test in `tools/git/test_git_guard.py`.
- `just test` skips the LiveKit webhook test if `just dev-backend` is already holding port `:8000`.
- `just test-e2e` requires ports `:8000` and `:4173` free and Chromium installed (`cd frontend && pnpm exec playwright install chromium`).

## LiveKit & Media
- Local LiveKit (`deploy/dev/livekit.yaml`) sets `room.auto_create: false` — joining without backend room creation fails by design.
- WebSocket reconnect timeout budgets (`#51`): `livekit-client@2.23.0` needed a targeted patch + SDK retry tests; do not bump `livekit-client` without re-verifying reconnect tests.
- E2E room-isolation flakiness (`#52`): assert explicit precondition state before switching rooms; do not mask timing races with blind `sleep()`.

## Persistence & Contracts
- Changing any FastAPI route or Pydantic DTO without running `just contract` breaks CI OpenAPI drift check (`frontend/src/contract/openapi.json`).
- Migrations must run via `just migrate` (`python -m debatemeet.migrate`), never raw ad-hoc SQL against `debatemeet`.
