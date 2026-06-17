from typing import List

from app.services.rss_fetcher import fetch_rss_feed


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
        "url": "https://openai.com/blog/rss"
    },
    {
        "name": "Hacker News",
        "platform": "hackernews",
        "type": "api",
        "category": "developer_discussion",
        "tier": 2,
        "priority": 9,
        "check_frequency_minutes": 15,
        "send_policy": "send_if_related",
        "enabled": True,
        "url": "https://hacker-news.firebaseio.com/v0/topstories.json"
    },
]


async def fetch_articles_from_sources(tier: int | None = None) -> List[dict]:
    articles = []
    for source in SOURCE_CONFIG:
        if not source["enabled"]:
            continue
        if tier is not None and source.get("tier") != tier:
            continue

        if source["type"] == "rss":
            try:
                items = await fetch_rss_feed(source["url"])
                articles.extend([{
                    "source_name": source["name"],
                    "source_platform": source["platform"],
                    "source_category": source["category"],
                    "source_priority": source["priority"],
                    "source_tier": source["tier"],
                    "source_send_policy": source["send_policy"],
                    **item
                } for item in items])
            except Exception:
                continue
        else:
            continue

    return articles
