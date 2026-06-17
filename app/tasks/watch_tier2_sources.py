from app.services.source_fetcher import fetch_articles_from_sources
from app.services.deduper import dedupe_articles


async def run_tier2_watch(session):
    candidates = await fetch_articles_from_sources(tier=2)
    unique_articles = dedupe_articles(candidates)
    # In a full implementation, this would enqueue only high-value tier 2 results.
    return unique_articles
