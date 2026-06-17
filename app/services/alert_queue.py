from datetime import datetime
from typing import List

from sqlalchemy import select, or_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db.models import AlertQueue


def _build_alert_query(user_id: int | None = None):
    query = select(AlertQueue).options(selectinload(AlertQueue.article))
    query = query.where(
        AlertQueue.status == "queued",
        or_(AlertQueue.send_after.is_(None), AlertQueue.send_after <= datetime.utcnow()),
    )
    if user_id is not None:
        query = query.where(AlertQueue.user_id == user_id)
    query = query.order_by(
        AlertQueue.priority_level.desc(),
        AlertQueue.alert_score.desc(),
        AlertQueue.created_at.asc(),
    )
    return query


async def enqueue_article(
    session: AsyncSession,
    user_id: int,
    article_id: int,
    score: float,
    priority_level: int = 1,
    send_after: datetime | None = None,
    reason: str | None = None,
):
    alert = AlertQueue(
        user_id=user_id,
        article_id=article_id,
        priority_level=priority_level,
        alert_score=score,
        send_after=send_after,
        reason=reason,
        status="queued",
    )
    session.add(alert)
    await session.commit()
    await session.refresh(alert)
    return alert


async def get_pending_alerts(session: AsyncSession, user_id: int | None = None) -> List[AlertQueue]:
    result = await session.execute(_build_alert_query(user_id))
    return result.scalars().all()
