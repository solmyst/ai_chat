"""Pydantic response schemas for topic extraction."""
from __future__ import annotations

from pydantic import BaseModel


class TopicFrequency(BaseModel):
    topic: str
    count: int


class TopicTimeseriesPoint(BaseModel):
    month: str  # "YYYY-MM"
    counts: dict[str, int]  # topic -> count for that month


class TopicsResult(BaseModel):
    topics: list[TopicFrequency]
    timeseries: list[TopicTimeseriesPoint]
    total_messages_analyzed: int
    total_tagged_messages: int
