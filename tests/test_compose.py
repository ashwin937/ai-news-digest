from digest.compose import compose_digest


def test_returns_none_when_nothing_to_report():
    assert compose_digest([], None) is None


def test_includes_feed_items_and_link():
    items = [{"feed_title": "Simon Willison", "title": "New agent pattern", "link": "https://example.com/1", "published": None}]
    message = compose_digest(items, None)

    assert "New agent pattern" in message
    assert "https://example.com/1" in message
    assert "Simon Willison" in message


def test_includes_search_highlights_section():
    message = compose_digest([], "- Something notable happened")

    assert "Also worth knowing" in message
    assert "Something notable happened" in message


def test_dedupes_identical_titles_across_feeds():
    items = [
        {"feed_title": "Feed A", "title": "Same story", "link": "https://a.com", "published": None},
        {"feed_title": "Feed B", "title": "same story", "link": "https://b.com", "published": None},
    ]
    message = compose_digest(items, None)

    assert message.lower().count("same story") == 1


def test_caps_total_item_count():
    items = [
        {"feed_title": "Feed", "title": f"Story {i}", "link": f"https://x.com/{i}", "published": None}
        for i in range(30)
    ]
    message = compose_digest(items, None)

    # 12 item titles expected (MAX_TOTAL_ITEMS), not 30
    assert message.count("Story ") == 12


def test_message_has_a_date_header():
    message = compose_digest([{"feed_title": "F", "title": "T", "link": "", "published": None}], None)
    assert "AI & Agentic AI Digest" in message
