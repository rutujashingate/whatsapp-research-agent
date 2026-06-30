from __future__ import annotations

import asyncio
import json
import os
import re
from datetime import datetime, timezone
from typing import List
from urllib.parse import urljoin

import feedparser
import httpx
from bs4 import BeautifulSoup

from app.services.article_cleaner import normalize_url, strip_html


HACKATHON_SOURCE_KINDS = {"devpost_hackathons", "mlh_events", "yc_events"}
YC_BLOG_FEED_URL = "https://www.ycombinator.com/blog/feed"
YC_EVENT_TAG = "YC Events"
YC_HACKATHON_KEYWORDS = (
    "hackathon",
    "hackathons",
    "hack week",
    "hack day",
    "buildathon",
    "build week",
    "competition",
    "challenge",
)
YC_EVENT_LINK_DOMAINS = ("events.ycombinator.com", "startupschool.org")


SOURCE_CONFIG = [
    {
        "name": "OpenAI News",
        "platform": "openai",
        "type": "rss",
        "category": "official_ai_company",
        "tier": 1,
        "priority": 10,
        "check_frequency_minutes": 5,
        "send_policy": "always_send_or_queue",
        "enabled": True,
        "url": "https://openai.com/news/",
        "feed_url": "https://openai.com/news/rss.xml",
    },
    {
        "name": "OpenAI Developer Blog",
        "platform": "openai",
        "type": "rss",
        "category": "developer_tools",
        "tier": 1,
        "priority": 9,
        "check_frequency_minutes": 10,
        "send_policy": "always_send_or_queue",
        "enabled": True,
        "url": "https://developers.openai.com/blog",
        "feed_url": "https://developers.openai.com/rss.xml",
    },
    {
        "name": "Anthropic News",
        "platform": "anthropic",
        "type": "rss",
        "category": "official_ai_company",
        "tier": 1,
        "priority": 10,
        "check_frequency_minutes": 5,
        "send_policy": "always_send_or_queue",
        "enabled": False,
        "access_policy": "manual_review",
        "url": "https://www.anthropic.com/news",
    },
    {
        "name": "Apple Newsroom",
        "platform": "apple",
        "type": "rss",
        "category": "official_ai_company",
        "tier": 1,
        "priority": 9,
        "check_frequency_minutes": 10,
        "send_policy": "always_send_or_queue",
        "enabled": True,
        "url": "https://www.apple.com/newsroom/",
        "feed_url": "https://www.apple.com/newsroom/rss-feed.rss",
    },
    {
        "name": "Apple Developer News",
        "platform": "apple",
        "type": "rss",
        "category": "developer_tools",
        "tier": 1,
        "priority": 8,
        "check_frequency_minutes": 10,
        "send_policy": "always_send_or_queue",
        "enabled": True,
        "url": "https://developer.apple.com/news/",
        "feed_url": "https://developer.apple.com/news/rss/news.rss",
    },
    {
        "name": "Google DeepMind Blog",
        "platform": "google",
        "type": "rss",
        "category": "official_ai_company",
        "tier": 1,
        "priority": 10,
        "check_frequency_minutes": 5,
        "send_policy": "always_send_or_queue",
        "enabled": True,
        "url": "https://deepmind.google/blog/",
        "feed_url": "https://deepmind.google/blog/rss.xml",
    },
    {
        "name": "Meta AI Blog",
        "platform": "meta",
        "type": "rss",
        "category": "official_ai_company",
        "tier": 1,
        "priority": 9,
        "check_frequency_minutes": 10,
        "send_policy": "always_send_or_queue",
        "enabled": False,
        "access_policy": "manual_review",
        "url": "https://ai.meta.com/blog/",
    },
    {
        "name": "NVIDIA Blog",
        "platform": "nvidia",
        "type": "rss",
        "category": "official_ai_company",
        "tier": 1,
        "priority": 9,
        "check_frequency_minutes": 10,
        "send_policy": "always_send_or_queue",
        "enabled": True,
        "url": "https://blogs.nvidia.com/",
        "feed_url": "https://blogs.nvidia.com/feed/",
    },
    {
        "name": "Microsoft AI Blog",
        "platform": "microsoft",
        "type": "rss",
        "category": "official_ai_company",
        "tier": 1,
        "priority": 8,
        "check_frequency_minutes": 10,
        "send_policy": "always_send_or_queue",
        "enabled": False,
        "access_policy": "manual_review",
        "url": "https://blogs.microsoft.com/ai/",
    },
    {
        "name": "AWS Machine Learning Blog",
        "platform": "aws",
        "type": "rss",
        "category": "official_ai_company",
        "tier": 1,
        "priority": 8,
        "check_frequency_minutes": 10,
        "send_policy": "always_send_or_queue",
        "enabled": True,
        "url": "https://aws.amazon.com/blogs/machine-learning/",
        "feed_url": "https://aws.amazon.com/blogs/machine-learning/feed/",
    },
    {
        "name": "Hugging Face Blog",
        "platform": "huggingface",
        "type": "rss",
        "category": "open_source_ai",
        "tier": 1,
        "priority": 8,
        "check_frequency_minutes": 15,
        "send_policy": "always_send_or_queue",
        "enabled": True,
        "url": "https://huggingface.co/blog",
        "feed_url": "https://huggingface.co/blog/feed.xml",
    },
    {
        "name": "Devpost Hackathons",
        "platform": "devpost",
        "type": "api",
        "source_kind": "devpost_hackathons",
        "access_policy": "restricted",
        "category": "hackathon",
        "tier": 1,
        "priority": 10,
        "check_frequency_minutes": 10,
        "send_policy": "always_send_or_queue",
        "enabled": True,
        "url": "https://devpost.com/api/hackathons",
    },
    {
        "name": "MLH Hackathons",
        "platform": "mlh",
        "type": "api",
        "source_kind": "mlh_events",
        "access_policy": "restricted",
        "category": "hackathon",
        "tier": 1,
        "priority": 9,
        "check_frequency_minutes": 10,
        "send_policy": "always_send_or_queue",
        "enabled": True,
        "url": "https://www.mlh.com",
    },
    {
        "name": "Y Combinator Blog",
        "platform": "yc",
        "type": "rss",
        "source_kind": "yc_blog",
        "access_policy": "restricted",
        "category": "startup_news",
        "tier": 1,
        "priority": 8,
        "check_frequency_minutes": 15,
        "send_policy": "always_send_or_queue",
        "enabled": True,
        "url": "https://www.ycombinator.com/blog",
        "feed_url": "https://www.ycombinator.com/blog/feed",
    },
    {
        "name": "YC Hackathons",
        "platform": "yc",
        "type": "rss",
        "source_kind": "yc_events",
        "access_policy": "restricted",
        "category": "hackathon",
        "tier": 1,
        "priority": 9,
        "check_frequency_minutes": 15,
        "send_policy": "always_send_or_queue",
        "enabled": True,
        "url": "https://www.ycombinator.com/blog/tag/yc-events",
        "feed_url": "https://www.ycombinator.com/blog/feed",
    },
    {
        "name": "a16z AI / Infra",
        "platform": "a16z",
        "type": "rss",
        "category": "startup_news",
        "tier": 1,
        "priority": 8,
        "check_frequency_minutes": 15,
        "send_policy": "always_send_or_queue",
        "enabled": False,
        "access_policy": "manual_review",
        "url": "https://a16z.com/",
    },
    {
        "name": "Hacker News",
        "platform": "hackernews",
        "type": "api",
        "source_kind": "hackernews",
        "category": "developer_discussion",
        "tier": 2,
        "priority": 9,
        "check_frequency_minutes": 15,
        "send_policy": "send_if_related",
        "enabled": True,
        "url": "https://hacker-news.firebaseio.com/v0/topstories.json",
    },
]


