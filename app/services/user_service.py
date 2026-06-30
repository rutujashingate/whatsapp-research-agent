from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User


async def get_user_by_slack_id(session: AsyncSession, slack_user_id: str) -> User | None:
    result = await session.execute(select(User).where(User.phone_number == slack_user_id))
    return result.scalar_one_or_none()


async def ensure_user_by_slack_id(
    session: AsyncSession,
    slack_user_id: str,
    name: str | None = None,
    timezone: str = "UTC",
) -> User:
    user = await get_user_by_slack_id(session, slack_user_id)
    if user:
        return user

    user = User(
        name=name or slack_user_id,
        phone_number=slack_user_id,
        timezone=timezone,
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return user


async def get_user_by_phone(session: AsyncSession, phone_number: str) -> User | None:
    return await get_user_by_slack_id(session, phone_number)


async def ensure_user_by_phone(
    session: AsyncSession,
    phone_number: str,
    name: str | None = None,
    timezone: str = "UTC",
) -> User:
    return await ensure_user_by_slack_id(session, phone_number, name=name, timezone=timezone)
