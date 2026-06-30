import httpx

from app.config import settings


async def send_slack_message(recipient_id: str, message: str, thread_ts: str | None = None) -> dict:
    if not settings.slack_bot_token:
        raise RuntimeError("slack_bot_token_missing")

    async with httpx.AsyncClient(timeout=20) as client:
        channel_id = recipient_id
        if recipient_id.startswith(("U", "W")):
            open_response = await client.post(
                "https://slack.com/api/conversations.open",
                headers={"Authorization": f"Bearer {settings.slack_bot_token}"},
                json={"users": recipient_id},
            )
            open_response.raise_for_status()
            open_payload = open_response.json()
            if not open_payload.get("ok"):
                raise RuntimeError(open_payload.get("error") or "slack_conversations_open_failed")
            if open_payload.get("ok") and open_payload.get("channel", {}).get("id"):
                channel_id = open_payload["channel"]["id"]

        payload = {
            "channel": channel_id,
            "text": message,
        }
        if thread_ts:
            payload["thread_ts"] = thread_ts

        response = await client.post(
            "https://slack.com/api/chat.postMessage",
            json=payload,
            headers={"Authorization": f"Bearer {settings.slack_bot_token}"},
        )
        response.raise_for_status()
        payload = response.json()
        if not payload.get("ok"):
            raise RuntimeError(payload.get("error") or "slack_chat_post_failed")
        return payload


async def send_whatsapp_message(phone_number: str, message: str) -> dict:
    return await send_slack_message(phone_number, message)