def _allow_restricted_sources() -> bool:
    return os.getenv("ALLOW_RESTRICTED_SOURCES", "false").strip().lower() in {"1", "true", "yes", "on"}


def _source_is_allowed(source: dict, allow_restricted: bool | None = None) -> bool:
    if not source.get("enabled"):
        return False

    access_policy = source.get("access_policy", "approved")
    if access_policy not in {"approved", "restricted"}:
        return False

    if allow_restricted is None:
        allow_restricted = _allow_restricted_sources()

    if access_policy == "restricted" and not allow_restricted:
        return False

    return True


def get_allowed_sources(
    tier: int | None = None,
    source_kinds: set[str] | None = None,
    exclude_source_kinds: set[str] | None = None,
    allow_restricted: bool | None = None,
) -> list[dict]:
    sources: list[dict] = []
    for source in SOURCE_CONFIG:
        if not _source_is_allowed(source, allow_restricted=allow_restricted):
            continue
        if tier is not None and source.get("tier") != tier:
            continue
        source_kind = source.get("source_kind")
        if source_kinds is not None and source_kind not in source_kinds:
            continue
        if exclude_source_kinds is not None and source_kind in exclude_source_kinds:
            continue
        sources.append(source)
    return sources


async def _fetch_html(url: str) -> str:
    async with httpx.AsyncClient(timeout=20, headers={"User-Agent": "Mozilla/5.0"}) as client:
        response = await client.get(url)
        response.raise_for_status()
        return response.text


