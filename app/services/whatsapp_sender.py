import httpx

from app.config import settings


async def send_whatsapp_message(phone_number: str, message: str) -> dict:
    url = f"https://graph.facebook.com/v17.0/{settings.whatsapp_phone_number_id}/messages"
    payload = {
        "messaging_product": "whatsapp",
        "to": phone_number,
        "type": "text",
        "text": {"body": message},
    }

    async with httpx.AsyncClient(timeout=20) as client:
        response = await client.post(url, json=payload, headers={
            "Authorization": f"Bearer {settings.whatsapp_access_token}",
        })
        response.raise_for_status()
        return response.json()
