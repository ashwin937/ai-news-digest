from types import SimpleNamespace
from unittest.mock import MagicMock, patch

from digest.search_fallback import fetch_search_highlights


def test_returns_none_when_anthropic_unconfigured(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)

    result = fetch_search_highlights()

    assert result is None


def test_returns_text_from_response(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test")

    fake_response = SimpleNamespace(
        content=[
            SimpleNamespace(type="tool_use", text=None),
            SimpleNamespace(type="text", text="- Something notable happened today"),
        ]
    )

    with patch("digest.search_fallback.anthropic.Anthropic") as MockAnthropic:
        MockAnthropic.return_value.messages.create.return_value = fake_response
        result = fetch_search_highlights()

    assert result == "- Something notable happened today"


def test_returns_none_when_nothing_notable(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test")

    fake_response = SimpleNamespace(content=[SimpleNamespace(type="text", text="NOTHING_NOTABLE")])

    with patch("digest.search_fallback.anthropic.Anthropic") as MockAnthropic:
        MockAnthropic.return_value.messages.create.return_value = fake_response
        result = fetch_search_highlights()

    assert result is None


def test_api_error_does_not_crash_and_returns_none(monkeypatch):
    """A billing issue, rate limit, or any other API error should never
    take down the whole digest -- the caller still has RSS items to send."""
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test")

    import anthropic

    fake_response = MagicMock(status_code=400)
    api_error = anthropic.APIError("credit balance too low", request=MagicMock(), body=None)

    with patch("digest.search_fallback.anthropic.Anthropic") as MockAnthropic:
        MockAnthropic.return_value.messages.create.side_effect = api_error
        result = fetch_search_highlights()

    assert result is None
