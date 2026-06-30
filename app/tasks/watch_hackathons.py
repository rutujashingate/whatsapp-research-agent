from datetime import timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User
from app.services.alert_queue import enqueue_article
from app.services.article_processor import process_article_candidate
from app.services.article_service import create_article, get_article_by_url, get_or_create_source
from app.services.deduper import dedupe_articles
from app.services.source_fetcher import HACKATHON_SOURCE_KINDS, fetch_articles_from_sources, get_allowed_sources


async def run_hackathon_watch(session: AsyncSession):
    """Watch hackathon sources and enqueue new listings as Slack alerts."""
    candidates = await fetch_articles_from_sources(source_kinds=HACKATHON_SOURCE_KINDS)
    unique_articles = dedupe_articles(candidates)

    hackathon_sources = get_allowed_sources(source_kinds=HACKATHON_SOURCE_KINDS)
    for source_config in hackathon_sources:
        await get_or_create_source(session, source_config)

    users_result = await session.execute(select(User))
    users = users_result.scalars().all()

    for article_data in unique_articles:
        source_name = article_data.get("source_name")
        source_config = next((config for config in hackathon_sources if config["name"] == source_name), None)
        if source_config is None:
            continue

        source = await get_or_create_source(session, source_config)
        existing_article = await get_article_by_url(session, article_data.get("url", ""))
        if existing_article:
            continue

        processed_article = await process_article_candidate(article_data, source_config, enrich_content=False)
        if not processed_article:
            continue

        article = await create_article(session, source, processed_article)

        for user in users:
            await enqueue_article(
                session=session,
                user_id=user.id,
                article_id=article.id,
                score=processed_article.get("score", source.priority),
                priority_level=source.tier,
                reason="hackathon_new_listing",
                expires_at=article.created_at + timedelta(hours=72),
            )
