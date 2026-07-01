"""Pydantic response schemas for the analytics API."""
from __future__ import annotations

from pydantic import BaseModel


class ParticipantStats(BaseModel):
    name: str

    total_messages: int
    text_messages: int
    media_messages: int
    deleted_messages: int

    avg_message_length_chars: float
    avg_reply_time_minutes: float | None

    messages_per_day: float
    active_days: int

    hourly_distribution: dict[int, int]
    weekday_distribution: dict[str, int]
    active_hour: int | None
    active_weekday: str | None

    emoji_count: int
    gif_count: int
    voice_note_count: int
    image_count: int
    links_shared: int

    questions_asked: int
    questions_answered: int
    conversation_starts: int

    profanity_count: int
    profanity_rate_per_100_messages: float
    sentiment_score: float

    typing_style: list[str]

    longest_streak_days: int
    longest_silence_hours: float | None


class ChatOverview(BaseModel):
    total_messages: int
    total_text_messages: int
    total_media_messages: int
    total_deleted_messages: int
    total_system_messages: int
    participants: list[str]
    date_range: dict[str, str | None]
    total_days: int
    most_active_participant: str | None
    total_links: int
    total_emojis: int


class ChatAnalytics(BaseModel):
    overview: ChatOverview
    participants: list[ParticipantStats]
