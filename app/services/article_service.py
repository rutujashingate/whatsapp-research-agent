from datetime import datetime
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Source, Article
from app.services.article_cleaner import normalize_url


async def get_or_create_source(session: AsyncSession, source_config: dict) -> Source:
    stmt = select(Source).where(Source.url == source_config["url"])
    result = await session.execute(stmt)
    source = result.scalar_one_or_none()
    if source:
        return source

    source = Source(
        name=source_config["name"],
        platform=source_config["platform"],
        type=source_config.get("type", "rss"),
        source_type=source_config.get("type", "rss"),
        url=source_config["url"],
        category=source_config["category"],
        tier=source_config.get("tier", 3),
        priority=source_config.get("priority", 1),
        check_frequency_minutes=source_config.get("check_frequency_minutes", 30),
        send_policy=source_config.get("send_policy", "send_if_related"),
        enabled=source_config.get("enabled", True),
    )
    session.add(source)
    await session.commit()
    await session.refresh(source)
    return source


async def get_article_by_url(session: AsyncSession, url: str) -> Article | None:
    normalized = normalize_url(url)
    if not normalized:
        return None
    stmt = select(Article).where(Article.url == normalized)
    result = await session.execute(stmt)
    article = result.scalar_one_or_none()
    if article:
        return article

    stmt = select(Article).where(Article.canonical_url == normalized)
    result = await session.execute(stmt)
    return result.scalar_one_or_none()


async def create_article(session: AsyncSession, source: Source, article_data: dict) -> Article:
    published_at = None
    raw_published = article_data.get("published_at")
    if isinstance(raw_published, str):
        try:
            published_at = datetime.fromisoformat(raw_published)
        except ValueError:
            published_at = None
    elif isinstance(raw_published, datetime):
        published_at = raw_published

    article = Article(
        source_id=source.id,
        title=article_data.get("title", ""),
        url=normalize_url(article_data.get("url", "")),
        canonical_url=normalize_url(article_data.get("canonical_url", article_data.get("url", ""))) if article_data.get("canonical_url") else None,
        author=article_data.get("author"),
        published_at=published_at,
        excerpt=article_data.get("excerpt"),
        raw_text=article_data.get("raw_text"),
        summary=article_data.get("summary"),
        why_it_matters=article_data.get("why_it_matters"),
        tags=article_data.get("tags"),
        company=article_data.get("company"),
        topic=article_data.get("topic"),
        content_hash=article_data.get("content_hash"),
        embedding=article_data.get("embedding"),
        popularity_score=article_data.get("popularity_score"),
        quality_score=article_data.get("quality_score"),
        score=article_data.get("score"),
    )
    session.add(article)
    await session.commit()
    await session.refresh(article)
    return article


async def get_recent_articles(session: AsyncSession, limit: int = 20) -> list[Article]:
    stmt = select(Article).order_by(Article.published_at.desc().nullslast(), Article.detected_at.desc()).limit(limit)
    result = await session.execute(stmt)
    return result.scalars().all()
