"""
Concrete, factual "hidden pattern" findings for the Wrapped report --
grounding for the Hidden Patterns section so the LLM interprets real
findings instead of inventing plausible-sounding ones.
"""
from __future__ import annotations

from collections import Counter

from app.analytics.sessions import DEFAULT_SESSION_GAP_HOURS, split_into_sessions
from app.analytics.types import AnalyzableMessage


def find_first_after_silence(messages: list[AnalyzableMessage]) -> dict | None:
    """Who most often sends the first message after a session gap?"""
    real_msgs = [m for m in messages if m.message_type != "system"]
    sessions = split_into_sessions(real_msgs, DEFAULT_SESSION_GAP_HOURS)
    if len(sessions) < 2:
        return None

    starters = Counter(s[0].sender for s in sessions[1:])  # skip the very first session (no prior silence)
    if not starters:
        return None

    top_name, top_count = starters.most_common(1)[0]
    total = sum(starters.values())
    return {
        "name": top_name,
        "count": top_count,
        "total_gaps": total,
        "share": round(top_count / total, 2),
    }


def weekend_vs_weekday_ratio(messages: list[AnalyzableMessage]) -> dict:
    real_msgs = [m for m in messages if m.message_type != "system"]
    if not real_msgs:
        return {"weekday_avg_per_day": 0.0, "weekend_avg_per_day": 0.0, "weekend_is_busier": False}

    weekday_count = sum(1 for m in real_msgs if m.timestamp.weekday() < 5)
    weekend_count = len(real_msgs) - weekday_count

    weekday_days = len({m.timestamp.date() for m in real_msgs if m.timestamp.weekday() < 5}) or 1
    weekend_days = len({m.timestamp.date() for m in real_msgs if m.timestamp.weekday() >= 5}) or 1

    weekday_avg = weekday_count / weekday_days
    weekend_avg = weekend_count / weekend_days

    return {
        "weekday_avg_per_day": round(weekday_avg, 2),
        "weekend_avg_per_day": round(weekend_avg, 2),
        "weekend_is_busier": weekend_avg > weekday_avg,
    }
