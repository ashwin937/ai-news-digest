"""
Pulls recent entries from a list of RSS/Atom feeds.

Feed URLs go stale — sites change platforms, rename paths, whatever.
A single bad feed shouldn't take down the whole digest, so every feed
is fetched independently and a failure just gets logged and skipped.
"""

import logging
from datetime import datetime, timezone
from time import mktime

import feedparser

logger = logging.getLogger("digest.feeds")


def _entry_published(entry) -> datetime | None:
    parsed = entry.get("published_parsed") or entry.get("updated_parsed")
    if not parsed:
        return None
    return datetime.fromtimestamp(mktime(parsed), tz=timezone.utc)


def fetch_feed_items(url: str, max_items: int, max_age_hours: int) -> list[dict]:
    """Returns up to max_items recent entries from a single feed. Never
    raises -- a broken/unreachable feed just yields an empty list."""
    try:
        parsed_feed = feedparser.parse(url)
    except Exception as exc:  # feedparser is usually forgiving, but network errors can still surface
        logger.warning("Could not fetch feed %s: %s", url, exc)
        return []

    if getattr(parsed_feed, "bozo", False) and not parsed_feed.entries:
        logger.warning("Feed %s looks broken (%s) and returned no entries, skipping", url, parsed_feed.bozo_exception)
        return []

    feed_title = parsed_feed.feed.get("title", url)
    cutoff = datetime.now(timezone.utc).timestamp() - (max_age_hours * 3600)

    items = []
    for entry in parsed_feed.entries:
        published = _entry_published(entry)
        if published and published.timestamp() < cutoff:
            continue

        items.append(
            {
                "feed_title": feed_title,
                "title": entry.get("title", "Untitled"),
                "link": entry.get("link", ""),
                "published": published,
            }
        )
        if len(items) >= max_items:
            break

    return items


def fetch_all_feed_items(feed_urls: list[str], max_items: int, max_age_hours: int) -> list[dict]:
    all_items = []
    for url in feed_urls:
        all_items.extend(fetch_feed_items(url, max_items=max_items, max_age_hours=max_age_hours))
    return all_items
