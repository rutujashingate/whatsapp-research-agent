from __future__ import annotations

from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Article, SavedArticle, User
from app.services.article_processor import process_article_candidate
from app.services.article_service import create_article, get_article_by_url, get_or_create_source
from app.services.feedback_service import get_user_preferences, record_feedback
from app.services.live_search import search_live_sources
from app.services.memory_service import (
    get_latest_results,
    remember_last_query,
    remember_latest_results,
)
from app.services.semantic_search import find_related_articles, search_articles
from app.services.user_service import ensure_user_by_slack_id
from app.services.whatsapp_router import parse_command
from app.services.writing_assistant import draft_blog, draft_linkedin_post


LIVE_SOURCE_CONFIGS = {
    "github": {
        "name": "GitHub Live Search",
        "platform": "github",
        "type": "api",
        "source_kind": "github_search",
        "category": "repository_search",
        "tier": 2,
        "priority": 7,
        "check_frequency_minutes": 60,
        "send_policy": "send_if_related",
        "enabled": True,
        "url": "https://api.github.com/search/repositories",
    },
    "hackernews": {
        "name": "Hacker News Live Search",
        "platform": "hackernews",
        "type": "api",
        "source_kind": "hackernews",
        "category": "developer_discussion",
        "tier": 2,
        "priority": 8,
        "check_frequency_minutes": 60,
        "send_policy": "send_if_related",
        "enabled": True,
        "url": "https://hn.algolia.com/api/v1/search_by_date",
    },
}


def _article_payload(article: Article | dict) -> dict[str, Any]:
    if isinstance(article, Article):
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
            "score": article.score,
        }
    return article


def _format_article_line(article: dict, index: int) -> str:
    why = article.get("why_it_matters") or article.get("summary") or article.get("excerpt") or ""
    why = " ".join(str(why).split())
    if len(why) > 140:
        why = f"{why[:137]}..."
    title = article.get("title") or "Untitled"
    return f"{index}. {title}\n   Why it matters: {why}"


def _format_article_detail(article: dict) -> str:
    summary = article.get("summary") or article.get("excerpt") or "No summary available."
    why = article.get("why_it_matters") or "It matters for people following this space."
    return (
        f"{article.get('title')}\n\n"
        f"Summary: {summary[:360]}\n\n"
        f"Why it matters: {why}\n\n"
        f"Link: {article.get('url')}"
    )


async def _find_user(session: AsyncSession, slack_user_id: str) -> User:
    return await ensure_user_by_slack_id(session, slack_user_id, name=slack_user_id)


async def _persist_live_result(session: AsyncSession, result: dict) -> dict:
    if result.get("id"):
        return result

    platform = result.get("source_platform")
    source_config = LIVE_SOURCE_CONFIGS.get(platform)
    if not source_config:
        return result

    source = await get_or_create_source(session, source_config)
    existing = await get_article_by_url(session, result.get("url", ""))
    if existing:
        return _article_payload(existing)

    processed = await process_article_candidate(result, source_config, enrich_content=False)
    if not processed:
        return result

    article = await create_article(session, source, processed)
    return _article_payload(article)


async def _materialize_results(session: AsyncSession, results: list[dict]) -> list[dict]:
    materialized = []
    for result in results:
        materialized.append(await _persist_live_result(session, result))
    return materialized


async def _resolve_reference(
    session: AsyncSession,
    slack_user_id: str,
    reference: str,
    store_results: bool = False,
) -> dict | None:
    latest_results = await get_latest_results(slack_user_id)
    if reference.isdigit():
        index = int(reference) - 1
        if 0 <= index < len(latest_results):
            result = latest_results[index]
            return await _persist_live_result(session, result)

    if reference:
        direct_results = await search_articles(session, reference, limit=1)
        if direct_results:
            if store_results:
                await remember_latest_results(slack_user_id, direct_results)
                await remember_last_query(slack_user_id, reference)
            return direct_results[0]

        live_results = await search_live_sources(reference, limit=3)
        if live_results:
            live_results = await _materialize_results(session, live_results)
            if store_results:
                await remember_latest_results(slack_user_id, live_results)
                await remember_last_query(slack_user_id, reference)
            return live_results[0]

    return None


async def _latest_response(
    session: AsyncSession,
    slack_user_id: str,
    query: str,
    user_preferences: dict[str, float] | None,
) -> str:
    results = await search_articles(session, query, limit=5, user_preferences=user_preferences)

    if query and len(results) < 3:
        live_results = await search_live_sources(query, limit=5)
        live_results = await _materialize_results(session, live_results)
        seen_urls = {item.get("url") for item in results}
        for item in live_results:
            if item.get("url") not in seen_urls:
                results.append(item)
        results.sort(key=lambda item: item.get("score", 0), reverse=True)

    if not results:
        return "I couldn’t find anything yet. Try a different keyword."

    await remember_latest_results(slack_user_id, results)
    await remember_last_query(slack_user_id, query or "latest")

    lines = ["Here are the top matches:"]
    for index, article in enumerate(results[:5], start=1):
        lines.append(_format_article_line(article, index))
    return "\n\n".join(lines)


async def _summarize_response(session: AsyncSession, slack_user_id: str, reference: str) -> str:
    article = await _resolve_reference(session, slack_user_id, reference, store_results=bool(reference and not reference.isdigit()))
    if not article:
        return "I couldn’t find that article. Try a number from the latest list."
    return _format_article_detail(article)


