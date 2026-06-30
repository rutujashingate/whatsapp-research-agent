# Research Agent Project Context

- This is a Hermes-first Slack research agent.
- Hermes owns runtime, memory, skills, and cron. FastAPI is only a thin helper for data and admin endpoints.
- Keep all messaging surfaces Slack-first. Do not reintroduce WhatsApp into the primary path.
- Keep custom business logic in `app/services/` for source watching, cleanup, dedupe, ranking, search, queueing, and writing style.
- Use async SQLAlchemy patterns and keep database work non-blocking.
- Tests use `pytest`.
- Update `README.md`, `.env.example`, and Hermes profile files together when architecture changes.
