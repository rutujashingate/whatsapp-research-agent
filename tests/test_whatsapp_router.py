import pytest

from app.services.whatsapp_router import parse_command


@pytest.mark.parametrize(
    "text,expected",
    [
        ("summarize 1", {"command": "summarize", "argument": "1"}),
        ("draft post 2", {"command": "draft post", "argument": "2"}),
        ("blog 3", {"command": "blog", "argument": "3"}),
        ("save 4", {"command": "save", "argument": "4"}),
        ("not relevant 5", {"command": "not relevant", "argument": "5"}),
        ("more like 2", {"command": "more like", "argument": "2"}),
        ("latest Anthropic", {"command": "latest", "argument": "Anthropic"}),
        ("show related 1", {"command": "show related", "argument": "1"}),
        ("settings", {"command": "settings", "argument": ""}),
        ("unknown command", {"command": "unknown", "argument": None}),
    ],
)
def test_parse_command(text, expected):
    assert parse_command(text) == expected
