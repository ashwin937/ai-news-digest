"""
Turns raw feed items + search highlights into one WhatsApp-ready message.

WhatsApp technically allows long messages, but nobody wants to read a
wall of text on their phone at 9am -- so this dedupes by title, caps
the total item count, and keeps each line short.
"""

from datetime import datetime, timezone

MAX_TOTAL_ITEMS = 12


def _dedupe(items: list[dict]) -> list[dict]:
    seen_titles = set()
    deduped = []
    for item in items:
        key = item["title"].strip().lower()
        if key in seen_titles:
            continue
        seen_titles.add(key)
        deduped.append(item)
    return deduped


def compose_digest(feed_items: list[dict], search_highlights: str | None) -> str | None:
    """Returns the message text, or None if there's genuinely nothing to send."""
    feed_items = _dedupe(feed_items)[:MAX_TOTAL_ITEMS]

    if not feed_items and not search_highlights:
        return None

    today = datetime.now(timezone.utc).strftime("%d %b %Y")
    lines = [f"AI & Agentic AI Digest -- {today}", ""]

    if feed_items:
        lines.append("From today's feeds:")
        for item in feed_items:
            lines.append(f"- [{item['feed_title']}] {item['title']}")
            if item.get("link"):
                lines.append(f"  {item['link']}")
        lines.append("")

    if search_highlights:
        lines.append("Also worth knowing:")
        lines.append(search_highlights)

    return "\n".join(lines).strip()
