from collections import defaultdict

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import Feedback, UserPreference, Article
from app.services.vector_utils import embed_text


async def _get_or_create_preference(session: AsyncSession, user_id: int, topic: str) -> UserPreference:
    result = await session.execute(
        select(UserPreference).where(
            UserPreference.user_id == user_id,
            UserPreference.topic == topic,
        )
    )
    preference = result.scalar_one_or_none()
    if preference:
        return preference

    preference = UserPreference(
        user_id=user_id,
        topic=topic,
        weight=1.0,
    )
    session.add(preference)
    await session.flush()
    return preference


def _topics_from_article(article: Article | dict) -> list[str]:
    topics: list[str] = []
    if isinstance(article, dict):
        raw_topics = article.get("tags") or []
        topic = article.get("topic")
        company = article.get("company")
    else:
        raw_topics = article.tags or []
        topic = article.topic
        company = article.company

    for value in [topic, company, *raw_topics]:
        if value and value not in topics:
            topics.append(value)
    return topics


async def record_feedback(
    session: AsyncSession,
    user_id: int,
    article: Article | dict,
    action: str,
    feedback_text: str | None = None,
) -> Feedback:
    article_id = article["id"] if isinstance(article, dict) else article.id
    cluster_id = article.get("cluster_id") if isinstance(article, dict) else None

    feedback = Feedback(
        user_id=user_id,
        article_id=article_id,
        cluster_id=cluster_id,
        action=action,
        feedback_text=feedback_text,
    )
    session.add(feedback)

    delta = 0.2 if action in {"save", "more like"} else -0.3 if action == "not relevant" else 0.0
    for topic in _topics_from_article(article):
        preference = await _get_or_create_preference(session, user_id, topic)
        preference.weight = max(0.0, preference.weight + delta)
        if isinstance(article, dict):
            embedding_source = article.get("title", "")
            if article.get("summary"):
                embedding_source = f"{embedding_source} {article['summary']}"
            preference.embedding = embed_text(embedding_source)

    await session.commit()
    await session.refresh(feedback)
    return feedback


async def get_user_preferences(session: AsyncSession, user_id: int) -> dict[str, float]:
    result = await session.execute(select(UserPreference).where(UserPreference.user_id == user_id))
    preferences = result.scalars().all()
    return {preference.topic: preference.weight for preference in preferences}
