"""
Deterministic award-winner computation.

Same "backend decides the data, LLM writes the prose" split as archetypes.py:
this module picks WHO wins WHAT and WHY (a factual `basis`), so the LLM's job
in the Wrapped prompt is only to write an entertaining explanation grounded
in that basis -- it never gets to invent a winner.
"""
from __future__ import annotations

from dataclasses import dataclass

from app.models.analytics import ChatAnalytics
from app.models.relationships import RelationshipGraph
from app.wrapped.signals import ParticipantSignals


@dataclass
class AwardResult:
    title: str
    winner: str
    basis: str


def compute_awards(
    analytics: ChatAnalytics,
    relationships: RelationshipGraph,
    signals: dict[str, ParticipantSignals],
) -> list[AwardResult]:
    participants = analytics.participants
    if not participants:
        return []

    stats_by_name = {p.name: p for p in participants}
    names = list(stats_by_name.keys())

    avg_support = {}
    avg_conflict = {}
    for name in names:
        edges = [e for e in relationships.edges if name in (e.participant_a, e.participant_b)]
        avg_support[name] = sum(e.support_score for e in edges) / len(edges) if edges else 0.0
        avg_conflict[name] = sum(e.conflict_score for e in edges) / len(edges) if edges else 0.0

    awards: list[AwardResult] = []

    def add_max(title: str, key_fn, basis_fn, require_positive: bool = False):
        best_name = max(names, key=key_fn)
        value = key_fn(best_name)
        if require_positive and value <= 0:
            return
        awards.append(AwardResult(title=title, winner=best_name, basis=basis_fn(best_name, value)))

    def add_min(title: str, key_fn, basis_fn, exclude_zero: bool = False):
        pool = [n for n in names if not exclude_zero or key_fn(n) > 0]
        if not pool:
            return
        best_name = min(pool, key=key_fn)
        value = key_fn(best_name)
        awards.append(AwardResult(title=title, winner=best_name, basis=basis_fn(best_name, value)))

    add_max(
        "The Main Character",
        lambda n: stats_by_name[n].total_messages,
        lambda n, v: f"sent {v} messages, more than anyone else in the chat",
    )
    add_min(
        "Fastest Replier",
        lambda n: stats_by_name[n].avg_reply_time_minutes if stats_by_name[n].avg_reply_time_minutes is not None else 1e9,
        lambda n, v: f"averages a {v:.1f}-minute reply time",
    )
    add_max(
        "Emoji Champion",
        lambda n: signals[n].top_emoji_count,
        lambda n, v: f"used {signals[n].top_emoji or 'an emoji'} {v} times -- their unmistakable signature",
        require_positive=True,
    )
    add_max(
        "Professional Ghost",
        lambda n: stats_by_name[n].longest_silence_hours or 0,
        lambda n, v: f"once went {v:.0f} hours between their own messages",
    )
    add_max(
        "Conversation Starter",
        lambda n: stats_by_name[n].conversation_starts,
        lambda n, v: f"kicked off {v} separate conversations",
    )
    add_max(
        "The Therapist",
        lambda n: avg_support.get(n, 0),
        lambda n, v: f"averages a support score of {v:.1f} across their relationships in the group",
        require_positive=True,
    )
    add_min(
        "Drama Diffuser",
        lambda n: avg_conflict.get(n, 1e9),
        lambda n, v: f"the lowest average conflict score in the group ({v:.1f})",
    )
    add_max(
        "Most Wholesome",
        lambda n: stats_by_name[n].sentiment_score,
        lambda n, v: f"the most consistently positive sentiment score in the chat ({v:.2f})",
    )
    add_max(
        "Chaos Creator",
        lambda n: signals[n].chaos_index,
        lambda n, v: f"tops the chaos index at {v:.2f} -- profanity, sarcasm, laughter and emoji density combined",
        require_positive=True,
    )
    add_max(
        "Night Owl Award",
        lambda n: signals[n].night_fraction,
        lambda n, v: f"sends {v*100:.0f}% of their messages between midnight and 5am",
        require_positive=True,
    )
    add_max(
        "Plot Twist Generator",
        lambda n: signals[n].sarcasm_ratio,
        lambda n, v: f"the highest rate of sarcasm-flagged messages in the chat",
        require_positive=True,
    )
    add_max(
        "Question Master",
        lambda n: stats_by_name[n].questions_asked,
        lambda n, v: f"asked {v} questions -- more than anyone else in the chat",
        require_positive=True,
    )

    return awards
