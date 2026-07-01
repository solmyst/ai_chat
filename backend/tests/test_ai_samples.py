from datetime import datetime

from app.ai.samples import pick_representative_samples
from app.analytics.types import AnalyzableMessage
from app.models.timeline import TimelineEvent


def _m(mid, sender, ts, text):
    return AnalyzableMessage(message_id=mid, sender=sender, timestamp=datetime.fromisoformat(ts), text=text, message_type="text")


def test_picks_laughter_and_sentiment_messages():
    messages = [
        _m(0, "Alice", "2024-01-01T09:00:00", "hahaha that is amazing, love it so much!!"),
        _m(1, "Bob", "2024-01-01T09:01:00", "ok"),
        _m(2, "Alice", "2024-01-01T09:02:00", "this is terrible, worst day ever, I hate it"),
    ]
    samples = pick_representative_samples(messages)
    texts = [s["text"] for s in samples]
    assert any("hahaha" in t for t in texts)
    assert any("terrible" in t for t in texts)


def test_caps_at_max_samples():
    messages = [_m(i, "Alice", f"2024-01-01T09:{i:02d}:00", "hahaha love this so much!!") for i in range(59)]
    samples = pick_representative_samples(messages, max_samples=10)
    assert len(samples) <= 10


def test_every_participant_represented_when_room_allows():
    messages = [
        _m(0, "Alice", "2024-01-01T09:00:00", "hahaha love this"),
        _m(1, "Bob", "2024-01-01T09:01:00", "sure, ok"),
        _m(2, "Charlie", "2024-01-01T09:02:00", "fine"),
    ]
    samples = pick_representative_samples(messages)
    senders = {s["sender"] for s in samples}
    assert senders == {"Alice", "Bob", "Charlie"}


def test_truncates_long_messages():
    long_text = "a" * 500
    messages = [_m(0, "Alice", "2024-01-01T09:00:00", long_text)]
    samples = pick_representative_samples(messages)
    assert len(samples[0]["text"]) <= 200


def test_empty_input_returns_empty():
    assert pick_representative_samples([]) == []


def test_milestone_adjacent_message_included():
    messages = [
        _m(0, "Alice", "2024-01-01T09:00:00", "just a normal boring update about nothing"),
    ]
    timeline = [
        TimelineEvent(date=datetime(2024, 1, 1, 9, 0), category="birthday", participants=["Alice"], snippet="happy birthday")
    ]
    samples = pick_representative_samples(messages, timeline=timeline)
    assert any("milestone" in s["why_picked"] for s in samples)
