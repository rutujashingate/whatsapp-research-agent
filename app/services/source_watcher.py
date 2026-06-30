from __future__ import annotations

from app.services.source_fetcher import fetch_articles_from_sources


async def watch_sources() -> list[dict]:
    """Watch active sources and return article candidates."""
    return await fetch_articles_from_sources()
