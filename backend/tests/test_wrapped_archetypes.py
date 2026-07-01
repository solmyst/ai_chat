from datetime import datetime

from app.analytics.engine import compute_chat_analytics
from app.analytics.types import AnalyzableMessage
from app.relationships.engine import compute_relationship_graph
from app.wrapped.archetypes import WILDCARD, classify_archetypes
from app.wrapped.signals import compute_participant_signals


def _m(mid, sender, ts, text):
    return AnalyzableMessage(message_id=mid, sender=sender, timestamp=datetime.fromisoformat(ts), text=text, message_type="text")


def _build(messages):
    analytics = compute_chat_analytics(messages)
    relationships = compute_relationship_graph(messages)
    signals = compute_participant_signals(messages)
    return classify_archetypes(analytics, relationships, signals)


# Alice: high volume, starts conversations, talks to everyone -> Main Character
# Bob: laughs constantly -> Comedian
# Charlie: almost silent, huge gap -> Ghost
MESSAGES = (
    [_m(i, "Alice", f"2024-01-01T{9+i%10:02d}:00:00", f"hey everyone, question number {i}?") for i in range(20)]
    + [_m(100 + i, "Bob", f"2024-01-01T{9+i%10:02d}:05:00", "hahaha lmao that's hilarious") for i in range(20)]
    + [_m(200, "Charlie", "2024-01-01T09:10:00", "hi")]
    + [_m(201, "Charlie", "2024-03-01T09:10:00", "back after a while")]
)


def test_every_participant_gets_an_archetype():
    results = _build(MESSAGES)
    names = {r.name for r in results}
    assert names == {"Alice", "Bob", "Charlie"}
    for r in results:
        assert r.archetype
        assert r.basis


def test_archetypes_are_distinct_when_signals_differ():
    results = {r.name: r.archetype for r in _build(MESSAGES)}
    # distinct people, distinct roles -- no two should collide here
    assert len(set(results.values())) == len(results)


def test_charlie_is_ghost_like():
    results = {r.name: r.archetype for r in _build(MESSAGES)}
    assert results["Charlie"] in ("The Ghost", "The Listener", WILDCARD)


def test_bob_is_comedian():
    results = {r.name: r.archetype for r in _build(MESSAGES)}
    assert results["Bob"] == "The Comedian"


def test_empty_input_returns_empty_list():
    assert classify_archetypes(
        compute_chat_analytics([]), compute_relationship_graph([]), compute_participant_signals([])
    ) == []


def test_single_participant_gets_wildcard_or_a_real_archetype():
    solo = [_m(0, "Alice", "2024-01-01T09:00:00", "talking to myself")]
    results = _build(solo)
    assert len(results) == 1
    assert results[0].archetype  # doesn't crash, has some label
