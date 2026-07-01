"""
Heuristic, rule-based message classifiers.

Everything here is regex/lexicon-based, not ML — deliberately, since this
runs locally on every message with zero API cost. Accuracy is "good enough
for aggregate statistics and vibes," not ground truth. Sarcasm detection in
particular is flagged as low-confidence: true sarcasm detection needs context
and tone that text heuristics can't reliably capture. Treat `is_sarcastic`
as a rough signal, not a fact.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer

_analyzer = SentimentIntensityAnalyzer()

_QUESTION_WORDS = (
    "what", "why", "how", "when", "where", "who", "which", "whose",
    "can", "could", "would", "should", "is", "are", "do", "does", "did",
    "will", "shall", "any idea", "anyone know",
)
_GREETING_RE = re.compile(
    r"^\s*(hi+|he+llo+|hey+|yo+|sup|good\s?morning|good\s?afternoon|good\s?evening|gm|namaste)\b",
    re.IGNORECASE,
)
_LAUGHTER_RE = re.compile(
    r"\b(ha){2,}\b|\b(he){2,}\b|\blol+\b|\blmao+\b|\brofl\b|\blmfao\b|😂|🤣|💀(?=.{0,3}$)",
    re.IGNORECASE,
)
# Deliberately mild/short — this is for an aggregate "profanity score" stat,
# not content moderation. Extend the list if you want more sensitivity.
_PROFANITY_WORDS = {
    "damn", "hell", "shit", "fuck", "fucking", "fk", "wtf", "bloody", "crap", "ass", "bastard",
}
_SARCASM_MARKERS = re.compile(
    r"\b(yeah\s?right|sure\s?jan|totally\b.*\bnot|as\s?if|/s\b|oh\s?great\b|wow\s?great\b)",
    re.IGNORECASE,
)


@dataclass
class MessageSignals:
    is_question: bool
    is_greeting: bool
    has_laughter: bool
    is_sarcastic: bool  # low-confidence heuristic, see module docstring
    profanity_count: int
    sentiment_compound: float  # VADER compound score, -1 (very negative) to +1 (very positive)


def is_question(text: str) -> bool:
    stripped = text.strip()
    if "?" in stripped:
        # Covers a bare trailing "?" as well as "?" followed by trailing
        # emoji/punctuation (e.g. "how's it going? 🎉") — both read
        # as questions in casual chat.
        return True
    first_word = stripped.split(" ", 1)[0].lower().strip("?.,!") if stripped else ""
    return first_word in _QUESTION_WORDS


def is_greeting(text: str) -> bool:
    return bool(_GREETING_RE.match(text.strip()))


def has_laughter(text: str) -> bool:
    return bool(_LAUGHTER_RE.search(text))


def is_sarcastic(text: str) -> bool:
    if _SARCASM_MARKERS.search(text):
        return True
    # Crude secondary signal: strongly positive wording + a trailing "..." or
    # excessive exclamation often reads as sarcastic in chat contexts. Very
    # rough — false positives are expected.
    if re.search(r"(great|amazing|wonderful|perfect|love\s?this)\b.*(\.\.\.|!{2,})", text, re.IGNORECASE):
        return True
    return False


def profanity_count(text: str) -> int:
    words = re.findall(r"[a-zA-Z']+", text.lower())
    return sum(1 for w in words if w in _PROFANITY_WORDS)


def sentiment_compound(text: str) -> float:
    if not text.strip():
        return 0.0
    return _analyzer.polarity_scores(text)["compound"]


def analyze_message(text: str) -> MessageSignals:
    return MessageSignals(
        is_question=is_question(text),
        is_greeting=is_greeting(text),
        has_laughter=has_laughter(text),
        is_sarcastic=is_sarcastic(text),
        profanity_count=profanity_count(text),
        sentiment_compound=sentiment_compound(text),
    )
