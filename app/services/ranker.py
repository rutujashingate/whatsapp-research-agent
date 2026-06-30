from datetime import datetime, timedelta, timezone
from typing import Iterable

from app.services.vector_utils import cosine_similarity, embed_text


def _parse_datetime(value) -> datetime | None:
    if isinstance(value, datetime):
        if value.tzinfo is not None:
            return value.astimezone(timezone.utc).replace(tzinfo=None)
        return value
    if not value:
        return None
    if isinstance(value, str):
        try:
            parsed = datetime.fromisoformat(value)
            if parsed.tzinfo is not None:
                return parsed.astimezone(timezone.utc).replace(tzinfo=None)
            return parsed
        except ValueError:
            return None
    return None


def score_article(article: dict, user_preferences: dict[str, float] | None = None) -> float:
    score = float(article.get("source_priority", 0) or 0)

    popularity_score = article.get("popularity_score")
    if popularity_score is not None:
        score += float(popularity_score) / 10.0

    quality_score = article.get("quality_score")
    if quality_score is not None:
        score += float(quality_score) / 2.0

    semantic_score = article.get("semantic_score")
    if semantic_score is not None:
        score += float(semantic_score) * 4.0

    tags = article.get("tags", []) or []
    if user_preferences:
        for tag in tags:
            score += float(user_preferences.get(tag, 0))

    published_at = _parse_datetime(article.get("published_at"))
    if published_at:
        age = datetime.utcnow() - published_at
        if age < timedelta(hours=6):
            score += 3
        elif age < timedelta(days=1):
            score += 2
        elif age < timedelta(days=7):
            score += 1

    if article.get("duplicate_penalty"):
        score -= float(article["duplicate_penalty"])

    if article.get("low_quality_penalty"):
        score -= float(article["low_quality_penalty"])

    return round(score, 3)


def similarity_score(left_text: str | None, right_text: str | None) -> float:
    if not left_text or not right_text:
        return 0.0
    return cosine_similarity(embed_text(left_text), embed_text(right_text))
