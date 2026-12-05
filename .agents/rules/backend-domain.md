---
trigger: glob
globs:
  - "backend/**"
description: Backend modular monolith, pure domain, Postgres persistence, and OpenAPI contract rules.
---

# Backend & Domain Rules

## Architecture & Layers (enforced by `import-linter`)
- Modular monolith, DDD, ports & adapters: `shared/`, `round/` (core + `round/chat/`), `media/` (anti-corruption layer over LiveKit).
- `round/domain` is **pure synchronous Python on dataclasses**: no FastAPI, SQLAlchemy, Pydantic, LiveKit, network/disk I/O, `datetime.now()`, or global randomness — pass `now` and randomness in explicitly.
- Manual wiring only — no DI container. Pydantic is allowed only at the API boundary and settings.

## Persistence & Concurrency
- One `Round` aggregate stored as versioned JSONB (`schema_version`, monotonic `version`, `epoch`).
- One row lock per command; **never call LiveKit while holding the round row lock**.
- Schema evolution is strictly `expand → contract`; an unknown schema version is an error, never a reset.
- Media mutations (kick, mic control, chat delivery) go through the transactional outbox (`media_outbox`) and single publisher leader (Postgres advisory lock + `NOTIFY`).

## API & Contracts
- Command per endpoint under `/api/rounds/{id}`; mutating commands require `Idempotency-Key` and return `200` with the full `RoundSnapshot`.
- Auth header: `Authorization: Bearer <participant_id>.<secret>`; JSON in `camelCase`; timestamps in epoch ms; errors as `{code, message}`.
- Any API change requires running `just contract` to keep `frontend/src/contract/openapi.json` and `api.d.ts` in sync.
- Fast domain verification (no Docker needed): `cd backend && uv run pytest tests/round/domain`.
