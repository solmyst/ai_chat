"""
Chat-wide "journey" data: monthly activity levels (for the Conversation
Story section's narrative arc), peak/quietest periods, and topic
rising/fading/returning labels (for Topic Evolution). All computed
deterministically from real data -- the LLM narrates around these, it
doesn't invent them.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from app.analytics.types import AnalyzableMessage
from app.models.topics import TopicsResult

_LEVELS = ["quiet", "warming up", "active", "peak"]


@dataclass
class Era:
    period: str  # "YYYY-MM"
    message_count: int
    level: str  # one of _LEVELS


@dataclass
class Snapshot:
    peak_period: str | None
    peak_message_count: int
    quietest_gap_hours: float | None
    quietest_gap_start: str | None
    quietest_gap_end: str | None
    longest_conversation_messages: int
    longest_conversation_duration_hours: float


def compute_eras(messages: list[AnalyzableMessage]) -> list[Era]:
    real_msgs = [m for m in messages if m.message_type != "system"]
    if not real_msgs:
        return []

    counts: Counter[str] = Counter()
    for m in real_msgs:
        counts[f"{m.timestamp.year:04d}-{m.timestamp.month:02d}"] += 1

    max_count = max(counts.values())
    eras = []
    for period in sorted(counts):
        count = counts[period]
        ratio = count / max_count
        if ratio >= 0.85:
            level = "peak"
        elif ratio >= 0.5:
            level = "active"
        elif ratio >= 0.2:
            level = "warming up"
        else:
            level = "quiet"
        eras.append(Era(period=period, message_count=count, level=level))
    return eras


def compute_snapshot(messages: list[AnalyzableMessage]) -> Snapshot:
    from app.analytics.sessions import split_into_sessions

    real_msgs = sorted((m for m in messages if m.message_type != "system"), key=lambda m: m.timestamp)
    if not real_msgs:
        return Snapshot(None, 0, None, None, None, 0, 0.0)

    monthly = Counter(f"{m.timestamp.year:04d}-{m.timestamp.month:02d}" for m in real_msgs)
    peak_period, peak_count = monthly.most_common(1)[0]

    gaps = [
        ((b.timestamp - a.timestamp).total_seconds() / 3600.0, a, b)
        for a, b in zip(real_msgs, real_msgs[1:])
    ]
    quietest_gap_hours = quietest_start = quietest_end = None
    if gaps:
        hours, a, b = max(gaps, key=lambda g: g[0])
        quietest_gap_hours = round(hours, 1)
        quietest_start = a.timestamp.isoformat()
        quietest_end = b.timestamp.isoformat()

    sessions = split_into_sessions(real_msgs)
    longest = max(sessions, key=len) if sessions else []
    longest_duration = (
        (longest[-1].timestamp - longest[0].timestamp).total_seconds() / 3600.0 if len(longest) > 1 else 0.0
    )

    return Snapshot(
        peak_period=peak_period,
        peak_message_count=peak_count,
        quietest_gap_hours=quietest_gap_hours,
        quietest_gap_start=quietest_start,
        quietest_gap_end=quietest_end,
        longest_conversation_messages=len(longest),
        longest_conversation_duration_hours=round(longest_duration, 1),
    )


def label_topic_evolution(topics: TopicsResult) -> dict[str, list[str]]:
    """Splits the timeseries in half and labels each topic rising/fading/returning."""
    points = topics.timeseries
    if len(points) < 2:
        return {"rising": [], "fading": [], "returning": []}

    mid = len(points) // 2
    first_half, second_half = points[:mid], points[mid:]

    def totals(half) -> Counter[str]:
        c: Counter[str] = Counter()
        for p in half:
            for topic, count in p.counts.items():
                c[topic] += count
        return c

    early, late = totals(first_half), totals(second_half)
    all_topics = set(early) | set(late)

    rising, fading, returning = [], [], []
    for topic in all_topics:
        e, l = early.get(topic, 0), late.get(topic, 0)
        if e == 0 and l > 0:
            rising.append(topic)
        elif e > 0 and l == 0:
            fading.append(topic)
        elif e > 0 and l > 0 and l >= e * 1.5:
            rising.append(topic)
        elif e > 0 and l > 0 and l <= e * 0.5:
            fading.append(topic)

    # "Returning": present early, absent in the middle-ish, present again late.
    # Approximate with per-point gaps rather than just early/late halves.
    per_topic_months = {}
    for p in points:
        for topic in p.counts:
            per_topic_months.setdefault(topic, []).append(p.month)
    for topic, months in per_topic_months.items():
        if len(months) < 3:
            continue
        all_months = [p.month for p in points]
        idxs = [all_months.index(m) for m in months]
        if max(idxs) - min(idxs) >= 2 and len(idxs) < (max(idxs) - min(idxs) + 1):
            # appeared, then had a gap, then appeared again
            gap_exists = any(b - a > 1 for a, b in zip(sorted(idxs), sorted(idxs)[1:]))
            if gap_exists:
                returning.append(topic)

    return {"rising": sorted(set(rising)), "fading": sorted(set(fading)), "returning": sorted(set(returning))}
