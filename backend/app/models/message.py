"""
Core data model for a single parsed chat message.

This is the canonical shape every platform parser (WhatsApp, iMessage,
Telegram, Discord, Slack, ...) must normalize into. Everything downstream
(cleaning, analytics, relationship graph, AI pipeline) depends only on this
shape, never on platform-specific formats. That's the extensibility seam
called out in ARCHITECTURE.md.
"""
from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class MessageType(str, Enum):
    TEXT = "text"
    MEDIA = "media"
    DELETED = "deleted"
    SYSTEM = "system"  # group joins/leaves, encryption notices, etc.


class ParsedMessage(BaseModel):
    """A single normalized message, platform-agnostic."""

    message_id: int = Field(..., description="Sequential ID within the chat, assigned by the parser")
    sender: str = Field(..., description="Display name of the sender as it appears in the export")
    timestamp: datetime
    text: str = Field(default="", description="Message body. Empty for media/deleted/system messages.")
    message_type: MessageType = MessageType.TEXT

    reply_to_id: Optional[int] = Field(
        default=None, description="message_id this is a detected reply to, if detectable"
    )
    mentions: list[str] = Field(default_factory=list, description="Participant names mentioned in the text")

    is_deleted: bool = False
    is_media: bool = False
    media_placeholder: Optional[str] = Field(
        default=None, description="Raw placeholder text, e.g. '<Media omitted>', 'image omitted'"
    )

    raw_line: str = Field(default="", description="Original raw line(s) for debugging/re-parsing")


class ParsedChat(BaseModel):
    """Result of parsing one exported chat file."""

    source_platform: str = Field(default="whatsapp")
    participants: list[str]
    messages: list[ParsedMessage]
    warnings: list[str] = Field(default_factory=list, description="Lines the parser couldn't confidently parse")