def _entry_to_article(entry: dict, source: dict) -> dict:
    link = entry.get("link") or entry.get("url") or ""
    summary = entry.get("summary") or entry.get("description") or ""
    tags = []
    for tag in entry.get("tags", []) or []:
        term = tag.get("term")
        if term:
            tags.append(term)

    published = entry.get("published") or entry.get("updated")
    if not published and entry.get("published_parsed"):
        try:
            published = datetime(*entry["published_parsed"][:6], tzinfo=timezone.utc).isoformat()
        except Exception:
            published = None

    return {
        "source_name": source["name"],
        "source_platform": source["platform"],
        "source_category": source["category"],
        "source_priority": source["priority"],
        "source_tier": source["tier"],
        "source_send_policy": source["send_policy"],
        "title": entry.get("title") or "",
        "url": normalize_url(link),
        "canonical_url": normalize_url(link) if link else None,
        "author": entry.get("author"),
        "published_at": published,
        "excerpt": strip_html(summary),
        "raw_text": strip_html(summary),
        "tags": tags,
        "popularity_score": source.get("priority", 1),
        "quality_score": 1.0,
    }


def _feed_entry_tags(entry: dict) -> list[str]:
    return [tag.get("term") for tag in entry.get("tags", []) if tag.get("term")]


def _feed_entry_content_html(entry: dict) -> str:
    content = entry.get("content") or []
    if content and isinstance(content, list):
        first = content[0]
        if isinstance(first, dict):
            return first.get("value") or ""
    return entry.get("summary") or ""


def _feed_entry_content_text(entry: dict) -> str:
    return strip_html(_feed_entry_content_html(entry))


def _contains_hackathon_keywords(text: str | None) -> bool:
    lower_text = (text or "").lower()
    return any(keyword in lower_text for keyword in YC_HACKATHON_KEYWORDS)


def _extract_urls(text: str | None) -> list[str]:
    if not text:
        return []
    return re.findall(r"https?://[^\s\"<>]+", text)


def _extract_yc_event_links(entry: dict) -> list[str]:
    urls = _extract_urls(_feed_entry_content_html(entry) + " " + _feed_entry_content_text(entry))
    links: list[str] = []
    seen: set[str] = set()
    for url in urls:
        if any(domain in url for domain in YC_EVENT_LINK_DOMAINS):
            normalized = normalize_url(url)
            if normalized and normalized not in seen:
                seen.add(normalized)
                links.append(normalized)
    return links


def _clean_yc_title(title: str | None) -> str:
    if not title:
        return ""
    cleaned_title = title.strip()
    cleaned_title = re.sub(r"\s*[|-]\s*Y Combinator\s*$", "", cleaned_title, flags=re.I)
    return " ".join(cleaned_title.split())


async def _fetch_yc_event_page(url: str) -> dict:
    html = await _fetch_html(url)
    soup = BeautifulSoup(html, "html.parser")

    title = ""
    for attrs in ({"property": "og:title"}, {"name": "twitter:title"}):
        meta = soup.find("meta", attrs=attrs)
        if meta and meta.get("content"):
            title = meta["content"].strip()
            break
    if not title and soup.title and soup.title.text:
        title = soup.title.text.strip()

    description = ""
    for attrs in ({"property": "og:description"}, {"name": "twitter:description"}, {"name": "description"}):
        meta = soup.find("meta", attrs=attrs)
        if meta and meta.get("content"):
            description = " ".join(meta["content"].split())
            break

    body_text = " ".join(soup.get_text(" ", strip=True).split())
    return {
        "url": normalize_url(url) or url,
        "title": _clean_yc_title(title),
        "description": description,
        "body": body_text,
    }


