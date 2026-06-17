import feedparser


async def fetch_rss_feed(url: str) -> list[dict]:
    feed = feedparser.parse(url)
    items = []
    for entry in feed.entries:
        items.append({
            "title": entry.get("title"),
            "url": entry.get("link"),
            "author": entry.get("author"),
            "published_at": entry.get("published"),
            "excerpt": entry.get("summary", ""),
        })
    return items
