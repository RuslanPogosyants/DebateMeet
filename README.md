# DebateMeet

![Python 3.14](https://img.shields.io/badge/Python-3.14-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![React 19](https://img.shields.io/badge/React-19-61DAFB?logo=react&logoColor=black)
![Postgres 18](https://img.shields.io/badge/Postgres-18-4169E1?logo=postgresql&logoColor=white)
![LiveKit](https://img.shields.io/badge/LiveKit-self--hosted-111827)

**DebateMeet** — веб-платформа для проведения раундов британского парламентского формата дебатов (БПФ): одна ссылка = один живой раунд. Модульный монолит (DDD, Ports & Adapters) на FastAPI + Postgres 18 + self-hosted LiveKit + React/TypeScript с жёсткой проверкой слоёв (`import-linter`, `dependency-cruiser`), property-тестами `Hypothesis`, автоэкспортом OpenAPI-контракта и E2E в Playwright.

- **6 логических комнат в одном раунде:** база, `OG`, `OO`, `CG`, `CO` и судейская — плюс общие таймеры подготовки и речи, резолюция, жребий позиций, поднятые руки, реакции и общий чат.
- **Человек управляет, платформа не мешает:** система никого не перемещает и не мьютит автоматически — в ней нет авто-фаз раунда. Флаг судьи сбрасывается мгновенно при отключении (с заметной кнопкой возврата), а отзыв участников делается только вручную по комнате (`recall`) или целиком (`recall_all`).
- **Доступ и эксплуатация:** вход по непредсказуемой ссылке без аккаунтов, диагностика качества связи и устройств перед входом, администрирование через серверный CLI (`just admin`).

---

## Эталонная витрина Harness Engineering

> **Важная оговорка:** этот репозиторий используется как сквозная демонстрация для курса по **Harness Engineering**. Здесь сознательно собран **полный стек AI-харнеса с запасом** — от сжатого `AGENTS.md` и хуков до read-only субагентов, evals и ретро-телеметрии. Для реального небольшого проекта одного разработчика весь этот набор не нужен: берите только те слои, которые оправданы вашим *blast radius*.

**Главный принцип устройства — единый источник истины в `.agents/`.** Вся логика правил, памяти, скиллов, хуков, субагентов и evals лежит в одной папке `.agents/`, а платформенные файлы (`.claude/settings.json`, `opencode.jsonc`, `.opencode/plugins/repo-guard.ts`) работают только как тонкие адаптеры без дублирования логики.

```mermaid
flowchart LR
    Entry["AGENTS.md (~28 строк)"] --> Rules[".agents/rules/ + memory/"]
    Entry --> Skills[".agents/skills/ (/spec → /plan → /dev → /review → /pr)"]
    Skills --> Gate["Механический гейт: just check"]
    Skills --> Agents[".agents/agents/ (read-only explorers & reviewers)"]
    Hooks[".agents/hooks/ (git, secrets, lint)"] --> Adapters["Адаптеры: hooks.json / .claude / .opencode"]
    MCP["opencode.jsonc (Chrome DevTools + Postgres agent_ro)"] --> Sandbox["deploy/dev/Dockerfile.sandbox"]
    Gate --> Retro[".agents/evals/ + metrics/ + /session-retro"]
```

### Слои AI-харнеса

| Слой | Где лежит | Назначение |
|---|---|---|
| **Точка входа** | [`AGENTS.md`](AGENTS.md) (`CLAUDE.md`) | Компактный маршрутизатор (~28 строк): жёсткие границы, команды и таблица «когда что читать». |
| **Rules & Memory** | [`.agents/rules/`](.agents/rules/) · [`.agents/memory/`](.agents/memory/) | Продуктовые инварианты (`product-behavior.md`), scoped-правила (`backend-domain.md`, `frontend-media.md`), `tactical-design.md`, `git-pr-policy.md`, а также `gotchas.md` (≤ 80 строк) и `stack-facts.md`. |
| **Workflow Skills** | [`.agents/skills/`](.agents/skills/) | 7 `slash-only` скиллов полного цикла: `/spec`, `/plan`, `/dev`, `/debug`, `/review`, `/pr` (с Tier 3 скриптом `check_pr_ready.py`), `/session-retro` (с zero-token сканером `retro_scan.py`). |
| **Hooks & Адаптеры** | [`.agents/hooks/`](.agents/hooks/) → [`hooks.json`](.agents/hooks.json), [`.claude/settings.json`](.claude/settings.json), [`repo-guard.ts`](.opencode/plugins/repo-guard.ts) | `git-guard.py` (защита git/gh и `.env`), `secret-and-harness-guard.py` (блок `.env`/ключей и самозащита харнеса), `post-edit-lint.py` (`ruff`/`oxlint` после правки). |
| **MCP & Sandbox** | [`opencode.jsonc`](opencode.jsonc) · [`postgres-init.sql`](deploy/dev/postgres-init.sql) · [`Dockerfile.sandbox`](deploy/dev/Dockerfile.sandbox) | Pinned `chrome-devtools-mcp@1.12.0` (`codemode: true`), read-only роль БД `agent_ro`, явный `external_directory: ask` и шаблон Hardened Docker. |
| **Субагенты & CI** | [`.agents/agents/`](.agents/agents/) · [`agent-pr-review.yml.example`](docs/course-artifacts/ci/agent-pr-review.yml.example) | Read-only исследователи (`explorer-backend`, `explorer-frontend`), 3 ортогональных ревьюера, контракт `worker-contract.md` (`Disjoint File Ownership`) и шаблон headless CI. |
| **Evals & Практики** | [`.agents/evals/`](.agents/evals/) · [`.agents/metrics/counters.json`](.agents/metrics/counters.json) · [`docs/course-artifacts/`](docs/course-artifacts/) | 18 детерминированных регрессионных evals харнеса, счётчики ошибок, 4 санитизированные трассы и патч управляемой поломки `break-domain-flag.patch`. |

---

## Быстрый старт

### Вариант 1 — За 2 минуты без Docker и LiveKit (идеально для знакомства и курса)

```bash
# 1. Проверить весь AI-харнес (24 unit-теста хуков + 18 регрессионных evals)
just test-harness

# 2. Запустить чистое Python-ядро домена + stateful Hypothesis-тесты
cd backend && uv run pytest tests/round/domain

# 3. Прогнать соразмерный механический гейт по текущему diff
just check
```

### Вариант 2 — Полный локальный стек (Postgres 18 + LiveKit + Backend + Vite)

**Требования:** Docker с Compose, [uv](https://docs.astral.sh/uv/) (сам поставит Python 3.14), Node ≥ 24, `pnpm@12.6.0`, [just](https://just.systems), [lefthook](https://github.com/evilmartians/lefthook), системный `python3` ≥ 3.9.

```bash
just setup   # зависимости backend/frontend, git-хуки, backend/.env из .env.example
just dev     # Postgres (:5450), LiveKit (:7880), миграции, FastAPI (:8000) и Vite (:5173)
```

Откройте <http://localhost:5173>, создайте раунд и скопируйте ссылку. `Ctrl-C` останавливает процессы приложения; контейнеры останавливаются командой `just down` (данные сохраняются).

---

## Основные команды

| Команда | Что делает |
|---|---|
| `just check` | Механический гейт: выбирает нужные быстрые проверки по `git diff` (поддерживает `--all`, `--json`) |
| `just test-harness` | Unit-тесты `tools/git` + 18 детерминированных evals в `.agents/evals/` |
| `just lint` / `just fmt` | `ruff`, `mypy --strict`, `import-linter`, `oxlint`, `prettier`, `typecheck`, `dependency-cruiser` |
| `just test` / `just test-e2e` | Полные backend/frontend тесты / E2E Playwright против реальных Postgres и LiveKit |
| `just contract` | Перегенерировать `frontend/src/contract/` (`openapi.json`, `api.d.ts`) из бэкенда |
| `just migrate` / `just bots N` | Применить миграции / запустить `N` тестовых медиа-ботов в комнате |

---

## Устройство репозитория

| Каталог | Что внутри |
|---|---|
| `backend/` | FastAPI, модульный монолит (`round/`, `media/`, `shared/`), Alembic-миграции, `Hypothesis`-тесты, dev-боты |
| `frontend/` | React 19 + TypeScript 6 SPA (гексагон `contract/domain/application/infrastructure/ui`), Vitest + Playwright |
| `.agents/` | Единый источник истины AI-харнеса (rules, memory, skills, hooks, agents, metrics, evals) |
| `deploy/` | Локальный стек (`deploy/dev/`) и серверный бандл развёртывания с агентом выкатки (`deploy/server/`) |
| `tools/` | `tools/check.py` (механический гейт), `tools/git/` (политика коммитов и тесты хуков) |
| `docs/` | [`spec.md`](docs/spec.md), [`architecture.md`](docs/architecture.md), [`design.md`](docs/design.md), [`adr/`](docs/adr/), [`course-artifacts/`](docs/course-artifacts/) |

---

<details>
<summary><strong>Служебные команды (<code>just admin</code>) и заметки по E2E</strong></summary>

```bash
just admin show ROUND_ID
just admin release-judge ROUND_ID
just admin remove-participant ROUND_ID PARTICIPANT_ID
just admin close-entry ROUND_ID / open-entry ROUND_ID
just admin messages ROUND_ID --limit 50
just admin delete-message ROUND_ID MESSAGE_ID
just admin delete-round ROUND_ID
just admin diagnostics-summary ROUND_ID
just admin diagnostic-report REPORT_ID
```

- Тест вебхуков LiveKit слушает порт `:8000` (пропускается, если запущен `just dev-backend`).
- Для `just test-e2e` освободите порты `:8000` и `:4173` и установите Chromium: `cd frontend && pnpm exec playwright install chromium`.
- Подробный статус срезов и архитектурные решения зафиксированы в [`docs/architecture.md`](docs/architecture.md) и [`SECURITY.md`](SECURITY.md).

</details>

---

Лицензия не назначена (all rights reserved). Репозиторий публичный — секреты и файлы `.env` в нём не хранятся.
