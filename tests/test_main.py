from unittest.mock import patch

import main


def test_run_sends_when_there_is_content(monkeypatch):
    monkeypatch.delenv("TWILIO_ACCOUNT_SID", raising=False)
    monkeypatch.setenv("RECIPIENT_WHATSAPP_NUMBER", "whatsapp:+919786686928")

    fake_items = [{"feed_title": "Test Feed", "title": "A story", "link": "https://x.com", "published": None}]

    with patch("main.fetch_all_feed_items", return_value=fake_items), patch(
        "main.fetch_search_highlights", return_value=None
    ):
        result = main.run()

    assert result["sent"] is False  # log-mode, since no real Twilio creds
    assert result["reason"] == "log_mode"


def test_run_skips_send_when_nothing_notable(monkeypatch):
    monkeypatch.setenv("RECIPIENT_WHATSAPP_NUMBER", "whatsapp:+919786686928")

    with patch("main.fetch_all_feed_items", return_value=[]), patch(
        "main.fetch_search_highlights", return_value=None
    ):
        result = main.run()

    assert result == {"sent": False, "reason": "nothing_notable"}
