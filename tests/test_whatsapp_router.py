import pytest

from app.services.whatsapp_router import parse_whatsapp_command


@pytest.mark.parametrize(
    "text,expected",
    [
        ("summarize 1", {"command": "summarize", "argument": "1"}),
        ("draft post 2", {"command": "draft post", "argument": "2"}),
        ("blog 3", {"command": "blog", "argument": "3"}),
        ("save 4", {"command": "save", "argument": "4"}),
        ("not relevant 5", {"command": "not relevant", "argument": "5"}),
        ("more like 2", {"command": "more like", "argument": "2"}),
        ("unknown command", {"command": "unknown", "argument": None}),
    ],
)
def test_parse_whatsapp_command(text, expected):
    assert parse_whatsapp_command(text) == expected
