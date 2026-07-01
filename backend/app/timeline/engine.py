"""
Timeline builder: scans messages for milestone keywords and produces a
deduplicated, chronological list of candidate life events.

Dedup rule: multiple hits of the same category on the same calendar date are
merged into a single event (participants unioned, first matching snippet
kept) — a birthday thread usually has many messages, we want one event, not
twenty.
"""
from __future__ import annotations

import re

from app.analytics.types import AnalyzableMessage
from app.models.timeline import TimelineEvent
from app.timeline.lexicon import MILESTONE_KEYWORDS

_COMPILED: dict[str, re.Pattern] = {
    category: re.compile(r"\b(?:" + "|".join(re.escape(k) for k in keywords) + r")\b", re.IGNORECASE)
    for category, keywords in MILESTONE_KEYWORDS.items()
}

_SNIPPET_MAX_LEN = 140


def detect_categories(text: str) -> list[str]:
    if not text:
        return []
    return [category for category, pattern in _COMPILED.items() if pattern.search(text)]


def build_timeline(messages: list[AnalyzableMessage]) -> list[TimelineEvent]:
    text_messages = sorted(
        (m for m in messages if m.message_type == "text" and m.text.strip()),
        key=lambda m: m.timestamp,
    )

    # key: (date, category) -> TimelineEvent
    merged: dict[tuple, TimelineEvent] = {}

    for m in text_messages:
        categories = detect_categories(m.text)
        if not categories:
            continue
        day = m.timestamp.date()
        for category in categories:
            key = (day, category)
            snippet = m.text.strip()[:_SNIPPET_MAX_LEN]
            if key in merged:
                existing = merged[key]
                if m.sender not in existing.participants:
                    existing.participants.append(m.sender)
            else:
                merged[key] = TimelineEvent(
                    date=m.timestamp,
                    category=category,
                    participants=[m.sender],
                    snippet=snippet,
                )

    return sorted(merged.values(), key=lambda e: e.date)
