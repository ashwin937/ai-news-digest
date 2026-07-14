"""
The RSS feeds cover known sources, but they miss anything from
Twitter/X, Discord, Reddit, or a source we haven't listed. Rather than
build a separate search API integration, we ask Claude to do a live
web search itself (server-side web_search tool) and hand back a short
plain-text summary of anything genuinely new. This runs once a day, so
cost is negligible.
"""

import logging

import anthropic

from digest.config import anthropic_configured, get_settings

logger = logging.getLogger("digest.search_fallback")

PROMPT = (
    "Search the web for the most notable news from the last 24-36 hours in "
    "agentic AI and AI engineering -- things like new agent frameworks, "
    "LLM releases, notable benchmarks, or widely-discussed posts from "
    "practitioners. Skip anything you're not confident is genuinely recent. "
    "Reply with 3-5 short bullet points, each one line, plain text, no "
    "markdown headers. Each bullet should be a fact plus why it matters, "
    "not a quote. If nothing notable turned up, reply with exactly: "
    "NOTHING_NOTABLE"
)


def fetch_search_highlights() -> str | None:
    """Returns a short plain-text block of bullets, or None if skipped/empty."""
    if not anthropic_configured():
        logger.info("[LOG-MODE] Would have run a web search for AI news highlights")
        return None

    settings = get_settings()
    client = anthropic.Anthropic(api_key=settings.anthropic_api_key)

    try:
        response = client.messages.create(
            model="claude-sonnet-5",
            max_tokens=1000,
            tools=[{"type": "web_search_20250305", "name": "web_search"}],
            messages=[{"role": "user", "content": PROMPT}],
        )
    except anthropic.APIError as exc:
        # Billing issues, rate limits, transient API errors, etc. should
        # never take down the whole digest -- we still have the RSS
        # items, so just skip this section and log why.
        logger.warning("Search fallback failed, skipping this section: %s", exc)
        return None

    text = "\n".join(block.text for block in response.content if block.type == "text").strip()

    if not text or "NOTHING_NOTABLE" in text:
        return None
    return text
