<div align="center">
  <h1>Research Agent</h1>
  <p>Slack-based AI and tech research agent powered by Hermes Agent for alerts, search, and drafting.</p>
  <img src="https://img.shields.io/badge/Python-3.12%2B-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.12+" />
  <img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI" />
  <img src="https://img.shields.io/badge/Slack-4A154B?style=for-the-badge&logo=slack&logoColor=white" alt="Slack Gateway" />
  <img src="https://img.shields.io/badge/Hermes-111827?style=for-the-badge" alt="Hermes Agent" />
  <img src="https://img.shields.io/badge/PostgreSQL-336791?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL" />
  <img src="https://img.shields.io/badge/Redis-DC382D?style=for-the-badge&logo=redis&logoColor=white" alt="Redis" />
  <img src="https://img.shields.io/badge/MIT-License-34D058?style=for-the-badge" alt="MIT License" />
</div>

Research Agent is a Slack-first AI and tech research agent powered by Hermes Agent. Hermes owns the runtime, memory, skills, and cron scheduling, while this repository keeps the project-specific data plane for source ingestion, ranking, search, alert queueing, and draft generation.

The repo is designed to run with a repo-local Hermes profile at `./.hermes`, so the agent personality and memory travel with the codebase.

By default, automated ingestion only uses explicit public feeds and APIs. The default source list is curated to avoid homepage scraping and brittle feed discovery.

## What The Agent Does

- Monitors approved feeds and APIs for tech, AI, and startup updates
- Watches Hacker News for related discussion and follow-on signals
- Deduplicates, ranks, and stores new items in PostgreSQL
- Queues Slack alerts with hourly send caps and expiry handling
- Supports Slack commands for latest, summarize, related, save, draft, blog, and settings
- Generates short blog and LinkedIn drafts from stored article data
- Keeps Hermes-owned persona, user memory, and cron scheduling separate from the Python data plane

## What Works Today

- Slack event handling and threaded replies
- Hermes profile files for personality and memory
- User creation, user lookup, and settings storage
- Source registry plus explicit-feed/API-based article ingestion
- No homepage scraping by default; RSS and API endpoints are pinned explicitly
- Article processing with cleanup, tagging, embeddings, and scoring
- Alert queueing with a per-user hourly send cap and expiry handling
- Keyword plus semantic search over stored articles
- Slack commands for latest, summarize, related, save, and drafting
- Lightweight LinkedIn and blog draft generation
- Background task entrypoints for source watching and alert processing

## Enabled Sources

- OpenAI News
- OpenAI Developer Blog
- Apple Newsroom
- Apple Developer News
- Google DeepMind Blog
- NVIDIA Blog
- AWS Machine Learning Blog
- Hugging Face Blog
- Hacker News

## Current Status

| Area | Status | Code reality |
| --- | --- | --- |
| Tier 1 monitoring | Implemented | `app/tasks/watch_tier1_sources.py` ingests configured official sources, processes them, and queues alerts |
| Tier 2 and Tier 3 coverage | Partial | HN-based related coverage is wired; the framework is ready for more sources |
| Hourly cap | Implemented | `app/services/rate_limiter.py` and `app/tasks/process_alert_queue.py` enforce the send limit |
| On-demand search | Implemented | `GET /search/` uses local semantic scoring and can fall back to live search in Slack flows |
| Story clustering | Implemented | `app/services/story_clusterer.py` groups related items with lightweight similarity logic |
| Semantic memory | Implemented | `app/services/memory_service.py` stores recent search context and preferences via Redis or fallback memory |
| Writing assistant | Implemented | Drafts are generated from real article data with a direct, builder-style tone |

## Hermes Setup

Hermes should be installed and configured separately, then pointed at this repo-local profile:

```bash
export HERMES_HOME="$PWD/.hermes"
hermes gateway setup
```

Use your preferred model/provider inside Hermes config. The personality comes from `SOUL.md`, user preferences live in `USER.md`, and durable project facts live in `MEMORY.md`.
Project-level coding instructions live in [AGENTS.md](AGENTS.md).

## Hermes Ownership

- Hermes gateway: Slack DMs and mentions
- Hermes memory: user preferences, recent context, project facts
- Hermes skills: latest, summarize, related, save, draft post, blog, feedback, settings
- Hermes cron: source watching and alert draining
- Custom code: source rules, cleaning, dedupe, ranking, semantic search, queue policy, draft style

## Architecture

