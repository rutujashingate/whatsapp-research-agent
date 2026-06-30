from __future__ import annotations

from urllib.parse import quote_plus

import httpx


async def search_github_repositories(query: str, limit: int = 5) -> list[dict]:
    if not query.strip():
        return []

    url = (
        "https://api.github.com/search/repositories"
        f"?q={quote_plus(query)}+in:name,description,readme"
        f"&sort=stars&order=desc&per_page={limit}"
    )
    async with httpx.AsyncClient(timeout=20, headers={"Accept": "application/vnd.github+json"}) as client:
        response = await client.get(url)
        response.raise_for_status()
        payload = response.json()

    results = []
    for item in payload.get("items", []):
        results.append(
            {
                "source_name": "GitHub",
                "source_platform": "github",
                "source_category": "repository_search",
                "title": item.get("full_name") or item.get("name"),
                "url": item.get("html_url"),
                "author": item.get("owner", {}).get("login"),
                "published_at": item.get("updated_at"),
                "excerpt": item.get("description") or "",
                "raw_text": item.get("description") or "",
                "popularity_score": item.get("stargazers_count", 0),
                "quality_score": item.get("forks_count", 0),
                "tags": ["GitHub", "open-source AI"],
            }
        )
    return results


async def search_hacker_news(query: str, limit: int = 5) -> list[dict]:
    if not query.strip():
        return []

    url = (
        "https://hn.algolia.com/api/v1/search_by_date"
        f"?query={quote_plus(query)}&tags=story&hitsPerPage={limit}"
    )
    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.get(url)
        response.raise_for_status()
        payload = response.json()

    results = []
    for item in payload.get("hits", []):
        results.append(
            {
                "source_name": "Hacker News",
                "source_platform": "hackernews",
                "source_category": "developer_discussion",
                "title": item.get("title") or item.get("story_title") or "",
                "url": item.get("url") or item.get("story_url") or f"https://news.ycombinator.com/item?id={item.get('objectID')}",
                "author": item.get("author"),
                "published_at": item.get("created_at"),
                "excerpt": item.get("comment_text") or item.get("title") or "",
                "raw_text": item.get("comment_text") or item.get("title") or "",
                "popularity_score": item.get("points", 0),
                "quality_score": item.get("num_comments", 0),
                "tags": ["Hacker News", "community discussion"],
            }
        )
    return results


async def search_live_sources(query: str, limit: int = 10) -> list[dict]:
    half_limit = max(1, limit // 2)
    results: list[dict] = []
    try:
        results.extend(await search_github_repositories(query, limit=half_limit))
    except Exception:
        pass

    try:
        results.extend(await search_hacker_news(query, limit=half_limit))
    except Exception:
        pass

    return results[:limit]
