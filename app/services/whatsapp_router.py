from typing import Optional


COMMANDS = [
    "show related",
    "draft post",
    "not relevant",
    "more like",
    "less like",
    "summarize",
    "latest",
    "blog",
    "save",
    "settings",
]


def parse_command(text: str) -> dict[str, Optional[str]]:
    original = text.strip()
    normalized = original.lower()
    for command in COMMANDS:
        if normalized.startswith(command):
            remainder = original[len(command):].strip()
            return {"command": command, "argument": remainder}
    return {"command": "unknown", "argument": None}


def parse_whatsapp_command(text: str) -> dict[str, Optional[str]]:
    return parse_command(text)
