"""Pydantic response schemas for the relationship engine."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class SharedTopic(BaseModel):
    topic: str
    count: int


class InsideJoke(BaseModel):
    phrase: str
    count: int
    first_seen: datetime
    last_seen: datetime


class RelationshipEdge(BaseModel):
    participant_a: str
    participant_b: str

    reply_count_a_to_b: int
    reply_count_b_to_a: int
    avg_reply_speed_a_to_b_minutes: float | None
    avg_reply_speed_b_to_a_minutes: float | None

    mentions_a_to_b: int
    mentions_b_to_a: int

    conversation_frequency: int
    longest_conversation_messages: int
    longest_conversation_duration_hours: float

    mutual_engagement_score: float
    support_score: float
    conflict_score: float

    shared_topics: list[SharedTopic]
    inside_jokes: list[InsideJoke]


class RelationshipGraph(BaseModel):
    nodes: list[str]
    edges: list[RelationshipEdge]
    # weighted-degree centrality (0-1, 1 = most interaction volume in the chat) per participant
    centrality: dict[str, float]
