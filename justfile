# Developer commands. `just` lists them.

set shell := ["bash", "-euo", "pipefail", "-c"]

[private]
default:
    @just --list --unsorted

# Install dependencies and git hooks, create backend/.env
setup:
    lefthook install
    [ -f backend/.env ] || cp backend/.env.example backend/.env
    cd backend && uv sync --locked
    cd frontend && pnpm install --frozen-lockfile

# Start Postgres and LiveKit from compose.yaml
up:
    docker compose up -d --wait

# Stop them; the data stays
down:
    docker compose down

# Start Postgres and LiveKit, then the backend and Vite together; Ctrl-C stops both
dev: up
    #!/usr/bin/env bash
    set -euo pipefail
    trap 'kill 0' EXIT
    {{ just_executable() }} dev-backend &
    {{ just_executable() }} dev-web &
    wait

# Run the backend with reload on :8000; LiveKit reaches it through host.docker.internal
dev-backend:
    cd backend && uv run python -m debatemeet.migrate
    cd backend && uv run uvicorn debatemeet.main:create_app --factory --reload --host 0.0.0.0 --port 8000

# Run Vite on :5173; it proxies /api to the backend on :8000
dev-web:
    cd frontend && pnpm dev

# Mechanical verification gate: proportionate fast checks based on git diff
check *args:
    python3 tools/check.py {{ args }}

# Unit tests and regression evals for the AI harness (.agents/hooks, evals, scripts)
test-harness:
    python3 -m unittest discover -s tools/git
    python3 .agents/evals/run_harness_evals.py

# All tests
test: up
    python3 -m unittest discover -s tools/git
    python3 -m unittest discover -s deploy/server/tests
    cd backend && uv run pytest
    cd frontend && pnpm test

# Built application, real Postgres/LiveKit and Chromium with fake camera/microphone
test-e2e: up
    cd frontend && pnpm test:e2e

# Explicit local SLO measurement: 30 transitions, 100 +/- 20 ms delay and 1% packet loss
measure-rooms: up
    docker build -f deploy/dev/netem.Dockerfile --tag debatemeet-netem:dev deploy/dev
    cd frontend && bash ../tools/with-netem.sh pnpm measure:rooms

# Linters, type checks and layer rules
lint:
    cd backend && uv run ruff check && uv run ruff format --check && uv run mypy && uv run lint-imports
    uv run --project backend ruff check deploy/server && uv run --project backend ruff format --check deploy/server
    uv run --project backend mypy --strict --python-version 3.10 deploy/server/agent.py
    cd frontend && pnpm lint && pnpm format:check && pnpm typecheck && pnpm depcruise

# Apply formatting and safe lint fixes
fmt:
    cd backend && uv run ruff check --fix && uv run ruff format
    cd frontend && pnpm lint --fix && pnpm format

# Bring the dev database to the head of the migrations, as the deploy agent does on a server
migrate: up
    cd backend && uv run python -m debatemeet.migrate

# Start a revision in backend/src/debatemeet/migrations/versions: just migration 0004 "add timers"
migration rev message:
    cd backend && uv run alembic revision --rev-id {{ rev }} -m "{{ message }}"

# Local administration; on a server use the justfile installed with the deploy bundle
[positional-arguments]
admin +args:
    cd backend && uv run python -m debatemeet.admin "$@"

# Start N bots in a media room: a tone and a test picture each; Ctrl-C stops them
bots n="1" room="bots": up
    cd backend && uv run python -m bots {{ n }} --media-room {{ room }}

# Measure on laptop speakers whether Web Audio playback echoes: a voice bot and a page for Chrome
echo-check: up
    #!/usr/bin/env bash
    set -euo pipefail
    trap 'kill 0' EXIT
    {{ just_executable() }} dev-web &
    cd backend && uv run python -m bots.echo_check

# Regenerate frontend/src/contract from the backend OpenAPI; CI fails when it is stale
contract:
    cd backend && uv run python -m debatemeet.openapi ../frontend/src/contract/openapi.json
    cd frontend && pnpm contract

# Build the backend, web and deploy bundle images as :dev, with the version of HEAD (tools/app-version.sh)
images:
    docker build --build-arg APP_VERSION="$(tools/app-version.sh)" --tag debatemeet-backend:dev backend
    docker build --build-arg APP_VERSION="$(tools/app-version.sh)" --tag debatemeet-web:dev frontend
    docker build --build-arg APP_VERSION="$(tools/app-version.sh)" --tag debatemeet-bundle:dev deploy/server
