from __future__ import annotations

from typing import List

import httpx


async def fetch_api_source(url: str) -> List[dict]:
    """Fetch articles from a JSON API source."""
    async with httpx.AsyncClient(timeout=20, headers={"User-Agent": "Mozilla/5.0"}) as client:
        response = await client.get(url)
        response.raise_for_status()
        payload = response.json()

    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in ("items", "hits", "results", "data"):
            value = payload.get(key)
            if isinstance(value, list):
                return value
    return []
