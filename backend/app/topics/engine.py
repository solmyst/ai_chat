"""
Topic extraction: tags each message with zero or more topics from the
keyword lexicon, then aggregates frequency overall and by month (for
"evolution over time").
"""
from __future__ import annotations

import re
from collections import Counter, defaultdict

from app.analytics.types import AnalyzableMessage
from app.models.topics import TopicFrequency, TopicsResult, TopicTimeseriesPoint
from app.topics.lexicon import TOPIC_KEYWORDS

_COMPILED: dict[str, re.Pattern] = {
    topic: re.compile(r"\b(?:" + "|".join(re.escape(k) for k in keywords) + r")\b", re.IGNORECASE)
    for topic, keywords in TOPIC_KEYWORDS.items()
}


def tag_topics(text: str) -> list[str]:
    """Returns every topic whose keywords appear in the message. May be empty or multiple."""
    if not text:
        return []
    return [topic for topic, pattern in _COMPILED.items() if pattern.search(text)]


def extract_topics(messages: list[AnalyzableMessage]) -> TopicsResult:
    text_messages = [m for m in messages if m.message_type == "text" and m.text.strip()]

    overall_counts: Counter[str] = Counter()
    monthly_counts: defaultdict[str, Counter[str]] = defaultdict(Counter)

    for m in text_messages:
        topics = tag_topics(m.text)
        month_key = f"{m.timestamp.year:04d}-{m.timestamp.month:02d}"
        for topic in topics:
            overall_counts[topic] += 1
            monthly_counts[month_key][topic] += 1

    total_tagged_messages = sum(1 for m in text_messages if tag_topics(m.text))

    frequencies = [
        TopicFrequency(topic=topic, count=count)
        for topic, count in overall_counts.most_common()
    ]

    timeseries = [
        TopicTimeseriesPoint(month=month, counts=dict(counts))
        for month, counts in sorted(monthly_counts.items())
    ]

    return TopicsResult(
        topics=frequencies,
        timeseries=timeseries,
        total_messages_analyzed=len(text_messages),
        total_tagged_messages=total_tagged_messages,
    )
