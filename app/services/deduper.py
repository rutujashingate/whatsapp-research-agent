from app.services.article_cleaner import normalize_url


def is_duplicate(article_a: dict, article_b: dict) -> bool:
    left_url = normalize_url(article_a.get("url"))
    right_url = normalize_url(article_b.get("url"))
    if left_url and right_url and left_url == right_url:
        return True

    left_canonical = normalize_url(article_a.get("canonical_url"))
    right_canonical = normalize_url(article_b.get("canonical_url"))
    if left_canonical and right_canonical and left_canonical == right_canonical:
        return True

    left_hash = article_a.get("content_hash")
    right_hash = article_b.get("content_hash")
    return bool(left_hash and right_hash and left_hash == right_hash)


def dedupe_articles(articles: list[dict]) -> list[dict]:
    seen = set()
    unique = []
    for article in articles:
        key = normalize_url(article.get("url"))
        if not key:
            key = article.get("content_hash") or normalize_url(article.get("canonical_url"))
        if not key:
            key = article.get("title", "").strip().lower()
        if key in seen:
            continue
        seen.add(key)
        unique.append(article)
    return unique
