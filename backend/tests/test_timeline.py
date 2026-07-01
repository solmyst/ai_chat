from datetime import datetime

from app.analytics.types import AnalyzableMessage
from app.timeline.engine import build_timeline, detect_categories


def _m(mid, sender, ts, text):
    return AnalyzableMessage(message_id=mid, sender=sender, timestamp=datetime.fromisoformat(ts), text=text, message_type="text")


def test_detect_categories_birthday():
    assert "birthday" in detect_categories("happy birthday!! have a great one")


def test_detect_categories_no_match():
    assert detect_categories("what time is it") == []


def test_detect_multiple_categories_in_one_message():
    cats = detect_categories("got the job offer right before my birthday, best week ever")
    assert "placement" in cats
    assert "birthday" in cats


def test_build_timeline_merges_same_day_same_category():
    messages = [
        _m(0, "Alice", "2024-03-10T09:00:00", "happy birthday Bob!!"),
        _m(1, "Charlie", "2024-03-10T09:05:00", "happy birthday man"),
        _m(2, "Bob", "2024-03-10T09:10:00", "thanks everyone!"),
    ]
    timeline = build_timeline(messages)
    birthday_events = [e for e in timeline if e.category == "birthday"]
    assert len(birthday_events) == 1
    assert set(birthday_events[0].participants) == {"Alice", "Charlie"}


def test_build_timeline_separate_days_separate_events():
    messages = [
        _m(0, "Alice", "2024-03-10T09:00:00", "happy birthday!!"),
        _m(1, "Alice", "2024-05-01T09:00:00", "happy birthday to you too!"),
    ]
    timeline = build_timeline(messages)
    assert len(timeline) == 2


def test_build_timeline_sorted_chronologically():
    messages = [
        _m(0, "Alice", "2024-06-01T09:00:00", "we broke up yesterday"),
        _m(1, "Alice", "2024-01-01T09:00:00", "exam results are out"),
    ]
    timeline = build_timeline(messages)
    assert timeline[0].date < timeline[1].date


def test_build_timeline_empty_input():
    assert build_timeline([]) == []
