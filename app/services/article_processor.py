from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from hashlib import sha1
import re

from app.services.article_cleaner import normalize_title, normalize_url, strip_html
from app.services.page_fetcher import fetch_page_text
from app.services.ranker import score_article
from app.services.summarizer import summarize_article
from app.services.vector_utils import embed_text, extract_keywords


TAG_HINTS: dict[str, list[str]] = {
    "AI agents": ["agent", "agents", "agentic", "automation", "workflow"],
    "developer tools": ["developer", "sdk", "api", "cli", "framework", "tooling"],
    "Apple developer news": ["apple", "ios", "macos", "swift", "xcode", "vision pro"],
    "open-source AI": ["open source", "open-source", "hugging face", "llama", "github"],
    "YC startups": ["y combinator", "yc", "startup", "founder", "launch"],
    "hackathons": ["hackathon", "hackathons", "competition", "challenge"],
    "research": ["research", "paper", "benchmark", "eval", "study", "science"],
    "product launch": ["launch", "announces", "introduces", "releases", "shipping"],
    "AI infra": ["infrastructure", "infra", "gpu", "accelerator", "cluster", "serving"],
    "community discussion": ["hacker news", "hn", "discussion", "reddit"],
}


SOURCE_TAG_HINTS: dict[str, list[str]] = {
    "official_ai_company": ["official update"],
    "developer_discussion": ["community discussion"],
    "analysis": ["analysis"],
    "hackathon": ["hackathon"],
}


def _parse_datetime(value: str | datetime | None) -> datetime | None:
    if isinstance(value, datetime):
        if value.tzinfo is not None:
            return value.astimezone(timezone.utc).replace(tzinfo=None)
        return value
    if not value:
        return None
    try:
        parsed = datetime.fromisoformat(value)
        if parsed.tzinfo is not None:
            return parsed.astimezone(timezone.utc).replace(tzinfo=None)
        return parsed
    except ValueError:
        try:
            parsed = parsedate_to_datetime(value)
            if parsed.tzinfo is not None:
                return parsed.astimezone(timezone.utc).replace(tzinfo=None)
            return parsed
        except Exception:
            return None


def _normalize_text(value: str | None) -> str:
    return strip_html(value or "")


def _infer_tags(text: str, source_config: dict) -> list[str]:
    candidates = set()
    lower_text = text.lower()

    for tag, hints in TAG_HINTS.items():
        if any(hint in lower_text for hint in hints):
            candidates.add(tag)

    source_category = source_config.get("category")
    for tag in SOURCE_TAG_HINTS.get(source_category, []):
        candidates.add(tag)

    source_name = source_config.get("name", "")
    if source_name:
        candidates.add(source_name)

    extracted_keywords = extract_keywords(text, limit=5)
    for keyword in extracted_keywords:
        if len(keyword) > 3:
            candidates.add(keyword.replace("-", " "))

    ordered = []
    for tag in [
        "AI agents",
        "developer tools",
        "Apple developer news",
        "open-source AI",
        "YC startups",
        "research",
        "product launch",
        "AI infra",
        "community discussion",
    ]:
        if tag in candidates and tag not in ordered:
            ordered.append(tag)

    for tag in candidates:
        if tag not in ordered:
            ordered.append(tag)

    return ordered[:8]


def _infer_topic(title: str, tags: list[str], source_config: dict) -> str | None:
    if tags:
        return tags[0]

    source_name = source_config.get("name", "").strip()
    if source_name:
        return source_name

    title_words = [word for word in re.split(r"\W+", title) if word]
    return title_words[0] if title_words else None


def _infer_company(source_config: dict) -> str | None:
    source_name = source_config.get("name", "").strip()
    if not source_name:
        return None
    for suffix in [
        " News",
        " Blog",
        " Newsroom",
        " Developer News",
        " Developer Blog",
        " Hackathons",
        " Events",
    ]:
        if source_name.endswith(suffix):
            source_name = source_name[: -len(suffix)]
    return source_name.strip() or None


async def process_article_candidate(article_data: dict, source_config: dict, enrich_content: bool = False) -> dict:
    title = normalize_title(article_data.get("title", ""))
    url = normalize_url(article_data.get("url", ""))
    if not title or not url:
        return {}

    canonical_url = normalize_url(article_data.get("canonical_url")) if article_data.get("canonical_url") else None
    published_at = _parse_datetime(article_data.get("published_at"))
    author = article_data.get("author")

    excerpt = _normalize_text(article_data.get("excerpt") or article_data.get("summary"))
    raw_text = _normalize_text(article_data.get("raw_text"))

    if enrich_content and not raw_text and url:
        try:
            page_text = await fetch_page_text(url)
            raw_text = _normalize_text(page_text)
        except Exception:
            raw_text = raw_text or ""

    content_source = " ".join(part for part in [title, excerpt, raw_text] if part)
    tags = _infer_tags(content_source, source_config)
    topic = _infer_topic(title, tags, source_config)
    company = _infer_company(source_config)

    summary_payload = {
        "title": title,
        "excerpt": excerpt,
        "raw_text": raw_text,
        "summary": article_data.get("summary"),
        "why_it_matters": article_data.get("why_it_matters"),
        "source_name": source_config.get("name"),
        "topic": topic,
        "tags": tags,
    }
    summary_data = await summarize_article(summary_payload)
    summary = summary_data["summary"]
    why_it_matters = summary_data["why_it_matters"]

    embedding_text = " ".join(
        part
        for part in [
            title,
            summary,
            why_it_matters,
            excerpt,
            raw_text,
            " ".join(tags),
        ]
        if part
    )
    embedding = embed_text(embedding_text)
    content_hash = sha1(f"{url}|{title}".encode("utf-8")).hexdigest()

    popularity_score = article_data.get("popularity_score")
    if popularity_score is None:
        popularity_score = source_config.get("priority", 1)

    quality_score = article_data.get("quality_score")
    if quality_score is None:
        quality_score = 1.0
        if excerpt:
            quality_score += min(len(excerpt) / 500.0, 1.0)
        if raw_text:
            quality_score += min(len(raw_text) / 1000.0, 1.0)

    processed = {
        **article_data,
        "title": title,
        "url": url,
        "canonical_url": canonical_url,
        "author": author,
        "published_at": published_at,
        "excerpt": excerpt or raw_text[:300],
        "raw_text": raw_text or None,
        "summary": summary,
        "why_it_matters": why_it_matters,
        "tags": tags,
        "company": company,
        "topic": topic,
        "embedding": embedding,
        "content_hash": content_hash,
        "popularity_score": popularity_score,
        "quality_score": quality_score,
    }
    processed["score"] = score_article(
        processed,
        user_preferences=None,
    )
    return processed
