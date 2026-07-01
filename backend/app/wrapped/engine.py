"""
Assembles the full Wrapped context: everything from analytics/relationships/
topics/timeline (Phases 2-3) plus the Wrapped-specific derived data in this
module (archetypes, awards, eras, hidden patterns, topic evolution labels).

This is the single "backend provides the data" object handed to the prompt
builder -- the LLM's only job is turning it into a story, per the project's
explicit requirement not to rely on the LLM for facts.
"""
from __future__ import annotations

from app.ai.samples import pick_representative_samples
from app.analytics.engine import compute_chat_analytics
from app.analytics.types import AnalyzableMessage
from app.relationships.engine import compute_relationship_graph
from app.timeline.engine import build_timeline
from app.topics.engine import extract_topics
from app.wrapped.archetypes import classify_archetypes
from app.wrapped.awards import compute_awards
from app.wrapped.eras import compute_eras, compute_snapshot, label_topic_evolution
from app.wrapped.patterns import find_first_after_silence, weekend_vs_weekday_ratio
from app.wrapped.signals import compute_participant_signals


def _closest_pair(relationships) -> dict | None:
    if not relationships.edges:
        return None
    best = max(relationships.edges, key=lambda e: e.mutual_engagement_score)
    if best.mutual_engagement_score <= 0:
        return None
    return {
        "pair": [best.participant_a, best.participant_b],
        "mutual_engagement_score": best.mutual_engagement_score,
        "shared_sessions": best.conversation_frequency,
    }


def _most_playful_pair(relationships) -> dict | None:
    candidates = [e for e in relationships.edges if e.inside_jokes]
    if not candidates:
        return None
    best = max(candidates, key=lambda e: len(e.inside_jokes))
    return {
        "pair": [best.participant_a, best.participant_b],
        "inside_joke_count": len(best.inside_jokes),
        "sample_phrases": [j.phrase for j in best.inside_jokes[:3]],
    }


def build_wrapped_context(messages: list[AnalyzableMessage]) -> dict:
    analytics = compute_chat_analytics(messages)
    relationships = compute_relationship_graph(messages)
    topics = extract_topics(messages)
    timeline = build_timeline(messages)
    samples = pick_representative_samples(messages, timeline)
    signals = compute_participant_signals(messages)

    archetypes = classify_archetypes(analytics, relationships, signals)
    awards = compute_awards(analytics, relationships, signals)
    eras = compute_eras(messages)
    snapshot = compute_snapshot(messages)
    topic_evolution = label_topic_evolution(topics)
    first_after_silence = find_first_after_silence(messages)
    weekend_ratio = weekend_vs_weekday_ratio(messages)

    archetype_by_name = {a.name: a for a in archetypes}
    signal_by_name = signals

    participants_enriched = []
    for p in analytics.participants:
        d = p.model_dump(mode="json")
        arch = archetype_by_name.get(p.name)
        sig = signal_by_name.get(p.name)
        d["archetype"] = arch.archetype if arch else None
        d["archetype_basis"] = arch.basis if arch else None
        d["top_emoji"] = sig.top_emoji if sig else None
        d["top_emoji_count"] = sig.top_emoji_count if sig else 0
        d["night_fraction"] = sig.night_fraction if sig else 0.0
        d["chaos_index"] = sig.chaos_index if sig else 0.0
        participants_enriched.append(d)

    return {
        "overview": analytics.overview.model_dump(mode="json"),
        "participants": participants_enriched,
        "relationships": [e.model_dump(mode="json") for e in relationships.edges],
        "centrality": relationships.centrality,
        "closest_pair": _closest_pair(relationships),
        "most_playful_pair": _most_playful_pair(relationships),
        "top_topics": [t.model_dump(mode="json") for t in topics.topics[:10]],
        "topic_evolution": topic_evolution,
        "timeline": [e.model_dump(mode="json") for e in timeline],
        "eras": [{"period": e.period, "message_count": e.message_count, "level": e.level} for e in eras],
        "snapshot": {
            "peak_period": snapshot.peak_period,
            "peak_message_count": snapshot.peak_message_count,
            "quietest_gap_hours": snapshot.quietest_gap_hours,
            "quietest_gap_start": snapshot.quietest_gap_start,
            "quietest_gap_end": snapshot.quietest_gap_end,
            "longest_conversation_messages": snapshot.longest_conversation_messages,
            "longest_conversation_duration_hours": snapshot.longest_conversation_duration_hours,
        },
        "hidden_pattern_hints": {
            "first_after_silence": first_after_silence,
            "weekend_vs_weekday": weekend_ratio,
        },
        "awards": [{"title": a.title, "winner": a.winner, "basis": a.basis} for a in awards],
        "representative_messages": samples,
    }