def _build_yc_blog_article(entry: dict, source: dict) -> dict | None:
    title = entry.get("title") or ""
    summary = strip_html(entry.get("summary") or "")
    content_text = _feed_entry_content_text(entry)
    combined_text = " ".join(part for part in [title, summary, content_text] if part)

    if _contains_hackathon_keywords(combined_text):
        return None

    url = normalize_url(entry.get("link") or "")
    if not url:
        return None

    return {
        "source_name": source["name"],
        "source_platform": source["platform"],
        "source_category": source["category"],
        "source_priority": source["priority"],
        "source_tier": source["tier"],
        "source_send_policy": source["send_policy"],
        "title": title,
        "url": url,
        "canonical_url": url,
        "author": entry.get("author"),
        "published_at": entry.get("published"),
        "excerpt": summary or content_text[:300],
        "raw_text": content_text or summary,
        "tags": _feed_entry_tags(entry),
        "popularity_score": source.get("priority", 1),
        "quality_score": 1.0,
    }


def _build_yc_hackathon_article(entry: dict, source: dict, event_details: dict | None = None) -> dict | None:
    title = entry.get("title") or ""
    summary = strip_html(entry.get("summary") or "")
    content_text = _feed_entry_content_text(entry)
    event_text = " ".join(
        part
        for part in [
            event_details.get("title") if event_details else "",
            event_details.get("description") if event_details else "",
            event_details.get("body") if event_details else "",
        ]
        if part
    )
    combined_text = " ".join(part for part in [title, summary, content_text, event_text] if part)
    if not _contains_hackathon_keywords(combined_text):
        return None

    event_links = _extract_yc_event_links(entry)
    url = ""
    if event_details and event_details.get("url"):
        url = event_details["url"]
    elif event_links:
        url = event_links[0]
    else:
        url = normalize_url(entry.get("link") or "")
    if not url:
        return None

    excerpt = event_details.get("description") if event_details and event_details.get("description") else summary or content_text
    raw_text = " ".join(part for part in [content_text, event_text] if part)
    tags = ["YC Events", "Hackathon"]
    if "YC" not in tags:
        tags.append("YC")

    return {
        "source_name": source["name"],
        "source_platform": source["platform"],
        "source_category": source["category"],
        "source_priority": source["priority"],
        "source_tier": source["tier"],
        "source_send_policy": source["send_policy"],
        "title": _clean_yc_title(event_details.get("title") if event_details and event_details.get("title") else title),
        "url": url,
        "canonical_url": url,
        "author": entry.get("author"),
        "published_at": entry.get("published"),
        "excerpt": excerpt or summary or content_text[:300],
        "raw_text": raw_text or excerpt,
        "tags": tags,
        "popularity_score": source.get("priority", 1),
        "quality_score": 2.0,
    }


async def fetch_yc_blog_articles() -> list[dict]:
    feed = feedparser.parse(YC_BLOG_FEED_URL)
    source = {
        "name": "Y Combinator Blog",
        "platform": "yc",
        "category": "startup_news",
        "tier": 1,
        "priority": 8,
        "send_policy": "always_send_or_queue",
    }
    articles: list[dict] = []
    for entry in feed.entries:
        article = _build_yc_blog_article(entry, source)
        if article:
            articles.append(article)
    return articles


async def fetch_yc_hackathons() -> list[dict]:
    feed = feedparser.parse(YC_BLOG_FEED_URL)
    source = {
        "name": "YC Hackathons",
        "platform": "yc",
        "category": "hackathon",
        "tier": 1,
        "priority": 9,
        "send_policy": "always_send_or_queue",
    }
    articles: list[dict] = []
    for entry in feed.entries:
        entry_text = " ".join([entry.get("title") or "", entry.get("summary") or "", _feed_entry_content_text(entry)])
        if YC_EVENT_TAG not in _feed_entry_tags(entry) and not _contains_hackathon_keywords(entry_text):
            continue

        event_details = None
        for event_link in _extract_yc_event_links(entry):
            try:
                candidate = await _fetch_yc_event_page(event_link)
            except Exception:
                continue

            event_details = candidate
            event_text = " ".join([candidate.get("title"), candidate.get("description"), candidate.get("body")])
            if _contains_hackathon_keywords(event_text):
                break
            event_details = None

        article = _build_yc_hackathon_article(entry, source, event_details=event_details)
        if article:
            articles.append(article)
    return articles


