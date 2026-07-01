import json
from datetime import datetime

from app.analytics.types import AnalyzableMessage
from app.wrapped.engine import build_wrapped_context


def _m(mid, sender, ts, text):
    return AnalyzableMessage(message_id=mid, sender=sender, timestamp=datetime.fromisoformat(ts), text=text, message_type="text")


MESSAGES = (
    [_m(i, "Alice", f"2024-01-01T{9+i%10:02d}:00:00", f"question number {i}?") for i in range(15)]
    + [_m(100 + i, "Bob", f"2024-01-01T{9+i%10:02d}:02:00", "hahaha lmao 😂 remember the great pizza incident") for i in range(15)]
    + [_m(200 + i, "Bob", f"2024-01-0{2+i}T09:00:00", "the great pizza incident lives on") for i in range(3)]
    + [_m(300, "Charlie", "2024-01-01T09:10:00", "hi")]
    + [_m(301, "Charlie", "2024-03-01T09:10:00", "back after ages, happy birthday btw")]
)


def test_context_has_all_expected_top_level_keys():
    context = build_wrapped_context(MESSAGES)
    expected_keys = {
        "overview", "participants", "relationships", "centrality", "closest_pair",
        "most_playful_pair", "top_topics", "topic_evolution", "timeline", "eras",
        "snapshot", "hidden_pattern_hints", "awards", "representative_messages",
    }
    assert set(context.keys()) == expected_keys


def test_context_is_json_serializable():
    context = build_wrapped_context(MESSAGES)
    json.dumps(context)  # should not raise


def test_participants_enriched_with_archetype_and_emoji():
    context = build_wrapped_context(MESSAGES)
    for p in context["participants"]:
        assert "archetype" in p
        assert "archetype_basis" in p
        assert "top_emoji" in p
        assert "chaos_index" in p
    bob = next(p for p in context["participants"] if p["name"] == "Bob")
    assert bob["top_emoji"] == "😂"


def test_awards_present_and_grounded():
    context = build_wrapped_context(MESSAGES)
    assert len(context["awards"]) > 0
    for award in context["awards"]:
        assert award["winner"] in {p["name"] for p in context["participants"]}


def test_snapshot_has_peak_period():
    context = build_wrapped_context(MESSAGES)
    assert context["snapshot"]["peak_period"] is not None


def test_empty_input_does_not_crash():
    context = build_wrapped_context([])
    assert context["participants"] == []
    assert context["awards"] == []
    assert context["snapshot"]["peak_period"] is None
