from datetime import datetime

from app.analytics.engine import compute_chat_analytics
from app.analytics.types import AnalyzableMessage


def _m(mid, sender, ts, text="", mtype="text", placeholder=None):
    return AnalyzableMessage(
        message_id=mid, sender=sender, timestamp=datetime.fromisoformat(ts),
        text=text, message_type=mtype, media_placeholder=placeholder,
    )


MESSAGES = [
    _m(0, "Alice", "2024-01-01T09:00:00", "hey good morning! how's it going?"),
    _m(1, "Bob", "2024-01-01T09:02:00", "hahaha all good, you?"),
    _m(2, "Alice", "2024-01-01T09:03:00", "great, check this out https://example.com/photo 🎉"),
    _m(3, "Bob", "2024-01-01T09:04:00", "<Image omitted>", mtype="media", placeholder="image omitted"),
    # big gap -> new conversation the next day
    _m(4, "Alice", "2024-01-02T20:00:00", "you around?"),
    _m(5, "Bob", "2024-01-02T20:05:00", "yep what's up"),
    _m(6, "Alice", "2024-01-03T08:00:00", "gm! another day"),
]


def test_overview_counts():
    result = compute_chat_analytics(MESSAGES)
    assert result.overview.total_messages == 7
    assert result.overview.total_media_messages == 1
    assert set(result.overview.participants) == {"Alice", "Bob"}
    assert result.overview.total_days == 3


def test_participant_names():
    result = compute_chat_analytics(MESSAGES)
    names = {p.name for p in result.participants}
    assert names == {"Alice", "Bob"}


def test_alice_conversation_starts():
    result = compute_chat_analytics(MESSAGES)
    alice = next(p for p in result.participants if p.name == "Alice")
    # Alice starts the very first message, and re-starts after the >6h gap on day 2 and day 3
    assert alice.conversation_starts == 3


def test_bob_reply_time_and_questions_answered():
    result = compute_chat_analytics(MESSAGES)
    bob = next(p for p in result.participants if p.name == "Bob")
    assert bob.avg_reply_time_minutes is not None
    assert bob.questions_answered >= 1  # answered Alice's "how's it going?"


def test_emoji_and_links_counted():
    result = compute_chat_analytics(MESSAGES)
    alice = next(p for p in result.participants if p.name == "Alice")
    assert alice.emoji_count == 1
    assert alice.links_shared == 1


def test_media_type_counts():
    result = compute_chat_analytics(MESSAGES)
    bob = next(p for p in result.participants if p.name == "Bob")
    assert bob.image_count == 1
    assert bob.media_messages == 1


def test_laughter_reflected_in_typing_style_or_sentiment():
    result = compute_chat_analytics(MESSAGES)
    bob = next(p for p in result.participants if p.name == "Bob")
    assert bob.sentiment_score >= 0  # generally positive/neutral conversation


def test_empty_chat_does_not_crash():
    result = compute_chat_analytics([])
    assert result.overview.total_messages == 0
    assert result.participants == []
