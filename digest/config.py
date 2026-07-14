"""
Settings for the daily digest. Same log-mode philosophy as capo-agents:
nothing crashes for missing keys, it just logs what it would have sent.
"""

import os
from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict

# Best-guess RSS feeds for AI engineering / agentic AI news. Feed URLs
# drift over time and some of these are educated guesses rather than
# hand-verified — that's fine, feeds.py skips a dead one instead of
# failing the whole run. If you notice one's gone stale, swap it here.
DEFAULT_FEED_URLS = [
    "https://simonwillison.net/atom/everything/",
    "https://www.latent.space/feed",
    "https://openai.com/news/rss.xml",
    "https://huggingface.co/blog/feed.xml",
    "https://www.marktechpost.com/feed/",
]
# Note: LangChain's blog migrated off its old platform and no longer
# publishes RSS, and Anthropic's news page has never had an official
# RSS feed -- both confirmed by search rather than guessed twice. The
# Claude search-fallback step is what actually catches LangChain/
# Anthropic announcements now, since there's no feed to pull from.


class Settings(BaseSettings):
    twilio_account_sid: str = os.getenv("TWILIO_ACCOUNT_SID", "")
    twilio_auth_token: str = os.getenv("TWILIO_AUTH_TOKEN", "")
    twilio_whatsapp_from: str = os.getenv("TWILIO_WHATSAPP_FROM", "")

    recipient_whatsapp_number: str = os.getenv("RECIPIENT_WHATSAPP_NUMBER", "")

    anthropic_api_key: str = os.getenv("ANTHROPIC_API_KEY", "")

    feed_urls_raw: str = os.getenv("FEED_URLS", "")  # comma-separated override
    max_items_per_feed: int = int(os.getenv("MAX_ITEMS_PER_FEED", "3"))
    max_feed_age_hours: int = int(os.getenv("MAX_FEED_AGE_HOURS", "36"))

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    @property
    def feed_urls(self) -> list[str]:
        if self.feed_urls_raw.strip():
            return [u.strip() for u in self.feed_urls_raw.split(",") if u.strip()]
        return DEFAULT_FEED_URLS


@lru_cache
def get_settings() -> Settings:
    return Settings()


def twilio_configured() -> bool:
    s = get_settings()
    return bool(s.twilio_account_sid and s.twilio_auth_token and s.twilio_whatsapp_from)


def anthropic_configured() -> bool:
    return bool(get_settings().anthropic_api_key)
