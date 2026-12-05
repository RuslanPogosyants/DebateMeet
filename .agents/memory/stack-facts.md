# Verified Stack Facts
<!-- On-demand reference for /plan and /debug. Keep factual and version-pinned. -->

- **Python:** `3.14` managed via `uv`; `ruff`, `mypy --strict`, `import-linter`, `pytest`, `Hypothesis`.
- **Deploy agent (`deploy/server/agent.py`):** type-checked for `--python-version 3.10` (avoid 3.11+ syntax there).
- **Frontend:** Node `>= 24`, `pnpm@12.6.0` (pinned in `frontend/package.json`), Vite 8, React 19, **TypeScript 6.0.x** (do not bump to TS 7 until `oxlint` supports it).
- **Local Infra (`compose.yaml`):** Postgres `18-alpine` on `127.0.0.1:5450` (DBs `debatemeet`, `debatemeet_test`), LiveKit `v1.13.10` on `:7880`.
- **Network constraint:** no external SaaS telemetry/STUN/CDNs in server runtime (only Caddy ACME for TLS).
