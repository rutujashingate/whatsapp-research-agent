from app.services.source_fetcher import (
    HACKATHON_SOURCE_KINDS,
    SOURCE_CONFIG,
    _build_yc_blog_article,
    _build_yc_hackathon_article,
    _parse_devpost_hackathons,
    _parse_mlh_events,
    get_allowed_sources,
)


def test_parse_devpost_hackathons_payload():
    payload = {
        "hackathons": [
            {
                "title": "Slack Agent Builder Challenge",
                "url": "https://slackhack.devpost.com/",
                "open_state": "open",
                "displayed_location": {"location": "Online"},
                "submission_period_dates": "May 20 - Jul 13, 2026",
                "time_left_to_submission": "15 days left",
                "prize_amount": "$42,000",
                "registrations_count": 3074,
                "organization_name": "Salesforce",
                "themes": [{"name": "Enterprise"}, {"name": "Machine Learning/AI"}],
            }
        ]
    }
    source = {
        "name": "Devpost Hackathons",
        "platform": "devpost",
        "category": "hackathon",
        "tier": 1,
        "priority": 10,
        "send_policy": "always_send_or_queue",
    }

    items = _parse_devpost_hackathons(payload, source)

    assert len(items) == 1
    assert items[0]["title"] == "Slack Agent Builder Challenge"
    assert "Hackathon" in items[0]["tags"]
    assert items[0]["source_platform"] == "devpost"
    assert items[0]["excerpt"].startswith("Online")


def test_parse_mlh_events_payload():
    payload = {
        "component": "EventsListing",
        "props": {
            "upcomingEvents": [
                {
                    "name": "Global Hack Week: Season Launch",
                    "status": "pending",
                    "startsAt": "2026-07-10T14:30:00Z",
                    "endsAt": "2026-07-16T18:30:00Z",
                    "dateRange": "JUL 10 - 16",
                    "url": "/events/global-hack-week-season-launch-46/prizes",
                    "location": "Everywhere, Worldwide",
                    "formatType": "digital",
                    "customFields": {},
                }
            ]
        },
    }
    source = {
        "name": "MLH Hackathons",
        "platform": "mlh",
        "category": "hackathon",
        "tier": 1,
        "priority": 9,
        "send_policy": "always_send_or_queue",
    }

    items = _parse_mlh_events(payload, source)

    assert len(items) == 1
    assert items[0]["title"] == "Global Hack Week: Season Launch"
    assert items[0]["url"] == "https://www.mlh.com/events/global-hack-week-season-launch-46/prizes"
    assert "Hackathon" in items[0]["tags"]
    assert items[0]["source_platform"] == "mlh"


def test_build_yc_blog_article_skips_hackathon_posts():
    source = {
        "name": "Y Combinator Blog",
        "platform": "yc",
        "category": "startup_news",
        "tier": 1,
        "priority": 8,
        "send_policy": "always_send_or_queue",
    }
    entry = {
        "title": "YC Hackathon Weekend",
        "link": "https://www.ycombinator.com/blog/yc-hackathon-weekend/",
        "summary": "YC is hosting a hackathon for builders.",
        "tags": [{"term": "YC Events"}],
        "content": [{"value": "<p>YC is hosting a hackathon for builders.</p>"}],
    }

    assert _build_yc_blog_article(entry, source) is None


def test_build_yc_hackathon_article_prefers_event_page():
    source = {
        "name": "YC Hackathons",
        "platform": "yc",
        "category": "hackathon",
        "tier": 1,
        "priority": 9,
        "send_policy": "always_send_or_queue",
    }
    entry = {
        "title": "YC Hackathon Weekend",
        "link": "https://www.ycombinator.com/blog/yc-hackathon-weekend/",
        "summary": "YC is hosting a hackathon for builders.",
        "author": "YC Team",
        "published": "Fri, 01 Jan 2026 00:00:00 GMT",
        "tags": [{"term": "YC Events"}],
        "content": [
            {
                "value": '<p>YC is hosting a hackathon for builders.</p><a href="https://events.ycombinator.com/yc-hackathon-weekend">Register</a>',
            }
        ],
    }
    event_details = {
        "url": "https://events.ycombinator.com/yc-hackathon-weekend",
        "title": "YC Hackathon Weekend | Y Combinator",
        "description": "YC is hosting a hackathon in San Francisco.",
        "body": "YC hackathon event page body.",
    }

    article = _build_yc_hackathon_article(entry, source, event_details=event_details)

    assert article is not None
    assert article["title"] == "YC Hackathon Weekend"
    assert article["url"] == "https://events.ycombinator.com/yc-hackathon-weekend"
    assert "Hackathon" in article["tags"]
    assert "YC" in article["tags"]


def test_yc_hackathon_source_is_registered():
    yc_blog_source = next(source for source in SOURCE_CONFIG if source["name"] == "Y Combinator Blog")
    yc_hackathon_source = next(source for source in SOURCE_CONFIG if source["name"] == "YC Hackathons")

    assert yc_blog_source["source_kind"] == "yc_blog"
    assert yc_blog_source["access_policy"] == "restricted"
    assert yc_hackathon_source["source_kind"] == "yc_events"
    assert yc_hackathon_source["access_policy"] == "restricted"
    assert "yc_events" in HACKATHON_SOURCE_KINDS


def test_restricted_sources_are_filtered_by_default(monkeypatch):
    monkeypatch.delenv("ALLOW_RESTRICTED_SOURCES", raising=False)

    allowed_names = {source["name"] for source in get_allowed_sources(tier=1)}

    assert "Y Combinator Blog" not in allowed_names
    assert "YC Hackathons" not in allowed_names
    assert "Devpost Hackathons" not in allowed_names
    assert "MLH Hackathons" not in allowed_names


def test_restricted_sources_can_be_opted_in(monkeypatch):
    monkeypatch.setenv("ALLOW_RESTRICTED_SOURCES", "true")

    allowed_names = {source["name"] for source in get_allowed_sources(tier=1)}

    assert "Y Combinator Blog" in allowed_names
    assert "YC Hackathons" in allowed_names
    assert "Devpost Hackathons" in allowed_names
    assert "MLH Hackathons" in allowed_names


def test_enabled_rss_sources_have_explicit_feed_urls():
    enabled_rss_sources = [source for source in SOURCE_CONFIG if source["enabled"] and source["type"] == "rss"]

    missing_feed_urls = [source["name"] for source in enabled_rss_sources if not source.get("feed_url")]

    assert missing_feed_urls == []
