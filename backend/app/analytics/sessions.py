"""
Shared "conversation session" splitter.

A session is a run of messages with no gap longer than `gap_hours` between
consecutive messages. Used by the relationship engine (Phase 3) to scope
pairwise metrics to actual shared conversations rather than the whole chat
history. Mirrors the same SESSION_GAP_HOURS concept used in
analytics/engine.py's conversation_starts/avg_reply_time — kept as a
separate utility rather than refactoring engine.py, to avoid touching
already-tested Phase 2 code.
"""
from __future__ import annotations

from datetime import timedelta

from app.analytics.types import AnalyzableMessage

DEFAULT_SESSION_GAP_HOURS = 6


def split_into_sessions(
    messages: list[AnalyzableMessage], gap_hours: float = DEFAULT_SESSION_GAP_HOURS
) -> list[list[AnalyzableMessage]]:
    ordered = sorted(messages, key=lambda m: m.timestamp)
    if not ordered:
        return []

    sessions: list[list[AnalyzableMessage]] = [[ordered[0]]]
    for prev, cur in zip(ordered, ordered[1:]):
        if cur.timestamp - prev.timestamp > timedelta(hours=gap_hours):
            sessions.append([cur])
        else:
            sessions[-1].append(cur)
    return sessions
