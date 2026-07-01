"""
Parser interface every platform-specific parser implements.

Adding a new platform (iMessage, Telegram, Discord, Slack) means writing one
new class here and registering it in `registry.py` — nothing else in the
pipeline changes, since everything downstream consumes `ParsedChat`.
"""
from __future__ import annotations

from abc import ABC, abstractmethod

from app.models.message import ParsedChat


class ChatParser(ABC):
    """Base class for a platform-specific chat export parser."""

    platform: str = "unknown"

    @abstractmethod
    def can_parse(self, raw_text: str) -> bool:
        """Cheap heuristic check: does this look like this platform's export format?"""
        raise NotImplementedError

    @abstractmethod
    def parse(self, raw_text: str) -> ParsedChat:
        """Parse raw export text into a normalized ParsedChat."""
        raise NotImplementedError