- `app/routes/` exposes HTTP endpoints for health, users, settings, articles, search, drafts, alerts, and Slack webhooks.
- `app/services/` holds ingestion, alerting, search, writing, deduplication, and Slack/helper code.
- `app/db/` defines SQLAlchemy models and session management.
- `app/tasks/` contains background job entrypoints for watching sources and processing the alert queue.
- `tests/` contains a small pytest suite that covers command parsing, startup, and hackathon source parsing.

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

Set the database and Redis services first, then start the helper API:

```bash
poetry run uvicorn app.main:app --reload
```

### Docker Compose

```bash
docker compose up --build
```

## Environment Variables

`DATABASE_URL` and `REDIS_URL` are required for the app to start. Slack values are only needed if you use the local Slack helper instead of Hermes gateway directly.

| Variable | Required | Purpose |
| --- | --- | --- |
| `DATABASE_URL` | Yes | Async SQLAlchemy connection string, for example `postgresql+asyncpg://postgres:postgres@db:5432/research_agent` |
| `REDIS_URL` | Yes | Redis connection string |
| `SLACK_BOT_TOKEN` | No | Used by the local Slack helper to send replies and alerts |
| `SLACK_SIGNING_SECRET` | No | Used to verify Slack webhook signatures |
| `SLACK_APP_TOKEN` | No | Optional Slack app token for alternative gateway setups |
| `SLACK_BOT_USER_ID` | No | Optional Slack bot user id for mention filtering |
| `APP_BASE_URL` | No | Base URL used for links and callbacks |
| `DEFAULT_TIMEZONE` | No | Default timezone for new users |
| `HERMES_HOME` | No | Point this to `./.hermes` so Hermes uses the repo-local personality and memory files |
| `ALLOW_RESTRICTED_SOURCES` | No | Set to `true` only if you have permission to automate a source whose terms are restrictive |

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
- `GET /search/?query=...&user_id=...` - semantic search over stored articles
- `POST /webhooks/slack` - inbound Slack messages and URL verification

## Slack Commands

The current command router supports these text commands in Slack DMs or mentions:

- `latest`
- `latest OpenAI`
- `summarize <id>`
- `show related <id>`
- `draft post <id>`
- `blog <id>`
- `save <id>`
- `not relevant <id>`
- `more like <id>`
- `less like <id>`
- `settings`

These commands resolve against the latest search results, stored articles, or live fallback sources when needed.

## Background Jobs

The main background entrypoint is:

```bash
poetry run python -m app.tasks.run_tasks
```

That workflow currently runs Tier 1 source watching, Tier 2 related-coverage watching, Tier 3 watched-curation handling, and alert queue processing. Hermes cron should eventually take over this scheduling.

## Safety And Source Policy

- Only officially published feeds and APIs are enabled by default.
- Set `ALLOW_RESTRICTED_SOURCES=true` only if you have permission to automate a source with restrictive terms.
- The agent does not need homepage scraping to work in the default configuration.
- If you add a new source, make sure it has a clear permission path before enabling it in `SOURCE_CONFIG`.

## Repository Layout

- `app/main.py` - FastAPI helper bootstrap
- `app/routes/` - HTTP route definitions
- `app/services/` - article, alert, search, and Slack/helper code
- `app/db/` - SQLAlchemy models and session setup
- `app/tasks/` - background task entrypoints
- `tests/` - automated tests

## Testing

```bash
poetry run pytest -q
```

## Hermes-First Roadmap

- Move Slack transport fully into Hermes Gateway
- Move scheduled source watching into Hermes cron jobs
- Move session memory and preference handling into Hermes memory
- Turn search, drafting, and alert workflows into reusable Hermes skills
- Keep the domain-specific article pipeline in custom Python code

## Contributing

Issues and pull requests are welcome. For larger changes, open an issue first so the direction stays aligned with the overall product direction.

## License

This project is released under the [MIT License](LICENSE).

You may use, copy, modify, merge, publish, distribute, sublicense, and sell copies of the software, as long as you include the license notice and copyright notice in all substantial copies.

## Third-Party Services

This project is designed to work with third-party services such as PostgreSQL, Redis, Hermes Agent, and Slack. If you enable AI features later, review the terms for any external model or API provider before shipping.

The repo intentionally favors explicit feeds, APIs, and user-consented sources over broad scraping. If you add a new source, make sure it has a clear permission path before enabling it in `SOURCE_CONFIG`.
