from app.services.article_cleaner import normalize_url


def is_duplicate(article_a: dict, article_b: dict) -> bool:
    return normalize_url(article_a["url"]) == normalize_url(article_b["url"])


def dedupe_articles(articles: list[dict]) -> list[dict]:
    seen = set()
    unique = []
    for article in articles:
        key = normalize_url(article["url"])
        if key in seen:
            continue
        seen.add(key)
        unique.append(article)
    return unique
