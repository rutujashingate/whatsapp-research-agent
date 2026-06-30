from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.models import AlertQueue, Article, SentAlert, User
from app.services.alert_queue import get_pending_alerts
from app.services.rate_limiter import can_send_more, increment_send_count
from app.services.whatsapp_sender import send_slack_message


def _current_hour_start() -> datetime:
    return datetime.utcnow().replace(minute=0, second=0, microsecond=0)


async def run_process_alert_queue(session: AsyncSession):
    hour_start = _current_hour_start()
    users_result = await session.execute(select(User))
    users = users_result.scalars().all()

    for user in users:
        limit = user.alert_limit_per_hour
        pending_alerts = await get_pending_alerts(session, user.id)

        for alert in pending_alerts:
            if alert.expires_at and alert.expires_at <= datetime.utcnow():
                alert.status = "expired"
                await session.commit()
                continue

            if not await can_send_more(session, user.id, limit, hour_start):
                alert.send_after = hour_start + timedelta(hours=1)
                alert.status = "queued"
                await session.commit()
                continue

            article = await session.get(Article, alert.article_id)
            if article is None:
                alert.status = "failed"
                alert.reason = "article_missing"
                await session.commit()
                continue

            message = (
                f"New update:\n\n{article.title}\n\n"
                f"Why it matters:\n{article.why_it_matters or 'A short summary is coming.'}\n\n"
                f"Link:\n{article.url}"
            )
            try:
                result = await send_slack_message(user.phone_number, message)
                alert.status = "sent"
                alert.sent_at = datetime.utcnow()
                sent_alert = SentAlert(
                    user_id=user.id,
                    article_id=article.id,
                    cluster_id=alert.cluster_id,
                    sent_at=datetime.utcnow(),
                    whatsapp_message_id=result.get("ts") if isinstance(result, dict) else None,
                    alert_type="automatic",
                )
                session.add(sent_alert)
                await increment_send_count(session, user.id, hour_start, limit)
            except Exception:
                alert.status = "failed"
                alert.reason = "send_failed"
            await session.commit()
