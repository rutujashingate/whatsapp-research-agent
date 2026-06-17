from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User
from app.db.session import get_session

router = APIRouter(prefix="/users")


class NewUser(BaseModel):
    name: str
    phone_number: str
    timezone: Optional[str] = "UTC"
    alert_limit_per_hour: Optional[int] = 10
    default_digest_time: Optional[str] = "08:00"


@router.post("/")
async def create_user(payload: NewUser, session: AsyncSession = Depends(get_session)):
    existing = await session.execute(
        User.__table__.select().where(User.phone_number == payload.phone_number)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="User already exists")

    user = User(
        name=payload.name,
        phone_number=payload.phone_number,
        timezone=payload.timezone,
        alert_limit_per_hour=payload.alert_limit_per_hour,
        default_digest_time=payload.default_digest_time,
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return {"user_id": user.id, "name": user.name}


@router.get("/{user_id}")
async def get_user(user_id: int, session: AsyncSession = Depends(get_session)):
    user = await session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {
        "id": user.id,
        "name": user.name,
        "phone_number": user.phone_number,
        "timezone": user.timezone,
        "alert_limit_per_hour": user.alert_limit_per_hour,
        "default_digest_time": user.default_digest_time,
    }
