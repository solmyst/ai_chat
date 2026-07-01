"""
Parser registry: pick the right ChatParser for an uploaded file.

To add a new platform, import its parser class and add an instance to
`PARSERS`. Order matters slightly — the first parser whose `can_parse`
returns True wins.
"""
from __future__ import annotations

from app.parsers.base import ChatParser
from app.parsers.whatsapp import WhatsAppParser

PARSERS: list[ChatParser] = [
    WhatsAppParser(),
]


class UnsupportedFormatError(Exception):
    pass


def get_parser(raw_text: str) -> ChatParser:
    for parser in PARSERS:
        if parser.can_parse(raw_text):
            return parser
    raise UnsupportedFormatError(
        "Could not detect a supported chat export format. Currently supported: "
        + ", ".join(p.platform for p in PARSERS)
    )
