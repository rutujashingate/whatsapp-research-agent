from fastapi import APIRouter, Request, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.db.session import get_session
from app.services.whatsapp_router import handle_whatsapp_command
from app.services.whatsapp_sender import send_whatsapp_message

router = APIRouter(prefix="/webhooks")


def _extract_whatsapp_text(payload: dict) -> tuple[str | None, str | None]:
    entry = payload.get("entry", [])
    if not entry:
        return None, None
    changes = entry[0].get("changes", [])
    if not changes:
        return None, None
    value = changes[0].get("value", {})
    messages = value.get("messages", [])
    if not messages:
        return None, None
    message = messages[0]
    from_number = message.get("from")
    text = message.get("text", {}).get("body")
    return from_number, text


@router.get("/whatsapp")
async def verify_whatsapp_webhook(request: Request):
    mode = request.query_params.get("hub.mode")
    verify_token = request.query_params.get("hub.verify_token")
    challenge = request.query_params.get("hub.challenge")

    if mode == "subscribe" and verify_token == settings.whatsapp_verify_token:
        return int(challenge)

    raise HTTPException(status_code=400, detail="Invalid verification token")


@router.post("/whatsapp")
async def receive_whatsapp_message(payload: dict, session: AsyncSession = Depends(get_session)):
    phone_number, text = _extract_whatsapp_text(payload)
    if not phone_number or not text:
        return {"status": "ignored", "payload": payload}

    reply = await handle_whatsapp_command(phone_number, text)

    if settings.whatsapp_access_token and settings.whatsapp_phone_number_id:
        try:
            await send_whatsapp_message(phone_number, reply)
        except Exception:
            pass

    return {"status": "ok", "reply": reply}
