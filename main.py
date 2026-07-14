"""
Entrypoint for the daily digest. Meant to be run once per invocation
by a Render Cron Job, not as a long-running server.
"""

import logging

from digest.compose import compose_digest
from digest.config import get_settings
from digest.feeds import fetch_all_feed_items
from digest.search_fallback import fetch_search_highlights
from digest.send import send_digest

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
logger = logging.getLogger("digest.main")


def run() -> dict:
    settings = get_settings()

    feed_items = fetch_all_feed_items(
        settings.feed_urls,
        max_items=settings.max_items_per_feed,
        max_age_hours=settings.max_feed_age_hours,
    )
    logger.info("Pulled %d feed items from %d feeds", len(feed_items), len(settings.feed_urls))

    search_highlights = fetch_search_highlights()

    message = compose_digest(feed_items, search_highlights)

    if message is None:
        logger.info("Nothing notable today -- skipping send")
        return {"sent": False, "reason": "nothing_notable"}

    result = send_digest(message)
    logger.info("Send result: %s", result)
    return result


if __name__ == "__main__":
    run()
