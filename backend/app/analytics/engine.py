"""
Analytics engine: turns a chronological list of AnalyzableMessage into
per-participant statistics + a chat-wide overview.

Design notes / heuristic decisions (documented so they're easy to revisit):

- SESSION_GAP_HOURS: a gap longer than this between two consecutive messages
  (from anyone) is treated as the end of one conversation and the start of a
  new one — it does NOT count toward "average reply time" (an 8-hour
  overnight gap isn't the next person replying slowly), but it DOES count
  toward "conversation starts" for whoever sent the next message.
- QUESTION_ANSWER_WINDOW: how soon after a question a different sender's
  message counts as "answering" it. Heuristic, not guaranteed correct.
- System messages are excluded from all participant stats (they're not
  authored by a real participant).
"""
from __future__ import annotations

from collections import Counter, defaultdict
from datetime import timedelta

from app.analytics.types import AnalyzableMessage
from app.cleaning.detectors import analyze_message
from app.cleaning.normalize import normalize_message_text
from app.models.analytics import ChatAnalytics, ChatOverview, ParticipantStats

SESSION_GAP_HOURS = 6
QUESTION_ANSWER_WINDOW_MINUTES = 30
_WEEKDAY_NAMES = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]


def _typing_style_tags(
    avg_len: float,
    emoji_per_msg: float,
    laughter_ratio: float,
    question_ratio: float,
    sarcasm_ratio: float,
    active_hour: int | None,
) -> list[str]:
    tags: list[str] = []
    if avg_len < 15:
        tags.append("concise")
    elif avg_len > 60:
        tags.append("elaborate")
    if emoji_per_msg > 0.5:
        tags.append("emoji-heavy")
    if laughter_ratio > 0.15:
        tags.append("frequent laugher")
    if question_ratio > 0.2:
        tags.append("curious / asks a lot of questions")
    if sarcasm_ratio > 0.1:
        tags.append("possibly sarcastic (low-confidence heuristic)")
    if active_hour is not None:
        if 0 <= active_hour < 5:
            tags.append("night owl")
        elif 5 <= active_hour < 9:
            tags.append("early bird")
    if not tags:
        tags.append("balanced / no strong pattern detected")
    return tags


