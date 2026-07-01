"""Pydantic response schemas for the timeline/milestone builder."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class TimelineEvent(BaseModel):
    date: datetime
    category: str
    participants: list[str]
    snippet: str  # the triggering message text, truncated
