from __future__ import annotations

from typing import Optional

from bs4 import BeautifulSoup

from app.services.article_extractor import fetch_public_page as fetch_public_html


async def fetch_public_page(url: str) -> Optional[str]:
    """Fetch a public page and return raw HTML."""
    return await fetch_public_html(url)


async def fetch_page_text(url: str) -> Optional[str]:
    """Fetch a public page and return cleaned text."""
    raw_html = await fetch_public_html(url)
    if not raw_html:
        return None

    soup = BeautifulSoup(raw_html, "html.parser")
    return " ".join(soup.get_text(" ", strip=True).split())
