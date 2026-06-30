from app.services.article_cleaner import normalize_title, strip_html


def _build_why_it_matters(article: dict) -> str:
    source_name = article.get("source_name") or "this source"
    topic = article.get("topic")
    tags = article.get("tags") or []
    if topic:
        return f"Useful if you follow {topic} or work with {source_name}."
    if tags:
        return f"Useful if you care about {tags[0]} and updates from {source_name}."
    return f"Useful if you track updates from {source_name}."


async def summarize_article(article: dict) -> dict:
    title = normalize_title(article.get("title", ""))
    excerpt = strip_html(article.get("excerpt") or article.get("raw_text") or article.get("summary") or "")
    summary = article.get("summary")
    if not summary:
        if excerpt:
            summary = f"{title}: {excerpt[:280]}".strip(": ")
        else:
            summary = title or "No summary available."

    return {
        "summary": summary[:600],
        "why_it_matters": article.get("why_it_matters") or _build_why_it_matters(article),
    }
