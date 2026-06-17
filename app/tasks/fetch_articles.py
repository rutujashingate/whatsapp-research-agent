from app.services.source_fetcher import fetch_articles_from_sources
from app.services.deduper import dedupe_articles


async def run_fetch_articles() -> list[dict]:
    candidates = await fetch_articles_from_sources()
    unique = dedupe_articles(candidates)
    return unique
