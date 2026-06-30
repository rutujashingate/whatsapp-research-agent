import hashlib
import hmac
import re
import time
import json

from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.db.session import get_session
from app.services.whatsapp_actions import handle_slack_command
from app.services.whatsapp_sender import send_slack_message

router = APIRouter(prefix="/webhooks")


def _verify_slack_signature(request: Request, body: bytes) -> None:
    if not settings.slack_signing_secret:
        return

    timestamp = request.headers.get("X-Slack-Request-Timestamp", "0")
    signature = request.headers.get("X-Slack-Signature", "")
    if not timestamp.isdigit() or abs(time.time() - int(timestamp)) > 60 * 5:
        raise HTTPException(status_code=400, detail="Stale request")

    basestring = f"v0:{timestamp}:{body.decode('utf-8')}".encode("utf-8")
    computed = "v0=" + hmac.new(
        settings.slack_signing_secret.encode("utf-8"),
        basestring,
        hashlib.sha256,
    ).hexdigest()
    if not hmac.compare_digest(computed, signature):
        raise HTTPException(status_code=401, detail="Invalid signature")


def _extract_slack_event(payload: dict) -> tuple[str | None, str | None, str | None]:
    event = payload.get("event", {})
    if event.get("type") != "message":
        return None, None, None
    if event.get("subtype"):
        return None, None, None
    if not event.get("user") or not event.get("text"):
        return None, None, None
    if settings.slack_bot_user_id and event.get("user") == settings.slack_bot_user_id:
        return None, None, None

    text = event.get("text", "")
    text = re.sub(r"^\s*<@[^>]+>\s*", "", text).strip()
    return event.get("user"), text, event.get("channel")


@router.post("/slack")
async def receive_slack_message(request: Request, session: AsyncSession = Depends(get_session)):
    body = await request.body()
    _verify_slack_signature(request, body)

    payload = json.loads(body.decode("utf-8") or "{}")

    if payload.get("type") == "url_verification":
        return {"challenge": payload.get("challenge")}

    user_id, text, channel_id = _extract_slack_event(payload)
    if not user_id or not text:
        return {"status": "ignored", "payload": payload}

    reply = await handle_slack_command(session, user_id, text)

    if settings.slack_bot_token and channel_id:
        try:
            await send_slack_message(channel_id, reply, thread_ts=payload.get("event", {}).get("thread_ts") or payload.get("event", {}).get("ts"))
        except Exception:
            pass

    return {"status": "ok", "reply": reply}
