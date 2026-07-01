"""
WhatsApp .txt export parser.

Handles the export format variations WhatsApp actually produces in the wild:

- Android:  "31/12/23, 23:59 - Sender: Message"        (no brackets, 24h or 12h)
- iOS:      "[31/12/23, 11:59:59 PM] Sender: Message"   (brackets, seconds, AM/PM)
- Both use "-" or an en-dash/em-dash inconsistently depending on OS locale, and
  date order (DD/MM/YY vs MM/DD/YY) depends on the exporting phone's region —
  we don't try to guess locale, we just parse whatever the timestamp pattern
  captures positionally (day/month vs month/day is disambiguated below).
- Multi-line messages: continuation lines with no leading timestamp are
  appended to the previous message.
- System/notification lines (no "Sender:" prefix) become MessageType.SYSTEM
  and are excluded from `participants`.
"""
from __future__ import annotations

import re
from datetime import datetime

from app.models.message import MessageType, ParsedChat, ParsedMessage
from app.parsers.base import ChatParser

# Matches the leading timestamp+sender segment of a WhatsApp line, e.g.:
#   "12/31/23, 11:59 PM - John Doe: hey"
#   "[12/31/23, 23:59:59] John Doe: hey"
#   "31/12/2023, 23:59 - John Doe: hey"
_LINE_RE = re.compile(
    r"""^
    \[?
    (?P<date>\d{1,4}[/.\-]\d{1,2}[/.\-]\d{1,4})
    ,?\s+
    (?P<time>\d{1,2}:\d{2}(?::\d{2})?(?:\s?[APap][Mm])?)
    \]?
    \s*[-–—]?\s*
    (?:(?P<sender>[^:]{1,64}):\s)?
    (?P<message>.*)
    $""",
    re.VERBOSE,
)

_DATE_FORMATS = [
    "%d/%m/%Y", "%d/%m/%y", "%m/%d/%Y", "%m/%d/%y",
    "%d.%m.%Y", "%d.%m.%y", "%Y-%m-%d",
]
_TIME_FORMATS = ["%H:%M:%S", "%H:%M", "%I:%M:%S %p", "%I:%M %p", "%I:%M:%S%p", "%I:%M%p"]

_MEDIA_MARKERS = (
    "media omitted", "image omitted", "video omitted", "gif omitted",
    "sticker omitted", "audio omitted", "document omitted", "contact card omitted",
    "<attached:",
)
_DELETED_MARKERS = ("this message was deleted", "you deleted this message")
_SYSTEM_MARKERS = (
    "messages and calls are end-to-end encrypted",
    "created group", "added ", "left", "removed ", "changed the subject",
    "changed this group's icon", "changed their phone number", "changed to",
    "you're now an admin", "security code changed", "changed the group description",
    "joined using this group's invite link", "changed the group's icon",
    "pinned a message", "turned on disappearing messages", "turned off disappearing messages",
)

_MENTION_RE = re.compile(r"@([A-Za-z0-9_]+(?:\s[A-Za-z0-9_]+){0,2})")


def _parse_datetime(date_str: str, time_str: str) -> datetime | None:
    date_str = date_str.strip()
    time_str = time_str.strip().upper().replace(" ", " ")  # narrow no-break space before AM/PM
    for dfmt in _DATE_FORMATS:
        try:
            d = datetime.strptime(date_str, dfmt)
        except ValueError:
            continue
        for tfmt in _TIME_FORMATS:
            try:
                t = datetime.strptime(time_str, tfmt)
                return d.replace(hour=t.hour, minute=t.minute, second=t.second)
            except ValueError:
                continue
    return None


def _classify(message: str) -> tuple[MessageType, bool, bool, str | None]:
    """Returns (message_type, is_deleted, is_media, media_placeholder)."""
    lowered = message.strip().lower()
    if any(marker in lowered for marker in _DELETED_MARKERS):
        return MessageType.DELETED, True, False, None
    if any(marker in lowered for marker in _MEDIA_MARKERS):
        return MessageType.MEDIA, False, True, message.strip()
    return MessageType.TEXT, False, False, None


def _is_system_line(sender: str | None, message: str) -> bool:
    if sender is not None:
        return False
    lowered = message.strip().lower()
    return any(marker in lowered for marker in _SYSTEM_MARKERS)


class WhatsAppParser(ChatParser):
    platform = "whatsapp"

    def can_parse(self, raw_text: str) -> bool:
        for line in raw_text.splitlines()[:20]:
            if _LINE_RE.match(line.strip()):
                return True
        return False

    def parse(self, raw_text: str) -> ParsedChat:
        messages: list[ParsedMessage] = []
        warnings: list[str] = []
        participants: set[str] = set()

        message_id = 0
        current: ParsedMessage | None = None

        for raw_line in raw_text.splitlines():
            line = raw_line.strip("﻿‎‏ ").rstrip()
            if not line:
                continue

            match = _LINE_RE.match(line)
            if not match:
                # Continuation of a multi-line message
                if current is not None:
                    current.text = f"{current.text}\n{line}".strip()
                    current.raw_line = f"{current.raw_line}\n{raw_line}"
                else:
                    warnings.append(f"Unparseable line (no active message to attach to): {line[:120]}")
                continue

            date_str, time_str, sender, message = match.group("date", "time", "sender", "message")
            timestamp = _parse_datetime(date_str, time_str)
            if timestamp is None:
                warnings.append(f"Could not parse timestamp on line: {line[:120]}")
                if current is not None:
                    current.text = f"{current.text}\n{line}".strip()
                continue

            sender = sender.strip() if sender else None
            message = message.strip()

            if _is_system_line(sender, message):
                current = ParsedMessage(
                    message_id=message_id,
                    sender="system",
                    timestamp=timestamp,
                    text=message,
                    message_type=MessageType.SYSTEM,
                    raw_line=raw_line,
                )
                messages.append(current)
                message_id += 1
                continue

            if sender is None:
                # Doesn't match a known system pattern and has no sender — keep as
                # a best-effort system message rather than dropping data silently.
                current = ParsedMessage(
                    message_id=message_id,
                    sender="system",
                    timestamp=timestamp,
                    text=message,
                    message_type=MessageType.SYSTEM,
                    raw_line=raw_line,
                )
                messages.append(current)
                message_id += 1
                warnings.append(f"Line with no detected sender treated as system: {line[:120]}")
                continue

            participants.add(sender)
            msg_type, is_deleted, is_media, placeholder = _classify(message)
            mentions = _MENTION_RE.findall(message)

            current = ParsedMessage(
                message_id=message_id,
                sender=sender,
                timestamp=timestamp,
                text="" if (is_deleted or is_media) else message,
                message_type=msg_type,
                mentions=mentions,
                is_deleted=is_deleted,
                is_media=is_media,
                media_placeholder=placeholder,
                raw_line=raw_line,
            )
            messages.append(current)
            message_id += 1

        return ParsedChat(
            source_platform=self.platform,
            participants=sorted(participants),
            messages=messages,
            warnings=warnings,
        )
