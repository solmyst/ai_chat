"""
Representative message sampling.

Per ARCHITECTURE.md's AI pipeline: raw chat text is never sent to an LLM
wholesale. This module picks a small, diverse, capped set of messages —
funny ones, emotional extremes, longest ones, one per detected milestone —
to give the model texture/flavor without the full transcript.
"""
from __future__ import annotations

from app.analytics.types import AnalyzableMessage
from app.cleaning.detectors import analyze_message
from app.models.timeline import TimelineEvent

MAX_SAMPLES = 60
MAX_CHARS_PER_SAMPLE = 200


def _short(text: str) -> str:
    text = text.strip()
    return text if len(text) <= MAX_CHARS_PER_SAMPLE else text[: MAX_CHARS_PER_SAMPLE - 1] + "…"


def pick_representative_samples(
    messages: list[AnalyzableMessage],
    timeline: list[TimelineEvent] | None = None,
    max_samples: int = MAX_SAMPLES,
) -> list[dict]:
    text_msgs = [m for m in messages if m.message_type == "text" and m.text.strip()]
    if not text_msgs:
        return []

    scored: list[tuple[float, AnalyzableMessage, str]] = []
    for m in text_msgs:
        signals = analyze_message(m.text)
        reason = []
        score = 0.0
        if signals.has_laughter:
            reason.append("laughter")
            score += 2
        if abs(signals.sentiment_compound) > 0.6:
            reason.append("strong sentiment")
            score += abs(signals.sentiment_compound) * 2
        if signals.is_sarcastic:
            reason.append("possibly sarcastic")
            score += 1
        if len(m.text) > 150:
            reason.append("long message")
            score += 1
        if score > 0:
            scored.append((score, m, ", ".join(reason)))

    scored.sort(key=lambda t: t[0], reverse=True)

    picked_ids: set[int] = set()
    samples: list[dict] = []

    for _, m, reason in scored:
        if len(samples) >= max_samples:
            break
        if m.message_id in picked_ids:
            continue
        picked_ids.add(m.message_id)
        samples.append(
            {
                "sender": m.sender,
                "timestamp": m.timestamp.isoformat(),
                "text": _short(m.text),
                "why_picked": reason,
            }
        )

    # Make sure milestone-adjacent messages are represented even if they
    # didn't score highly on laughter/sentiment.
    if timeline:
        by_day = {(m.timestamp.date()): m for m in text_msgs}
        for event in timeline:
            if len(samples) >= max_samples:
                break
            candidate = by_day.get(event.date.date())
            if candidate and candidate.message_id not in picked_ids:
                picked_ids.add(candidate.message_id)
                samples.append(
                    {
                        "sender": candidate.sender,
                        "timestamp": candidate.timestamp.isoformat(),
                        "text": _short(candidate.text),
                        "why_picked": f"near detected milestone: {event.category}",
                    }
                )

    # Ensure every participant has at least one sample, if room allows.
    covered_senders = {s["sender"] for s in samples}
    for m in text_msgs:
        if len(samples) >= max_samples:
            break
        if m.sender not in covered_senders and m.message_id not in picked_ids:
            picked_ids.add(m.message_id)
            covered_senders.add(m.sender)
            samples.append(
                {
                    "sender": m.sender,
                    "timestamp": m.timestamp.isoformat(),
                    "text": _short(m.text),
                    "why_picked": "ensures every participant is represented",
                }
            )

    samples.sort(key=lambda s: s["timestamp"])
    return samples
