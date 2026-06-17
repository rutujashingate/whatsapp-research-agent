from app.services.source_fetcher import fetch_articles_from_sources
from app.services.deduper import dedupe_articles


async def run_tier3_watch(session):
    candidates = await fetch_articles_from_sources(tier=3)
    unique_articles = dedupe_articles(candidates)
    # In a full implementation, this would filter curated analysis and enqueue trusted content.
    return unique_articles
