from readability import Document
import httpx


async def fetch_page_text(url: str) -> str | None:
    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.get(url)
        response.raise_for_status()
        doc = Document(response.text)
        return doc.summary()
