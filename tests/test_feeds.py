import time
from types import SimpleNamespace
from unittest.mock import patch

from digest.feeds import fetch_all_feed_items, fetch_feed_items


def _fake_parsed(entries, feed_title="Test Feed", bozo=False, bozo_exception=None):
    return SimpleNamespace(
        feed={"title": feed_title},
        entries=entries,
        bozo=bozo,
        bozo_exception=bozo_exception,
    )


def _struct_time_hours_ago(hours: float):
    return time.gmtime(time.time() - hours * 3600)


def test_fetch_feed_items_returns_recent_entries():
    entries = [
        {"title": "Fresh post", "link": "https://example.com/1", "published_parsed": _struct_time_hours_ago(2)},
        {"title": "Stale post", "link": "https://example.com/2", "published_parsed": _struct_time_hours_ago(72)},
    ]
    with patch("digest.feeds.feedparser.parse", return_value=_fake_parsed(entries)):
        items = fetch_feed_items("https://example.com/feed", max_items=5, max_age_hours=36)

    assert len(items) == 1
    assert items[0]["title"] == "Fresh post"
    assert items[0]["feed_title"] == "Test Feed"


def test_fetch_feed_items_respects_max_items():
    entries = [
        {"title": f"Post {i}", "link": f"https://example.com/{i}", "published_parsed": _struct_time_hours_ago(1)}
        for i in range(10)
    ]
    with patch("digest.feeds.feedparser.parse", return_value=_fake_parsed(entries)):
        items = fetch_feed_items("https://example.com/feed", max_items=3, max_age_hours=36)

    assert len(items) == 3


def test_fetch_feed_items_includes_entries_with_no_published_date():
    entries = [{"title": "No date post", "link": "https://example.com/1"}]
    with patch("digest.feeds.feedparser.parse", return_value=_fake_parsed(entries)):
        items = fetch_feed_items("https://example.com/feed", max_items=5, max_age_hours=36)

    # Can't tell how old it is, so we don't filter it out -- better to
    # show something possibly-stale than silently drop it.
    assert len(items) == 1


def test_fetch_feed_items_handles_broken_feed_gracefully():
    with patch("digest.feeds.feedparser.parse", return_value=_fake_parsed([], bozo=True, bozo_exception="boom")):
        items = fetch_feed_items("https://dead-feed.example.com/rss", max_items=5, max_age_hours=36)

    assert items == []


def test_fetch_feed_items_handles_network_exception():
    with patch("digest.feeds.feedparser.parse", side_effect=ConnectionError("no network")):
        items = fetch_feed_items("https://unreachable.example.com/rss", max_items=5, max_age_hours=36)

    assert items == []


def test_fetch_all_feed_items_one_bad_feed_does_not_break_others():
    good_entries = [{"title": "Good post", "link": "https://a.example.com/1", "published_parsed": _struct_time_hours_ago(1)}]

    def fake_parse(url):
        if "bad" in url:
            raise ConnectionError("dns failure")
        return _fake_parsed(good_entries, feed_title="Good Feed")

    with patch("digest.feeds.feedparser.parse", side_effect=fake_parse):
        items = fetch_all_feed_items(
            ["https://bad.example.com/rss", "https://good.example.com/rss"],
            max_items=5,
            max_age_hours=36,
        )

    assert len(items) == 1
    assert items[0]["feed_title"] == "Good Feed"