async def _draft_response(session: AsyncSession, slack_user_id: str, reference: str, draft_type: str) -> str:
    article = await _resolve_reference(session, slack_user_id, reference, store_results=bool(reference and not reference.isdigit()))
    if not article:
        return "I couldn’t find that article. Try a number from the latest list."
    if draft_type == "linkedin_post":
        return await draft_linkedin_post(article)
    return await draft_blog(article)


async def _save_response(session: AsyncSession, slack_user_id: str, reference: str) -> str:
    user = await _find_user(session, slack_user_id)
    article = await _resolve_reference(session, slack_user_id, reference, store_results=bool(reference and not reference.isdigit()))
    if not article:
        return "I couldn’t find that article to save."

    article_id = article["id"]
    existing = await session.execute(
        select(SavedArticle).where(
            SavedArticle.user_id == user.id,
            SavedArticle.article_id == article_id,
        )
    )
    if existing.scalar_one_or_none():
        return "I already saved that article for you."

    saved_article = SavedArticle(user_id=user.id, article_id=article_id)
    session.add(saved_article)
    await session.commit()
    return f"Saved: {article.get('title')}"


async def _related_response(
    session: AsyncSession,
    slack_user_id: str,
    reference: str,
    user_preferences: dict[str, float] | None,
) -> str:
    article = await _resolve_reference(session, slack_user_id, reference, store_results=bool(reference and not reference.isdigit()))
    if not article:
        return "I couldn’t find that article. Try a number from the latest list."

    db_article = await session.get(Article, article["id"])
    if db_article is None:
        return "I can only show related items for saved articles right now."

    related = await find_related_articles(session, db_article, limit=4, user_preferences=user_preferences)
    if not related:
        return "I couldn’t find related coverage yet."

    lines = [f"Related to {article.get('title')}:"]
    for index, related_article in enumerate(related, start=1):
        lines.append(_format_article_line(related_article, index))
    return "\n\n".join(lines)


async def _feedback_response(
    session: AsyncSession,
    slack_user_id: str,
    reference: str,
    action: str,
) -> str:
    user = await _find_user(session, slack_user_id)
    article = await _resolve_reference(session, slack_user_id, reference, store_results=bool(reference and not reference.isdigit()))
    if not article:
        return "I couldn’t find that article. Try a number from the latest list."

    db_article = await session.get(Article, article["id"])
    if db_article is None:
        return "I can only learn from saved articles right now."

    await record_feedback(session, user.id, db_article, action)
    if action == "more like":
        return "Got it. I’ll show more articles like that."
    return "Got it. I’ll show fewer articles like that."


async def _settings_response(session: AsyncSession, slack_user_id: str) -> str:
    user = await _find_user(session, slack_user_id)
    prefs = await get_user_preferences(session, user.id)
    if prefs:
        top_preferences = ", ".join(
            [f"{topic} ({weight:.1f})" for topic, weight in sorted(prefs.items(), key=lambda item: item[1], reverse=True)[:4]]
        )
    else:
        top_preferences = "No learned preferences yet."

    return (
        f"Settings for Slack user {user.phone_number}\n"
        f"Alert limit: {user.alert_limit_per_hour}/hour\n"
        f"Timezone: {user.timezone}\n"
        f"Digest time: {user.default_digest_time}\n"
        f"Top preferences: {top_preferences}"
    )


async def handle_slack_command(session: AsyncSession, slack_user_id: str, text: str) -> str:
    user = await _find_user(session, slack_user_id)
    parsed = parse_command(text)
    user_preferences = await get_user_preferences(session, user.id)

    if parsed["command"] == "latest":
        return await _latest_response(session, slack_user_id, parsed["argument"] or "", user_preferences)
    if parsed["command"] == "summarize":
        return await _summarize_response(session, slack_user_id, parsed["argument"] or "")
    if parsed["command"] == "draft post":
        return await _draft_response(session, slack_user_id, parsed["argument"] or "", "linkedin_post")
    if parsed["command"] == "blog":
        return await _draft_response(session, slack_user_id, parsed["argument"] or "", "short_blog")
    if parsed["command"] == "save":
        return await _save_response(session, slack_user_id, parsed["argument"] or "")
    if parsed["command"] == "show related":
        return await _related_response(session, slack_user_id, parsed["argument"] or "", user_preferences)
    if parsed["command"] == "more like":
        return await _feedback_response(session, slack_user_id, parsed["argument"] or "", "more like")
    if parsed["command"] == "not relevant":
        return await _feedback_response(session, slack_user_id, parsed["argument"] or "", "not relevant")
    if parsed["command"] == "settings":
        return await _settings_response(session, slack_user_id)

    if text.strip().lower().startswith("latest"):
        query = text.strip()[len("latest"):].strip()
        return await _latest_response(session, slack_user_id, query, user_preferences)

    return (
        "Try: latest, latest Anthropic, summarize 1, show related 1, save 1, "
        "draft post 1, blog 1, more like 1, not relevant 1, settings."
    )


async def handle_whatsapp_command(session: AsyncSession, phone_number: str, text: str) -> str:
    return await handle_slack_command(session, phone_number, text)
