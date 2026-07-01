"""
Text normalization: unicode, whitespace, URL/emoji extraction.

This does NOT delete anything from the database — it derives a normalized
view of each message's text plus extracted metadata (urls, emoji list) that
the analytics/detectors modules consume. The raw text always stays intact in
the DB.
"""
from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass, field

import emoji as emoji_lib

_URL_RE = re.compile(r"https?://\S+|www\.\S+")
_WHITESPACE_RE = re.compile(r"[ \t]+")
_MULTI_NEWLINE_RE = re.compile(r"\n{3,}")


@dataclass
class NormalizedText:
    normalized: str  # unicode-normalized, whitespace-collapsed text
    urls: list[str] = field(default_factory=list)
    emojis: list[str] = field(default_factory=list)
    word_count: int = 0
    char_count: int = 0


def normalize_message_text(text: str) -> NormalizedText:
    if not text:
        return NormalizedText(normalized="")

    # NFC keeps visual/semantic equivalence (unlike NFKC, which can alter
    # meaning e.g. fullwidth digits) — good enough for consistent comparison
    # and length counting without mangling emoji or non-Latin scripts.
    text = unicodedata.normalize("NFC", text)

    urls = _URL_RE.findall(text)
    emojis = [e["emoji"] for e in emoji_lib.emoji_list(text)]

    collapsed = _WHITESPACE_RE.sub(" ", text)
    collapsed = _MULTI_NEWLINE_RE.sub("\n\n", collapsed)
    collapsed = collapsed.strip()

    return NormalizedText(
        normalized=collapsed,
        urls=urls,
        emojis=emojis,
        word_count=len(collapsed.split()) if collapsed else 0,
        char_count=len(collapsed),
    )