def compute_chat_analytics(messages: list[AnalyzableMessage]) -> ChatAnalytics:
    ordered = sorted((m for m in messages if m.message_type != "system"), key=lambda m: m.timestamp)

    participants = sorted({m.sender for m in ordered})

    # Pre-compute per-message derived signals once.
    norm_cache = {}
    signal_cache = {}
    for m in ordered:
        norm_cache[m.message_id] = normalize_message_text(m.text)
        signal_cache[m.message_id] = analyze_message(m.text) if m.text else None

    # Questions answered: single chat-wide pass.
    answered_by: Counter[str] = Counter()
    for i, m in enumerate(ordered):
        sig = signal_cache.get(m.message_id)
        if not sig or not sig.is_question:
            continue
        window_end = m.timestamp + timedelta(minutes=QUESTION_ANSWER_WINDOW_MINUTES)
        for nxt in ordered[i + 1 :]:
            if nxt.timestamp > window_end:
                break
            if nxt.sender != m.sender:
                answered_by[nxt.sender] += 1
                break

    # Conversation starts + reply times: single chat-wide pass.
    conversation_starts: Counter[str] = Counter()
    reply_times: defaultdict[str, list[float]] = defaultdict(list)
    prev: AnalyzableMessage | None = None
    for m in ordered:
        if prev is None:
            conversation_starts[m.sender] += 1
        else:
            gap = m.timestamp - prev.timestamp
            if gap > timedelta(hours=SESSION_GAP_HOURS):
                conversation_starts[m.sender] += 1
            elif m.sender != prev.sender:
                reply_times[m.sender].append(gap.total_seconds() / 60.0)
        prev = m

    participant_stats: list[ParticipantStats] = []
    for name in participants:
        own = [m for m in ordered if m.sender == name]
        text_msgs = [m for m in own if m.message_type == "text" and m.text.strip()]
        media_msgs = [m for m in own if m.message_type == "media"]
        deleted_msgs = [m for m in own if m.message_type == "deleted"]

        norms = [norm_cache[m.message_id] for m in text_msgs]
        signals = [signal_cache[m.message_id] for m in text_msgs if signal_cache[m.message_id]]

        total_messages = len(own)
        avg_len = sum(n.char_count for n in norms) / len(norms) if norms else 0.0
        emoji_count = sum(len(n.emojis) for n in norms)
        links_shared = sum(len(n.urls) for n in norms)

        gif_count = sum(1 for m in media_msgs if m.media_placeholder and "gif" in m.media_placeholder.lower())
        voice_note_count = sum(
            1 for m in media_msgs if m.media_placeholder and "audio" in m.media_placeholder.lower()
        )
        image_count = sum(
            1
            for m in media_msgs
            if m.media_placeholder and any(k in m.media_placeholder.lower() for k in ("image", "photo"))
        )

        questions_asked = sum(1 for s in signals if s.is_question)
        profanity_total = sum(s.profanity_count for s in signals)
        laughter_count = sum(1 for s in signals if s.has_laughter)
        sarcasm_count = sum(1 for s in signals if s.is_sarcastic)
        sentiment_score = sum(s.sentiment_compound for s in signals) / len(signals) if signals else 0.0

        # Hour / weekday distribution over ALL of this participant's messages
        # (text + media + deleted — timing patterns don't require text).
        hourly = Counter(m.timestamp.hour for m in own)
        weekday = Counter(_WEEKDAY_NAMES[m.timestamp.weekday()] for m in own)
        active_hour = hourly.most_common(1)[0][0] if hourly else None
        active_weekday = weekday.most_common(1)[0][0] if weekday else None

        days_active = {m.timestamp.date() for m in own}
        active_days = len(days_active)
        span_days = (max(days_active) - min(days_active)).days + 1 if days_active else 0
        messages_per_day = total_messages / span_days if span_days else float(total_messages)

        # Longest streak of consecutive calendar days with >=1 message.
        longest_streak = 0
        if days_active:
            sorted_days = sorted(days_active)
            current_streak = 1
            longest_streak = 1
            for prev_day, day in zip(sorted_days, sorted_days[1:]):
                if (day - prev_day).days == 1:
                    current_streak += 1
                else:
                    current_streak = 1
                longest_streak = max(longest_streak, current_streak)

        # Longest silence: biggest gap between this participant's own
        # consecutive messages.
        longest_silence_hours = None
        own_sorted = sorted(own, key=lambda m: m.timestamp)
        if len(own_sorted) >= 2:
            gaps = [
                (b.timestamp - a.timestamp).total_seconds() / 3600.0
                for a, b in zip(own_sorted, own_sorted[1:])
            ]
            longest_silence_hours = max(gaps) if gaps else None

        avg_reply = reply_times.get(name, [])
        n_text = len(text_msgs)
        participant_stats.append(
            ParticipantStats(
                name=name,
                total_messages=total_messages,
                text_messages=len(text_msgs),
                media_messages=len(media_msgs),
                deleted_messages=len(deleted_msgs),
                avg_message_length_chars=round(avg_len, 1),
                avg_reply_time_minutes=round(sum(avg_reply) / len(avg_reply), 1) if avg_reply else None,
                messages_per_day=round(messages_per_day, 2),
                active_days=active_days,
                hourly_distribution=dict(sorted(hourly.items())),
                weekday_distribution=dict(weekday),
                active_hour=active_hour,
                active_weekday=active_weekday,
                emoji_count=emoji_count,
                gif_count=gif_count,
                voice_note_count=voice_note_count,
                image_count=image_count,
                links_shared=links_shared,
                questions_asked=questions_asked,
                questions_answered=answered_by.get(name, 0),
                conversation_starts=conversation_starts.get(name, 0),
                profanity_count=profanity_total,
                profanity_rate_per_100_messages=round(profanity_total / n_text * 100, 2) if n_text else 0.0,
                sentiment_score=round(sentiment_score, 3),
                typing_style=_typing_style_tags(
                    avg_len=avg_len,
                    emoji_per_msg=(emoji_count / n_text) if n_text else 0.0,
                    laughter_ratio=(laughter_count / n_text) if n_text else 0.0,
                    question_ratio=(questions_asked / n_text) if n_text else 0.0,
                    sarcasm_ratio=(sarcasm_count / n_text) if n_text else 0.0,
                    active_hour=active_hour,
                ),
                longest_streak_days=longest_streak,
                longest_silence_hours=round(longest_silence_hours, 1) if longest_silence_hours else None,
            )
        )

    all_norms = [norm_cache[m.message_id] for m in ordered if m.message_type == "text"]
    timestamps = [m.timestamp for m in ordered]
    total_days = (max(timestamps).date() - min(timestamps).date()).days + 1 if timestamps else 0
    most_active = max(participant_stats, key=lambda p: p.total_messages).name if participant_stats else None

    overview = ChatOverview(
        total_messages=len(ordered),
        total_text_messages=sum(1 for m in ordered if m.message_type == "text"),
        total_media_messages=sum(1 for m in ordered if m.message_type == "media"),
        total_deleted_messages=sum(1 for m in ordered if m.message_type == "deleted"),
        total_system_messages=sum(1 for m in messages if m.message_type == "system"),
        participants=participants,
        date_range={
            "start": min(timestamps).isoformat() if timestamps else None,
            "end": max(timestamps).isoformat() if timestamps else None,
        },
        total_days=total_days,
        most_active_participant=most_active,
        total_links=sum(len(n.urls) for n in all_norms),
        total_emojis=sum(len(n.emojis) for n in all_norms),
    )

    return ChatAnalytics(overview=overview, participants=participant_stats)
