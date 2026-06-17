# WhatsApp News Agent

<div align="center">
  <img src="https://img.shields.io/badge/Python-3.12%2B-blue?style=for-the-badge" alt="Python 3.12+" />
  <img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/WhatsApp-25D366?style=for-the-badge&logo=whatsapp&logoColor=white" alt="WhatsApp Cloud API" />
  <img src="https://img.shields.io/badge/PostgreSQL-336791?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL" />
  <img src="https://img.shields.io/badge/Redis-DC382D?style=for-the-badge&logo=redis&logoColor=white" alt="Redis" />
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="MIT License" />
</div>

FastAPI backend for a WhatsApp-based AI and tech news agent. The current codebase focuses on ingesting articles, storing them in PostgreSQL, queueing alerts with per-user hourly limits, and exposing simple search, draft, and WhatsApp webhook flows.

## What Works Today

- WhatsApp webhook verification and inbound message handling
- User creation, user lookup, and settings storage
- Source registry plus RSS-based article ingestion
- Article persistence, deduplication, and basic metadata tracking
- Alert queueing with a per-user hourly send cap
- Keyword search over stored article titles, excerpts, and summaries
- Lightweight LinkedIn and blog draft generation
- Background task entrypoints for source watching and alert processing

## Implementation Status

The broader product vision is documented in [PLAN.md](PLAN.md). Compared with the current code, the status is:

| Area | Status | Code reality |
| --- | --- | --- |
| Tier 1 monitoring | Partial | `app/tasks/watch_tier1_sources.py` ingests configured RSS sources, but only RSS fetching is wired today |
| Tier 2 and Tier 3 coverage | Partial | Tier-specific task shells exist, but related-coverage discovery is not implemented |
| Hourly cap | Implemented | `app/services/rate_limiter.py` and `app/tasks/process_alert_queue.py` enforce the send limit |
| On-demand search | Partial | `GET /search/` does keyword lookup in stored articles, but not semantic search or live-source fallback |
| Story clustering | Planned | The schema exists, but `app/services/story_clusterer.py` currently returns no clusters |
| Semantic memory | Planned | The schema exists, but `app/services/memory_service.py` is still a stub |
| Writing assistant | Partial | Drafts are rule-based today, not LLM-generated |

## Architecture

- `app/routes/` exposes HTTP endpoints for health, users, settings, articles, search, drafts, alerts, and WhatsApp webhooks.
- `app/services/` holds ingestion, alerting, search, writing, deduplication, and WhatsApp helper code.
- `app/db/` defines SQLAlchemy models and session management.
- `app/tasks/` contains background job entrypoints for watching sources and processing the alert queue.
- `tests/` contains a small pytest suite that currently covers WhatsApp command parsing.

## Quick Start

### Prerequisites

- Python 3.12 or newer
- PostgreSQL 16 or compatible
- Redis 7 or compatible
- Poetry 1.5+ if you want to run the app without Docker

### Local Setup

```bash
cp .env.example .env
poetry install
```

Set the database and Redis services first, then start the API:

```bash
uvicorn app.main:app --reload
```

### Docker Compose

```bash
docker compose up --build
```

## Environment Variables

`DATABASE_URL` and `REDIS_URL` are required for the app to start. The remaining values are used by optional integrations.

| Variable | Required | Purpose |
| --- | --- | --- |
| `DATABASE_URL` | Yes | Async SQLAlchemy connection string, for example `postgresql+asyncpg://postgres:postgres@db:5432/whatsapp_news` |
| `REDIS_URL` | Yes | Redis connection string |
| `WHATSAPP_ACCESS_TOKEN` | No | Used when sending replies back through the WhatsApp Cloud API |
| `WHATSAPP_PHONE_NUMBER_ID` | No | WhatsApp Cloud API sender id |
| `WHATSAPP_VERIFY_TOKEN` | No | Token used during webhook verification |
| `OPENAI_API_KEY` | No | Reserved for future AI flows; not part of the current rule-based draft path |
| `APP_BASE_URL` | No | Base URL used for links and callbacks |
| `DEFAULT_TIMEZONE` | No | Default timezone for new users |

See [`.env.example`](.env.example) for a working starter configuration.

## API Endpoints

- `GET /health` - health check
- `GET /articles/today` - latest ingested articles from the last 24 hours
- `GET /search/?query=...` - keyword search across stored article data
- `GET /alerts/queue?user_id=...` - queued alerts for a user
- `GET /settings/?user_id=...` - user settings snapshot
- `GET /users/{user_id}` - user details
- `POST /users` - create a user
- `POST /drafts/?article_id=...&draft_type=linkedin_post|short_blog` - create a draft
- `GET /webhooks/whatsapp` - WhatsApp webhook verification
- `POST /webhooks/whatsapp` - inbound WhatsApp messages

## WhatsApp Commands

The current command router supports these text commands:

- `summarize <id>`
- `draft post <id>`
- `blog <id>`
- `save <id>`
- `not relevant <id>`
- `more like <id>`
- `less like <id>`

These commands currently return simple canned responses. The selection and search logic for a fully personalized assistant is still on the roadmap.

## Background Jobs

The main background entrypoint is:

```bash
python -m app.tasks.run_tasks
```

That workflow currently runs Tier 1 source watching and alert queue processing. Tier 2 and Tier 3 watchers exist as scaffolding, but they are not yet wired into a full related-coverage pipeline.

## Repository Layout

- `app/main.py` - FastAPI application bootstrap
- `app/routes/` - HTTP route definitions
- `app/services/` - article, alert, search, and WhatsApp helpers
- `app/db/` - SQLAlchemy models and session setup
- `app/tasks/` - background task entrypoints
- `tests/` - automated tests
- `PLAN.md` - product vision and roadmap

## Testing

```bash
pytest -q
```

## Roadmap

The product vision in [PLAN.md](PLAN.md) points toward:

- Richer Tier 1 source coverage
- Related coverage discovery from Hacker News, GitHub, Product Hunt, and tech publications
- Semantic search and memory
- Story clustering
- More capable writing assistance
- Better personalization and ranking

## Contributing

Issues and pull requests are welcome. For larger changes, open an issue first so the direction stays aligned with the roadmap in [PLAN.md](PLAN.md).

## License

This project is released under the [MIT License](LICENSE).

You may use, copy, modify, merge, publish, distribute, sublicense, and sell copies of the software, as long as you include the license notice and copyright notice in all substantial copies.

## Third-Party Services

This project is designed to work with third-party services such as PostgreSQL, Redis, and the WhatsApp Cloud API. If you enable AI features later, review the terms for any external model or API provider before shipping.
