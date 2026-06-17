from datetime import datetime, timedelta


def score_article(article: dict, user_preferences: dict[str, float] | None = None) -> float:
    score = article.get("source_priority", 0)
    tags = article.get("tags", []) or []
    if user_preferences:
        for tag in tags:
            score += user_preferences.get(tag, 0)

    published_at = article.get("published_at")
    if published_at:
        try:
            published = datetime.fromisoformat(published_at)
            age = datetime.utcnow() - published
            if age < timedelta(days=1):
                score += 2
            elif age < timedelta(days=7):
                score += 1
        except ValueError:
            pass

    return score
