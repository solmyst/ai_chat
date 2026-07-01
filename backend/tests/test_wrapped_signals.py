from datetime import datetime

from app.analytics.types import AnalyzableMessage
from app.wrapped.signals import compute_participant_signals


def _m(mid, sender, ts, text):
    return AnalyzableMessage(message_id=mid, sender=sender, timestamp=datetime.fromisoformat(ts), text=text, message_type="text")


def test_laughter_ratio_computed():
    messages = [
        _m(0, "Alice", "2024-01-01T09:00:00", "hahaha that's great"),
        _m(1, "Alice", "2024-01-01T09:01:00", "no laughter here"),
    ]
    signals = compute_participant_signals(messages)
    assert signals["Alice"].laughter_ratio == 0.5


def test_top_emoji_detected():
    messages = [
        _m(0, "Bob", "2024-01-01T09:00:00", "nice 🔥🔥"),
        _m(1, "Bob", "2024-01-01T09:01:00", "again 🔥"),
        _m(2, "Bob", "2024-01-01T09:02:00", "different one 🎉"),
    ]
    signals = compute_participant_signals(messages)
    assert signals["Bob"].top_emoji == "🔥"
    assert signals["Bob"].top_emoji_count == 3


def test_night_fraction():
    messages = [
        _m(0, "Alice", "2024-01-01T02:00:00", "up late"),
        _m(1, "Alice", "2024-01-01T14:00:00", "normal time"),
    ]
    signals = compute_participant_signals(messages)
    assert signals["Alice"].night_fraction == 0.5


def test_no_emoji_returns_none():
    messages = [_m(0, "Alice", "2024-01-01T09:00:00", "plain text message")]
    signals = compute_participant_signals(messages)
    assert signals["Alice"].top_emoji is None
    assert signals["Alice"].top_emoji_count == 0


def test_system_messages_excluded():
    messages = [
        _m(0, "system", "2024-01-01T09:00:00", "Alice created group"),
    ]
    messages[0].message_type = "system"
    signals = compute_participant_signals(messages)
    assert "system" not in signals


def test_chaos_index_higher_for_chaotic_participant():
    chaotic = [
        _m(0, "Chaos", "2024-01-01T09:00:00", "hahaha wtf that's insane lmao 😂😂"),
        _m(1, "Chaos", "2024-01-01T09:01:00", "hahaha yeah right sure jan"),
    ]
    calm = [
        _m(2, "Calm", "2024-01-01T09:00:00", "sounds good, see you then"),
        _m(3, "Calm", "2024-01-01T09:01:00", "okay noted, thanks"),
    ]
    signals = compute_participant_signals(chaotic + calm)
    assert signals["Chaos"].chaos_index > signals["Calm"].chaos_index


def test_empty_input():
    assert compute_participant_signals([]) == {}
