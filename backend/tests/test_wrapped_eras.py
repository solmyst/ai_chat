from datetime import datetime

from app.analytics.types import AnalyzableMessage
from app.models.topics import TopicFrequency, TopicsResult, TopicTimeseriesPoint
from app.wrapped.eras import compute_eras, compute_snapshot, label_topic_evolution


def _m(mid, sender, ts, text):
    return AnalyzableMessage(message_id=mid, sender=sender, timestamp=datetime.fromisoformat(ts), text=text, message_type="text")


def test_compute_eras_labels_relative_levels():
    messages = (
        [_m(i, "Alice", f"2024-01-0{i+1}T09:00:00", "quiet month") for i in range(2)]
        + [_m(100 + i, "Alice", f"2024-02-0{(i%9)+1}T09:00:00", "busy month") for i in range(20)]
    )
    eras = compute_eras(messages)
    by_period = {e.period: e for e in eras}
    assert by_period["2024-02"].level in ("peak", "active")
    assert by_period["2024-01"].message_count < by_period["2024-02"].message_count


def test_compute_eras_empty_input():
    assert compute_eras([]) == []


def test_compute_snapshot_finds_peak_and_gap():
    messages = [
        _m(0, "Alice", "2024-01-01T09:00:00", "hi"),
        _m(1, "Bob", "2024-01-01T09:01:00", "hey"),
        # big gap
        _m(2, "Alice", "2024-03-01T09:00:00", "back"),
        _m(3, "Bob", "2024-03-01T09:01:00", "hi again"),
        _m(4, "Alice", "2024-03-01T09:02:00", "more chatting"),
    ]
    snapshot = compute_snapshot(messages)
    assert snapshot.peak_period == "2024-03"
    assert snapshot.quietest_gap_hours > 1000  # ~2 months in hours
    assert snapshot.longest_conversation_messages >= 3


def test_compute_snapshot_empty_input():
    snapshot = compute_snapshot([])
    assert snapshot.peak_period is None
    assert snapshot.longest_conversation_messages == 0


def test_label_topic_evolution_rising_and_fading():
    topics = TopicsResult(
        topics=[TopicFrequency(topic="college", count=2), TopicFrequency(topic="work", count=5)],
        timeseries=[
            TopicTimeseriesPoint(month="2024-01", counts={"college": 2}),
            TopicTimeseriesPoint(month="2024-02", counts={"college": 1}),
            TopicTimeseriesPoint(month="2024-03", counts={"work": 3}),
            TopicTimeseriesPoint(month="2024-04", counts={"work": 5}),
        ],
        total_messages_analyzed=10,
        total_tagged_messages=6,
    )
    result = label_topic_evolution(topics)
    assert "work" in result["rising"]
    assert "college" in result["fading"]


def test_label_topic_evolution_too_short_returns_empty():
    topics = TopicsResult(
        topics=[], timeseries=[TopicTimeseriesPoint(month="2024-01", counts={})],
        total_messages_analyzed=0, total_tagged_messages=0,
    )
    result = label_topic_evolution(topics)
    assert result == {"rising": [], "fading": [], "returning": []}
