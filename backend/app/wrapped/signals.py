"""
Per-participant raw signals for the Wrapped report that aren't already
exposed by analytics/engine.py -- computed independently from the raw
message list (same pattern as relationships/topics engines), so this module
has no dependency on analytics internals.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from app.analytics.types import AnalyzableMessage
from app.cleaning.detectors import analyze_message
from app.cleaning.normalize import normalize_message_text


@dataclass
class ParticipantSignals:
    name: str
    laughter_ratio: float
    sarcasm_ratio: float
    profanity_rate: float  # per message, 0-1 (not per-100 like analytics engine, for scoring convenience)
    night_fraction: float  # fraction of messages sent 00:00-04:59
    chaos_index: float  # composite: profanity + sarcasm + laughter + emoji density
    top_emoji: str | None
    top_emoji_count: int


def compute_participant_signals(messages: list[AnalyzableMessage]) -> dict[str, ParticipantSignals]:
    by_participant: dict[str, list[AnalyzableMessage]] = {}
    for m in messages:
        if m.message_type == "system":
            continue
        by_participant.setdefault(m.sender, []).append(m)

    results: dict[str, ParticipantSignals] = {}
    for name, own in by_participant.items():
        text_msgs = [m for m in own if m.message_type == "text" and m.text.strip()]
        n = len(text_msgs) or 1

        laughter = sum(1 for m in text_msgs if analyze_message(m.text).has_laughter)
        sarcasm = sum(1 for m in text_msgs if analyze_message(m.text).is_sarcastic)
        profanity = sum(analyze_message(m.text).profanity_count for m in text_msgs)
        night = sum(1 for m in own if 0 <= m.timestamp.hour < 5)

        emoji_counter: Counter[str] = Counter()
        for m in text_msgs:
            emoji_counter.update(normalize_message_text(m.text).emojis)
        top_emoji, top_emoji_count = (emoji_counter.most_common(1) or [(None, 0)])[0]

        laughter_ratio = laughter / n
        sarcasm_ratio = sarcasm / n
        profanity_rate = min(profanity / n, 1.0)
        emoji_density = sum(emoji_counter.values()) / n

        chaos_index = 0.3 * profanity_rate + 0.3 * sarcasm_ratio + 0.2 * laughter_ratio + 0.2 * min(emoji_density, 1.0)

        results[name] = ParticipantSignals(
            name=name,
            laughter_ratio=round(laughter_ratio, 3),
            sarcasm_ratio=round(sarcasm_ratio, 3),
            profanity_rate=round(profanity_rate, 3),
            night_fraction=round(night / len(own), 3) if own else 0.0,
            chaos_index=round(chaos_index, 3),
            top_emoji=top_emoji,
            top_emoji_count=top_emoji_count,
        )
    return results
