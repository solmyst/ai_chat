"""
Keyword lexicons for the support/conflict heuristic scores in the
relationship engine. Same caveat as everywhere else in this pipeline: these
are rough rate-based signals from a short curated list, not sentiment ground
truth. Extend if you notice obvious misses.
"""
from __future__ import annotations

SUPPORT_PHRASES = [
    "you got this", "proud of you", "here for you", "sorry to hear", "hope you feel better",
    "hope you're okay", "hope youre okay", "let me know if you need", "i'm here", "im here",
    "congratulations", "congrats", "well done", "so happy for you", "take care", "you deserve",
    "don't worry", "dont worry", "it'll be okay", "itll be okay", "sending love", "thinking of you",
]

CONFLICT_PHRASES = [
    "whatever", "you never", "you always", "unbelievable", "i'm done", "im done",
    "forget it", "not talking to you", "leave me alone", "stop it", "this is ridiculous",
    "you don't care", "you dont care", "why do you always", "i don't care anymore",
    "i dont care anymore", "done with this",
]
