async def summarize_article(article: dict) -> dict:
    title = article.get("title")
    excerpt = article.get("excerpt") or article.get("raw_text", "")[:300]
    return {
        "summary": f"{title}: {excerpt[:250]}",
        "why_it_matters": "This article looks relevant to AI and tech updates.",
    }