def _current_utc_iso() -> str:
    return datetime.utcnow().replace(microsecond=0).isoformat()


def _hackathon_excerpt(*parts: str | None) -> str:
    return " | ".join(part for part in parts if part)


def _parse_devpost_hackathons(payload: dict, source: dict) -> list[dict]:
    items = payload.get("hackathons", []) if isinstance(payload, dict) else []
    articles: list[dict] = []

    for item in items:
        if item.get("open_state") not in {"open", "upcoming"}:
            continue

        location = item.get("displayed_location", {}).get("location") or ""
        themes = [theme.get("name") for theme in item.get("themes", []) if theme.get("name")]
        prize_amount = strip_html(item.get("prize_amount") or "")
        excerpt = _hackathon_excerpt(
            location,
            item.get("submission_period_dates"),
            item.get("time_left_to_submission"),
            prize_amount,
        )

        articles.append(
            {
                "source_name": source["name"],
                "source_platform": source["platform"],
                "source_category": source["category"],
                "source_priority": source["priority"],
                "source_tier": source["tier"],
                "source_send_policy": source["send_policy"],
                "title": item.get("title") or "",
                "url": item.get("url") or "",
                "canonical_url": item.get("url") or None,
                "author": item.get("organization_name"),
                "published_at": _current_utc_iso(),
                "excerpt": excerpt or item.get("title") or "",
                "raw_text": _hackathon_excerpt(
                    item.get("title"),
                    location,
                    item.get("submission_period_dates"),
                    item.get("time_left_to_submission"),
                    prize_amount,
                    ", ".join(themes),
                ),
                "tags": ["Hackathon", "Devpost", *themes],
                "popularity_score": item.get("registrations_count", 0),
                "quality_score": 2.0 if item.get("open_state") == "open" else 1.5,
            }
        )

    return articles


async def fetch_devpost_hackathons() -> list[dict]:
    endpoints = [
        "https://devpost.com/api/hackathons",
        "https://devpost.com/api/hackathons/featured_hackathons",
    ]
    payloads: list[dict] = []

    async with httpx.AsyncClient(
        timeout=20,
        headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"},
    ) as client:
        for endpoint in endpoints:
            try:
                response = await client.get(endpoint)
                response.raise_for_status()
                payload = response.json()
            except Exception:
                continue

            if isinstance(payload, dict):
                payloads.append(payload)

    deduped: dict[str, dict] = {}
    for payload in payloads:
        for article in _parse_devpost_hackathons(payload, {
            "name": "Devpost Hackathons",
            "platform": "devpost",
            "category": "hackathon",
            "tier": 1,
            "priority": 10,
            "send_policy": "always_send_or_queue",
        }):
            key = article.get("url") or article.get("title")
            if key:
                deduped[key] = article

    return list(deduped.values())


def _parse_mlh_events(page_payload: dict, source: dict) -> list[dict]:
    props = page_payload.get("props", {}) if isinstance(page_payload, dict) else {}
    upcoming_events = props.get("upcomingEvents", []) or []
    articles: list[dict] = []

    for event in upcoming_events:
        event_url = event.get("url") or ""
        if event_url and event_url.startswith("/"):
            event_url = urljoin("https://www.mlh.com", event_url)

        location = event.get("location") or event.get("displayed_location", {}).get("location") or ""
        format_type = event.get("formatType") or ""
        date_range = event.get("dateRange") or ""
        status = event.get("status") or "pending"
        custom_fields = event.get("customFields") or {}
        website_url = event.get("websiteUrl") or custom_fields.get("website_url") or ""

        articles.append(
            {
                "source_name": source["name"],
                "source_platform": source["platform"],
                "source_category": source["category"],
                "source_priority": source["priority"],
                "source_tier": source["tier"],
                "source_send_policy": source["send_policy"],
                "title": event.get("name") or "",
                "url": event_url or website_url or "",
                "canonical_url": event_url or website_url or None,
                "author": None,
                "published_at": _current_utc_iso(),
                "excerpt": _hackathon_excerpt(date_range, location, format_type, status),
                "raw_text": _hackathon_excerpt(
                    event.get("name"),
                    date_range,
                    location,
                    format_type,
                    status,
                    website_url,
                ),
                "tags": ["Hackathon", "MLH", format_type, location, status],
                "popularity_score": 100,
                "quality_score": 2.0,
            }
        )

    return articles


