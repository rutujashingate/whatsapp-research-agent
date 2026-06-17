# WhatsApp Research Agent

<div align="center">
  <img src="https://img.shields.io/badge/Python-3.12%2B-blue?style=for-the-badge" alt="Python 3.12+" />
  <img src="https://img.shields.io/badge/License-MIT-green?style=for-the-badge" alt="License MIT" />
  <img src="https://img.shields.io/badge/Contributions-Welcome-blue?style=for-the-badge" alt="Contributions Welcome" />
</div>

WhatsApp Research Agent is an open source FastAPI application for monitoring news sources, indexing articles, and delivering alerts through WhatsApp.

## Features

- Source polling and article ingestion
- Article persistence with deduplication
- User alert queueing and rate limiting
- WhatsApp webhook receiver for commands
- Search and browsing APIs
- Docker Compose development stack

## Prerequisites

- Python 3.12+
- PostgreSQL
- Redis
- WhatsApp Cloud API credentials
- OpenAI API key (optional)

## Configuration

1. Copy the example environment file:

   ```bash
   cp .env.example .env
   ```

2. Update `.env` with the required values:

   - `DATABASE_URL`
   - `REDIS_URL`
   - `OPENAI_API_KEY`
   - `WHATSAPP_ACCESS_TOKEN`
   - `WHATSAPP_PHONE_NUMBER_ID`
   - `WHATSAPP_VERIFY_TOKEN`
   - `APP_BASE_URL`
   - `DEFAULT_TIMEZONE`

## Running locally

Use Docker Compose to start the full development environment:

```bash
docker compose up --build
```

Alternatively, run the application directly after installing dependencies:

```bash
poetry install
uvicorn app.main:app --reload
```

## API endpoints

- `GET /articles/today` — latest ingested articles
- `GET /search/?query=` — search article titles and summaries
- `GET /alerts/queue?user_id=` — pending alerts for a user
- `GET /settings/?user_id=` — user configuration details
- `POST /webhooks/whatsapp` — WhatsApp webhook receiver

## Repository structure

- `app/` — application code, routes, services, and background tasks
- `app/db/` — database models and session configuration
- `app/routes/` — API route definitions
- `app/services/` — business logic and integrations
- `app/tasks/` — periodic task routines
- `tests/` — unit and integration tests

## Contributing

This project is open for contributions. Please open an issue before submitting major changes. For smaller improvements, submit a pull request with a clear description and test coverage when applicable.

## License

This repository is licensed under the MIT License.
