"""
Lightweight keyword-based retrieval over already-parsed messages.

Deliberately not embeddings/vector search: personal WhatsApp-scale chats
(thousands to tens of thousands of messages) don't need it, and it would add
a heavy dependency (or a paid embeddings API) for questionable benefit at
this scale. Per ARCHITECTURE.md's Q&A requirement ("retrieval ... rather than
reprocessing the entire conversation every time"), this scopes each question
down to a small relevant slice of messages instead of resending everything.
"""
from __future__ import annotations

import re
from collections import Counter

from app.analytics.types import AnalyzableMessage

_STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "to", "of", "in", "on", "for", "and", "or",
    "but", "i", "you", "it", "this", "that", "do", "does", "did", "so", "at", "be", "am",
    "with", "we", "my", "your", "me", "not", "just", "who", "what", "when", "where", "why",
    "how", "which", "find", "show", "every", "all", "chat", "has", "have", "had",
    "about", "can", "could", "please", "tell", "know", "there", "any", "some", "them",
    "us", "our", "us", "get", "got",
}
_WORD_RE = re.compile(r"[a-z0-9']+")


def extract_keywords(question: str) -> list[str]:
    words = _WORD_RE.findall(question.lower())
    return [w for w in words if w not in _STOPWORDS and len(w) > 2]


def search_messages(
    messages: list[AnalyzableMessage], question: str, limit: int = 25
) -> list[AnalyzableMessage]:
    """Ranks text messages by how many extracted keywords they contain.

    Falls back to the most recent messages if no keyword matches anything —
    an empty retrieval set would leave the model with nothing concrete to
    ground an answer in.
    """
    keywords = extract_keywords(question)
    text_msgs = [m for m in messages if m.message_type == "text" and m.text.strip()]

    if not keywords:
        return sorted(text_msgs, key=lambda m: m.timestamp)[-limit:]

    scored: list[tuple[int, AnalyzableMessage]] = []
    for m in text_msgs:
        lowered = m.text.lower()
        hits = sum(1 for kw in keywords if kw in lowered)
        if hits > 0:
            scored.append((hits, m))

    if not scored:
        return sorted(text_msgs, key=lambda m: m.timestamp)[-limit:]

    scored.sort(key=lambda t: (t[0], t[1].timestamp), reverse=True)
    return [m for _, m in scored[:limit]]


def mentions_participant(question: str, participants: list[str]) -> list[str]:
    """Case-insensitive check for which participants are named in the question."""
    lowered = question.lower()
    return [p for p in participants if p.lower() in lowered]
