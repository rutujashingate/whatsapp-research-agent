from typing import Optional

from app.services.summarizer import summarize_article
from app.services.whatsapp_sender import send_whatsapp_message


COMMANDS = ["summarize", "draft post", "blog", "save", "not relevant", "more like", "less like"]


def parse_whatsapp_command(text: str) -> dict[str, Optional[str]]:
    normalized = text.strip().lower()
    for command in COMMANDS:
        if normalized.startswith(command):
            remainder = normalized[len(command):].strip()
            return {"command": command, "argument": remainder}
    return {"command": "unknown", "argument": None}


async def handle_whatsapp_command(phone_number: str, text: str) -> str:
    parsed = parse_whatsapp_command(text)
    if parsed["command"] == "summarize":
        return "I can summarize that article once the digest is loaded."
    if parsed["command"] == "draft post":
        return "I can draft a LinkedIn post once the article is selected."
    if parsed["command"] == "blog":
        return "I can draft a short blog once the article is selected."
    if parsed["command"] == "save":
        return "Okay, I saved that article for you."
    if parsed["command"] == "not relevant":
        return "Got it. I’ll show fewer articles like that."
    if parsed["command"] == "more like":
        return "I’ll show more articles like that."
    if parsed["command"] == "less like":
        return "I’ll show fewer articles like that."
    return "I didn’t get that. Try: summarize 1, draft post 2, blog 3, save 4, not relevant 5."
