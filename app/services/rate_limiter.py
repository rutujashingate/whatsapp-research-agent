from datetime import datetime
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import HourlySendCounter


async def can_send_more(session: AsyncSession, user_id: int, limit: int, hour_start: datetime) -> bool:
    stmt = select(HourlySendCounter).where(
        HourlySendCounter.user_id == user_id,
        HourlySendCounter.hour_start == hour_start,
    )
    result = await session.execute(stmt)
    counter = result.scalar_one_or_none()
    if counter is None:
        return True
    return counter.sent_count < min(counter.limit_count, limit)


async def increment_send_count(session: AsyncSession, user_id: int, hour_start: datetime, limit: int) -> HourlySendCounter:
    from app.db.models import HourlySendCounter

    stmt = select(HourlySendCounter).where(
        HourlySendCounter.user_id == user_id,
        HourlySendCounter.hour_start == hour_start,
    )
    result = await session.execute(stmt)
    counter = result.scalar_one_or_none()
    if counter is None:
        counter = HourlySendCounter(
            user_id=user_id,
            hour_start=hour_start,
            sent_count=1,
            limit_count=limit,
        )
        session.add(counter)
    else:
        counter.sent_count += 1
    await session.commit()
    await session.refresh(counter)
    return counter
