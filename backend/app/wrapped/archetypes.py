"""
Rule-based "conversation archetype" classifier.

Deliberately heuristic and for entertainment/insight, not a psychological
instrument -- same spirit as typing_style tags in analytics/engine.py, just
richer. Every score is grounded in real computed signals (never invented),
and the archetype label plus a factual `basis` string are handed to the LLM,
which writes the narrative profile but does not get to pick the label
itself -- this is the "backend decides the data, LLM writes the prose" split
requested for the Wrapped report.

Assignment is greedy-unique: sort participants by their best-fit score and
assign archetypes in that order, skipping archetypes already taken where
possible, so a small group chat doesn't end up with three "Main Character"
labels. Falls back to "The Wildcard" once every specific archetype is either
exhausted or nobody scores meaningfully on it.
"""
from __future__ import annotations

from dataclasses import dataclass

from app.models.analytics import ChatAnalytics
from app.models.relationships import RelationshipGraph
from app.wrapped.signals import ParticipantSignals

WILDCARD = "The Wildcard"


@dataclass
class ArchetypeResult:
    name: str
    archetype: str
    basis: str


def _rank(values: dict[str, float]) -> dict[str, float]:
    """Normalizes to 0..1 by rank (0 = lowest, 1 = highest). 0.5 for a single value."""
    if len(values) <= 1:
        return {k: 0.5 for k in values}
    ordered = sorted(values.items(), key=lambda kv: kv[1])
    n = len(ordered) - 1
    return {name: i / n for i, (name, _) in enumerate(ordered)}


def classify_archetypes(
    analytics: ChatAnalytics,
    relationships: RelationshipGraph,
    signals: dict[str, ParticipantSignals],
) -> list[ArchetypeResult]:
    names = [p.name for p in analytics.participants]
    if not names:
        return []

    stats_by_name = {p.name: p for p in analytics.participants}

    avg_support: dict[str, float] = {}
    avg_conflict: dict[str, float] = {}
    for name in names:
        edges = [e for e in relationships.edges if name in (e.participant_a, e.participant_b)]
        avg_support[name] = sum(e.support_score for e in edges) / len(edges) if edges else 0.0
        avg_conflict[name] = sum(e.conflict_score for e in edges) / len(edges) if edges else 0.0

    r_messages = _rank({n: stats_by_name[n].total_messages for n in names})
    r_centrality = _rank({n: relationships.centrality.get(n, 0.0) for n in names})
    r_starts = _rank({n: stats_by_name[n].conversation_starts for n in names})
    r_laughter = _rank({n: signals[n].laughter_ratio for n in names})
    r_sentiment = _rank({n: stats_by_name[n].sentiment_score for n in names})
    r_support = _rank(avg_support)
    r_conflict = _rank(avg_conflict)
    r_night = _rank({n: signals[n].night_fraction for n in names})
    r_chaos = _rank({n: signals[n].chaos_index for n in names})
    r_silence = _rank({n: stats_by_name[n].longest_silence_hours or 0.0 for n in names})
    r_reply_speed_fast = _rank({n: -(stats_by_name[n].avg_reply_time_minutes or 1e9) for n in names})
    r_questions = _rank({n: stats_by_name[n].questions_asked for n in names})

    def basis(name: str, text: str) -> str:
        return text

    candidates: dict[str, dict[str, float]] = {}
    for n in names:
        low_msgs = 1 - r_messages[n]
        candidates[n] = {
            "The Main Character": r_messages[n] * 0.4 + r_centrality[n] * 0.3 + r_starts[n] * 0.3,
            "The Comedian": r_laughter[n] * 0.6 + r_sentiment[n] * 0.2 + r_chaos[n] * 0.2,
            "The Therapist": r_support[n] * 0.6 + r_sentiment[n] * 0.2 + (1 - r_conflict[n]) * 0.2,
            "The Ghost": low_msgs * 0.5 + r_silence[n] * 0.5,
            "The Night Owl": r_night[n],
            "The Chaos Machine": r_chaos[n],
            "The Planner": r_starts[n] * 0.5 + r_questions[n] * 0.3 + r_messages[n] * 0.2,
            "The Listener": low_msgs * 0.5 + r_reply_speed_fast[n] * 0.3 + r_support[n] * 0.2,
        }

    assigned: dict[str, str] = {}
    used_archetypes: set[str] = set()
    order = sorted(names, key=lambda n: max(candidates[n].values()), reverse=True)
    for n in order:
        ranked_types = sorted(candidates[n].items(), key=lambda kv: kv[1], reverse=True)
        pick = next((t for t, score in ranked_types if t not in used_archetypes and score > 0.3), None)
        if pick is None:
            pick = ranked_types[0][0] if ranked_types[0][1] > 0.3 else WILDCARD
        assigned[n] = pick
        used_archetypes.add(pick)

    bases = {
        "The Main Character": lambda n: basis(n, f"{stats_by_name[n].total_messages} messages sent, "
            f"highest interaction centrality in the group ({relationships.centrality.get(n, 0):.2f})"),
        "The Comedian": lambda n: basis(n, f"laughter appears in {signals[n].laughter_ratio*100:.0f}% of their messages"),
        "The Therapist": lambda n: basis(n, f"average support score of {avg_support[n]:.1f} across their relationships"),
        "The Ghost": lambda n: basis(n, f"longest gap between their own messages: {stats_by_name[n].longest_silence_hours or 0:.0f} hours"),
        "The Night Owl": lambda n: basis(n, f"{signals[n].night_fraction*100:.0f}% of their messages sent between midnight and 5am"),
        "The Chaos Machine": lambda n: basis(n, f"chaos index of {signals[n].chaos_index:.2f} (profanity, sarcasm, laughter, emoji density combined)"),
        "The Planner": lambda n: basis(n, f"started {stats_by_name[n].conversation_starts} conversations, asked {stats_by_name[n].questions_asked} questions"),
        "The Listener": lambda n: basis(n, f"only {stats_by_name[n].total_messages} messages but replies in "
            f"{stats_by_name[n].avg_reply_time_minutes or 0:.0f} min on average when they do"),
        WILDCARD: lambda n: basis(n, "doesn't fit a single mold -- a genuine mix"),
    }

    return [ArchetypeResult(name=n, archetype=assigned[n], basis=bases[assigned[n]](n)) for n in names]
