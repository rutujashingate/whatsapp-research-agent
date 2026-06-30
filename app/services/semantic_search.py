from __future__ import annotations

from collections import Counter

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import Article
from app.services.ranker import score_article
from app.services.vector_utils import cosine_similarity, embed_text, tokenize


def _article_text(article: Article | dict) -> str:
    if isinstance(article, dict):
        source_name = article.get("source_name", "")
        parts = [
            article.get("title", ""),
            article.get("summary", ""),
            article.get("excerpt", ""),
            " ".join(article.get("tags", []) or []),
            article.get("topic", ""),
            article.get("company", ""),
            source_name,
        ]
    else:
        source_name = article.source.name if article.source else ""
        parts = [
            article.title,
            article.summary or "",
            article.excerpt or "",
            " ".join(article.tags or []),
            article.topic or "",
            article.company or "",
            source_name,
        ]
    return " ".join(part for part in parts if part)


def _keyword_overlap(query: str, article_text: str) -> float:
    query_tokens = tokenize(query)
    article_tokens = tokenize(article_text)
    if not query_tokens or not article_tokens:
        return 0.0

    article_counts = Counter(article_tokens)
    overlap = 0.0
    for token in query_tokens:
        if token in article_counts:
            overlap += 1.0
    return overlap / max(len(set(query_tokens)), 1)


def _serialize_article(article: Article, score: float, semantic_score: float) -> dict:
    source_name = article.source.name if article.source else None
    return {
        "id": article.id,
        "title": article.title,
        "url": article.url,
        "published_at": article.published_at,
        "source_id": article.source_id,
        "source_name": source_name,
        "excerpt": article.excerpt,
        "summary": article.summary,
        "why_it_matters": article.why_it_matters,
        "tags": article.tags or [],
        "company": article.company,
        "topic": article.topic,
        "score": round(score, 3),
        "semantic_score": round(semantic_score, 3),
    }


async def _load_recent_articles(session: AsyncSession, limit: int = 150) -> list[Article]:
    stmt = (
        select(Article)
        .options(selectinload(Article.source))
        .order_by(Article.published_at.desc().nullslast(), Article.detected_at.desc())
        .limit(limit)
    )
    result = await session.execute(stmt)
    return result.scalars().all()


def _score_candidate(query: str, article: Article, user_preferences: dict[str, float] | None = None) -> tuple[float, float]:
    article_text = _article_text(article)
    query_embedding = embed_text(query)
    article_embedding = article.embedding or embed_text(article_text)
    semantic_score = cosine_similarity(query_embedding, article_embedding)
    keyword_score = _keyword_overlap(query, article_text)

    base_score = score_article(
        {
            "source_priority": article.source.priority if article.source else 0,
            "published_at": article.published_at,
            "tags": article.tags or [],
            "popularity_score": article.popularity_score,
            "quality_score": article.quality_score,
            "semantic_score": semantic_score,
        },
        user_preferences=user_preferences,
    )
    total_score = base_score + semantic_score * 4.0 + keyword_score * 2.5
    return total_score, semantic_score


async def search_articles(
    session: AsyncSession,
    query: str,
    limit: int = 10,
    user_preferences: dict[str, float] | None = None,
) -> list[dict]:
    normalized_query = (query or "").strip()
    if normalized_query.lower() in {"latest", "recent", "today", "news"}:
        normalized_query = ""
    articles = await _load_recent_articles(session)

    if not articles:
        return []

    scored: list[tuple[float, float, dict]] = []
    for article in articles:
        score, semantic_score = _score_candidate(normalized_query, article, user_preferences=user_preferences)
        if normalized_query:
            article_text = _article_text(article)
            if semantic_score <= 0.05 and _keyword_overlap(normalized_query, article_text) <= 0.0:
                continue
        scored.append((score, semantic_score, _serialize_article(article, score, semantic_score)))

    if not normalized_query:
        scored = []
        for article in articles:
            base_score = score_article(
                {
                    "source_priority": article.source.priority if article.source else 0,
                    "published_at": article.published_at,
                    "tags": article.tags or [],
                    "popularity_score": article.popularity_score,
                    "quality_score": article.quality_score,
                },
                user_preferences=user_preferences,
            )
            scored.append((base_score, 0.0, _serialize_article(article, base_score, 0.0)))

    scored.sort(key=lambda item: item[0], reverse=True)
    return [item[2] for item in scored[:limit]]


async def find_related_articles(
    session: AsyncSession,
    article: Article,
    limit: int = 5,
    user_preferences: dict[str, float] | None = None,
) -> list[dict]:
    query = _article_text(article)
    results = await search_articles(session, query, limit=limit + 5, user_preferences=user_preferences)
    related = [result for result in results if result["id"] != article.id]
    return related[:limit]
