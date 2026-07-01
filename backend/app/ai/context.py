"""
Builds the compact, structured context sent to the AI provider.

Per ARCHITECTURE.md's pipeline diagram:
  Statistics -> Relationship Graph -> Topics -> Summary -> Samples -> Prompt Builder -> AI
This is the "Summary + Samples" step: everything computed in Phases 2-3, plus
a capped set of representative messages (samples.py), collapsed into one
JSON-serializable dict. This is what actually gets sent to the model —
never the raw chat.
"""
from __future__ import annotations

from app.ai.samples import pick_representative_samples
from app.analytics.engine import compute_chat_analytics
from app.analytics.types import AnalyzableMessage
from app.relationships.engine import compute_relationship_graph
from app.timeline.engine import build_timeline
from app.topics.engine import extract_topics


def build_report_context(messages: list[AnalyzableMessage]) -> dict:
    analytics = compute_chat_analytics(messages)
    relationships = compute_relationship_graph(messages)
    topics = extract_topics(messages)
    timeline = build_timeline(messages)
    samples = pick_representative_samples(messages, timeline)

    return {
        "overview": analytics.overview.model_dump(mode="json"),
        "participants": [p.model_dump(mode="json") for p in analytics.participants],
        "relationships": [e.model_dump(mode="json") for e in relationships.edges],
        "centrality": relationships.centrality,
        "top_topics": [t.model_dump(mode="json") for t in topics.topics[:10]],
        "timeline": [e.model_dump(mode="json") for e in timeline],
        "representative_messages": samples,
    }
