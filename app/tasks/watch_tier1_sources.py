from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User
from app.services.alert_queue import enqueue_article
from app.services.article_service import get_or_create_source, get_article_by_url, create_article
from app.services.deduper import dedupe_articles
from app.services.source_fetcher import SOURCE_CONFIG, fetch_articles_from_sources


async def run_tier1_watch(session: AsyncSession):
    """Watch Tier 1 sources and enqueue new articles."""
    candidates = await fetch_articles_from_sources()
    unique_articles = dedupe_articles(candidates)

    tier1_sources = [source for source in SOURCE_CONFIG if source.get("tier") == 1 and source.get("enabled")]
    for source_config in tier1_sources:
        await get_or_create_source(session, source_config)

    users_result = await session.execute(select(User))
    users = users_result.scalars().all()

    for article_data in unique_articles:
        source_name = article_data.get("source_name")
        source_config = next((config for config in tier1_sources if config["name"] == source_name), None)
        if source_config is None:
            continue

        source = await get_or_create_source(session, source_config)
        existing_article = await get_article_by_url(session, article_data.get("url", ""))
        if existing_article:
            continue

        article = await create_article(session, source, article_data)

        for user in users:
            await enqueue_article(
                session=session,
                user_id=user.id,
                article_id=article.id,
                score=source.priority,
                priority_level=source.tier,
                reason="tier1_new_article",
            )
