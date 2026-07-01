"""
Lightweight, DB-agnostic message shape the analytics engine consumes.

Keeping this separate from the SQLAlchemy `Message` model means the engine
is unit-testable with plain Python objects and doesn't need a live DB/session
to run — the API layer is responsible for converting DB rows into these.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class AnalyzableMessage:
    message_id: int
    sender: str
    timestamp: datetime
    text: str
    message_type: str  # "text" | "media" | "deleted" | "system"
    mentions: list[str] = field(default_factory=list)
    media_placeholder: str | None = None
