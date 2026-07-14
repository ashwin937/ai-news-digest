from unittest.mock import MagicMock, patch

from digest.send import MAX_MESSAGE_CHARS, send_digest


def test_log_mode_when_twilio_unconfigured(monkeypatch):
    monkeypatch.delenv("TWILIO_ACCOUNT_SID", raising=False)
    monkeypatch.setenv("RECIPIENT_WHATSAPP_NUMBER", "whatsapp:+919786686928")

    result = send_digest("hello digest")

    assert result["sent"] is False
    assert result["reason"] == "log_mode"


def test_skips_with_no_recipient_configured(monkeypatch):
    monkeypatch.delenv("RECIPIENT_WHATSAPP_NUMBER", raising=False)

    result = send_digest("hello digest")

    assert result["sent"] is False
    assert result["reason"] == "no_recipient_number"


def test_sends_when_configured(monkeypatch):
    monkeypatch.setenv("TWILIO_ACCOUNT_SID", "ACxxxx")
    monkeypatch.setenv("TWILIO_AUTH_TOKEN", "token")
    monkeypatch.setenv("TWILIO_WHATSAPP_FROM", "whatsapp:+14155238886")
    monkeypatch.setenv("RECIPIENT_WHATSAPP_NUMBER", "whatsapp:+919786686928")

    fake_message = MagicMock(sid="SM123")
    with patch("digest.send.TwilioClient") as MockClient:
        MockClient.return_value.messages.create.return_value = fake_message
        result = send_digest("hello digest")

    assert result["sent"] is True
    assert result["sid"] == "SM123"


def test_truncates_overly_long_messages(monkeypatch):
    monkeypatch.delenv("TWILIO_ACCOUNT_SID", raising=False)
    monkeypatch.setenv("RECIPIENT_WHATSAPP_NUMBER", "whatsapp:+919786686928")

    huge_message = "x" * (MAX_MESSAGE_CHARS + 500)
    result = send_digest(huge_message)

    assert len(result["body"]) <= MAX_MESSAGE_CHARS
    assert result["body"].endswith("(truncated)")