async def fetch_mlh_hackathons() -> list[dict]:
    current_year = datetime.utcnow().year
    url = f"https://www.mlh.com/seasons/{current_year}/events"

    async with httpx.AsyncClient(timeout=20, headers={"User-Agent": "Mozilla/5.0"}) as client:
        response = await client.get(url)
        response.raise_for_status()
        html = response.text

    from bs4 import BeautifulSoup

    soup = BeautifulSoup(html, "html.parser")
    for script in soup.find_all("script"):
        text = script.get_text(strip=True)
        if text.startswith('{"component":"EventsListing"'):
            page_payload = json.loads(text)
            source = {
                "name": "MLH Hackathons",
                "platform": "mlh",
                "category": "hackathon",
                "tier": 1,
                "priority": 9,
                "send_policy": "always_send_or_queue",
            }
            return _parse_mlh_events(page_payload, source)

    return []


async def fetch_rss_feed(feed_url: str) -> list[dict]:
    feed = feedparser.parse(feed_url)
    items = []
    for entry in feed.entries:
        items.append(
            {
                "title": entry.get("title"),
                "url": entry.get("link"),
                "canonical_url": entry.get("link"),
                "author": entry.get("author"),
                "published_at": entry.get("published") or entry.get("updated"),
                "excerpt": entry.get("summary", "") or entry.get("description", ""),
                "raw_text": entry.get("summary", "") or entry.get("description", ""),
                "tags": [tag.get("term") for tag in entry.get("tags", []) if tag.get("term")],
            }
        )
    return items


async def fetch_hacker_news_items(limit: int = 20) -> list[dict]:
    async with httpx.AsyncClient(timeout=20, headers={"User-Agent": "Mozilla/5.0"}) as client:
        response = await client.get("https://hacker-news.firebaseio.com/v0/topstories.json")
        response.raise_for_status()
        story_ids = response.json()[:limit]

        async def fetch_story(story_id: int) -> dict | None:
            story_response = await client.get(f"https://hacker-news.firebaseio.com/v0/item/{story_id}.json")
            story_response.raise_for_status()
            story = story_response.json()
            if not story or story.get("type") != "story":
                return None

            published_at = None
            if story.get("time"):
                published_at = datetime.fromtimestamp(story["time"], tz=timezone.utc).isoformat()

            return {
                "title": story.get("title") or "",
                "url": story.get("url") or f"https://news.ycombinator.com/item?id={story_id}",
                "author": story.get("by"),
                "published_at": published_at,
                "excerpt": story.get("text") or story.get("title") or "",
                "raw_text": story.get("text") or story.get("title") or "",
                "popularity_score": story.get("score", 0),
                "quality_score": float(story.get("descendants", 0) or 0),
                "tags": ["Hacker News", "community discussion"],
            }

        results = await asyncio.gather(*(fetch_story(story_id) for story_id in story_ids))
        return [item for item in results if item]


async def fetch_articles_from_sources(
    tier: int | None = None,
    source_kinds: set[str] | None = None,
    exclude_source_kinds: set[str] | None = None,
) -> List[dict]:
    articles: list[dict] = []
    for source in get_allowed_sources(
        tier=tier,
        source_kinds=source_kinds,
        exclude_source_kinds=exclude_source_kinds,
    ):
        source_kind = source.get("source_kind")

        try:
            if source_kind == "yc_blog":
                items = await fetch_yc_blog_articles()
            elif source_kind == "yc_events":
                items = await fetch_yc_hackathons()
            elif source["type"] == "rss":
                feed_url = source.get("feed_url")
                if not feed_url:
                    items = []
                else:
                    items = await fetch_rss_feed(feed_url)
            elif source["type"] == "api" and source.get("source_kind") == "hackernews":
                items = await fetch_hacker_news_items()
            elif source["type"] == "api" and source.get("source_kind") == "devpost_hackathons":
                items = await fetch_devpost_hackathons()
            elif source["type"] == "api" and source.get("source_kind") == "mlh_events":
                items = await fetch_mlh_hackathons()
            else:
                items = []
        except Exception:
            continue

        articles.extend([{**source, **item} for item in items])

    return articles
