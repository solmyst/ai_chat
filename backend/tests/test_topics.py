from datetime import datetime

from app.analytics.types import AnalyzableMessage
from app.topics.engine import extract_topics, tag_topics


def _m(mid, sender, ts, text):
    return AnalyzableMessage(message_id=mid, sender=sender, timestamp=datetime.fromisoformat(ts), text=text, message_type="text")


def test_tag_topics_single_match():
    assert "food" in tag_topics("let's grab lunch at that new restaurant")


def test_tag_topics_multiple_matches():
    topics = tag_topics("boss moved the deadline for the project, ugh")
    assert "work" in topics


def test_tag_topics_no_match():
    assert tag_topics("ok see you then") == []


def test_word_boundary_avoids_false_substring_match():
    # "network" contains "work" as a substring but should NOT match the
    # word-boundary "work" keyword.
    assert "work" not in tag_topics("my network connection is slow")


def test_extract_topics_frequency_and_timeseries():
    messages = [
        _m(0, "Alice", "2024-01-05T10:00:00", "ugh so much homework due for college tomorrow"),
        _m(1, "Bob", "2024-01-10T10:00:00", "let's watch a movie tonight, new netflix series?"),
        _m(2, "Alice", "2024-02-01T10:00:00", "college assignment deadline moved"),
        _m(3, "Bob", "2024-02-02T10:00:00", "ok not now"),
    ]
    result = extract_topics(messages)
    topic_names = {t.topic for t in result.topics}
    assert "college" in topic_names
    assert "movies" in topic_names
    college_freq = next(t for t in result.topics if t.topic == "college")
    assert college_freq.count == 2

    months = {p.month for p in result.timeseries}
    assert months == {"2024-01", "2024-02"}
    jan = next(p for p in result.timeseries if p.month == "2024-01")
    assert jan.counts.get("college") == 1
    assert jan.counts.get("movies") == 1


def test_extract_topics_empty_input():
    result = extract_topics([])
    assert result.topics == []
    assert result.timeseries == []
    assert result.total_messages_analyzed == 0
