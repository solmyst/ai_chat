from datetime import datetime

from app.analytics.types import AnalyzableMessage
from app.wrapped.patterns import find_first_after_silence, weekend_vs_weekday_ratio


def _m(mid, sender, ts, text):
    return AnalyzableMessage(message_id=mid, sender=sender, timestamp=datetime.fromisoformat(ts), text=text, message_type="text")


def test_find_first_after_silence_identifies_top_starter():
    messages = [
        _m(0, "Alice", "2024-01-01T09:00:00", "hi"),
        _m(1, "Bob", "2024-01-01T09:01:00", "hey"),
        # gap -> new session, Alice starts it
        _m(2, "Alice", "2024-01-02T09:00:00", "morning"),
        _m(3, "Bob", "2024-01-02T09:01:00", "morning"),
        # another gap -> Alice starts again
        _m(4, "Alice", "2024-01-03T09:00:00", "hey again"),
        _m(5, "Bob", "2024-01-03T09:01:00", "hi"),
    ]
    result = find_first_after_silence(messages)
    assert result is not None
    assert result["name"] == "Alice"
    assert result["count"] == 2
    assert result["total_gaps"] == 2


def test_find_first_after_silence_needs_at_least_two_sessions():
    messages = [_m(0, "Alice", "2024-01-01T09:00:00", "hi"), _m(1, "Bob", "2024-01-01T09:01:00", "hey")]
    assert find_first_after_silence(messages) is None


def test_find_first_after_silence_empty_input():
    assert find_first_after_silence([]) is None


def test_weekend_vs_weekday_ratio_detects_busier_weekend():
    # 2024-01-06 and 2024-01-07 are Sat/Sun
    messages = (
        [_m(0, "Alice", "2024-01-01T09:00:00", "weekday msg")]  # Monday
        + [_m(i + 1, "Alice", f"2024-01-06T{9+i:02d}:00:00", "weekend msg") for i in range(10)]
    )
    result = weekend_vs_weekday_ratio(messages)
    assert result["weekend_is_busier"] is True
    assert result["weekend_avg_per_day"] > result["weekday_avg_per_day"]


def test_weekend_vs_weekday_ratio_empty_input():
    result = weekend_vs_weekday_ratio([])
    assert result["weekend_is_busier"] is False
