from __future__ import annotations

from typing import Optional

import httpx


async def fetch_public_page(url: str) -> Optional[str]:
    """Fetch a public page and return raw HTML."""
    async with httpx.AsyncClient(timeout=20, headers={"User-Agent": "Mozilla/5.0"}) as client:
        response = await client.get(url)
        response.raise_for_status()
        return response.text
