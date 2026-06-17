from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.session import get_session
from app.services.alert_queue import get_pending_alerts

router = APIRouter(prefix="/alerts")


@router.get("/queue")
async def get_alert_queue(user_id: int, session: AsyncSession = Depends(get_session)):
    alerts = await get_pending_alerts(session, user_id)
    return {"queue": [
        {
            "id": alert.id,
            "article_id": alert.article_id,
            "priority_level": alert.priority_level,
            "alert_score": alert.alert_score,
            "send_after": alert.send_after,
            "reason": alert.reason,
            "created_at": alert.created_at,
        }
        for alert in alerts
    ]}
