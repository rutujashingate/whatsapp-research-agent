from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import User
from app.db.session import get_session

router = APIRouter(prefix="/settings")


@router.get("/")
async def get_settings(user_id: int, session: AsyncSession = Depends(get_session)):
    user = await session.get(User, user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {
        "settings": {
            "alert_limit_per_hour": user.alert_limit_per_hour,
            "default_digest_time": user.default_digest_time,
            "timezone": user.timezone,
        }
    }
