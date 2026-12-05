---
trigger: glob
globs:
  - "frontend/**"
description: Frontend hexagonal layers, LiveKit MediaSession ownership, and UI testing boundaries.
---

# Frontend & Media Rules

## Architecture & Layers (enforced by `dependency-cruiser`)
- Hexagonal layout: `src/{contract,domain,application,infrastructure,ui}`.
- `src/contract/` is generated from backend OpenAPI via `just contract` — **never edit it by hand**.
- Do not add `@livekit/components-react`. `MediaSession` is the single owner of subscriptions, track attachment, and volume.

## LiveKit & State Sync
- State reaches clients as a full versioned `RoundSnapshot` (reliable data packet, room metadata on 2 s leader cadence, command responses, `GET /snapshot` fallback every 15 s).
- Clients never publish data packets (`canPublishData: false`); reactions and commands go through the backend API.
- Initial JS bundle budget: keep gzip size ≤ 150 KB.

## Testing Boundaries (Test Oracle)
- Unit/Vitest tests with `fake` devices and `spy` prove **state transitions and callback wiring**, NOT real browser audio/video output or physical acoustics.
- For UI bugs involving network, media permissions, or layout, verify against the running app (Chrome DevTools MCP or `just test-e2e`) and state explicitly what was verified vs mocked.
