from datetime import datetime

from app.analytics.types import AnalyzableMessage
from app.relationships.engine import compute_relationship_graph


def _m(mid, sender, ts, text, mentions=None):
    return AnalyzableMessage(
        message_id=mid, sender=sender, timestamp=datetime.fromisoformat(ts),
        text=text, message_type="text", mentions=mentions or [],
    )


def _edge(result, a, b):
    return next(
        e for e in result.edges
        if {e.participant_a, e.participant_b} == {a, b}
    )


MESSAGES = [
    # Session 1 (Jan 1, 09:00-09:11): Alice<->Bob direct exchange; Charlie
    # is present but only ever talks to Alice, never Bob.
    _m(0, "Alice", "2024-01-01T09:00:00", "hey Bob, you around?"),
    _m(1, "Bob", "2024-01-01T09:02:00", "yep what's up"),
    _m(2, "Alice", "2024-01-01T09:03:00", "you got this on the exam btw, proud of you"),
    _m(3, "Bob", "2024-01-01T09:05:00", "thanks means a lot"),
    _m(4, "Charlie", "2024-01-01T09:10:00", "hi Alice"),
    _m(5, "Alice", "2024-01-01T09:11:00", "hey Charlie"),
    # Session 2 (Jan 5): Alice<->Bob, inside-joke phrase, occurrence 1-2
    _m(6, "Alice", "2024-01-05T10:00:00", "remember the great pizza incident"),
    _m(7, "Bob", "2024-01-05T10:01:00", "hahaha the great pizza incident, never forget"),
    # Session 3 (Jan 6, >6h gap from session 2): Alice<->Bob, occurrence 3-4
    _m(8, "Alice", "2024-01-06T10:00:00", "still thinking about the great pizza incident"),
    _m(9, "Bob", "2024-01-06T10:01:00", "the great pizza incident really was something"),
]


def test_graph_has_all_participants_as_nodes():
    result = compute_relationship_graph(MESSAGES)
    assert set(result.nodes) == {"Alice", "Bob", "Charlie"}


def test_alice_bob_reply_counts():
    result = compute_relationship_graph(MESSAGES)
    edge = _edge(result, "Alice", "Bob")
    assert edge.reply_count_a_to_b + edge.reply_count_b_to_a >= 2


def test_alice_bob_conversation_frequency_three_sessions():
    result = compute_relationship_graph(MESSAGES)
    edge = _edge(result, "Alice", "Bob")
    assert edge.conversation_frequency == 3


def test_charlie_bob_adjacency_artifact_but_zero_mutual_engagement():
    # Known limitation (documented in ARCHITECTURE.md): reply detection is
    # adjacency-based, not true reply-threading (WhatsApp .txt exports don't
    # have one). Charlie's message happens to immediately follow Bob's in
    # the raw sequence even though Charlie is actually replying to Alice --
    # that shows up as one Bob->Charlie "reply" and inflates
    # conversation_frequency to 1. mutual_engagement_score is the more
    # reliable signal here: since it's one-directional with no reciprocity,
    # it correctly comes out to 0.0.
    result = compute_relationship_graph(MESSAGES)
    edge = _edge(result, "Bob", "Charlie")
    assert edge.conversation_frequency == 1
    assert edge.mutual_engagement_score == 0.0


def test_alice_charlie_have_one_shared_session():
    result = compute_relationship_graph(MESSAGES)
    edge = _edge(result, "Alice", "Charlie")
    assert edge.conversation_frequency == 1


def test_support_score_detected():
    result = compute_relationship_graph(MESSAGES)
    edge = _edge(result, "Alice", "Bob")
    assert edge.support_score > 0


def test_inside_joke_detected_across_days():
    result = compute_relationship_graph(MESSAGES)
    edge = _edge(result, "Alice", "Bob")
    phrases = [j.phrase for j in edge.inside_jokes]
    assert any("pizza incident" in p for p in phrases)


def test_centrality_present_for_all_nodes():
    result = compute_relationship_graph(MESSAGES)
    assert set(result.centrality.keys()) == {"Alice", "Bob", "Charlie"}
    assert max(result.centrality.values()) == 1.0


def test_single_participant_no_edges():
    solo = [_m(0, "Alice", "2024-01-01T09:00:00", "talking to myself")]
    result = compute_relationship_graph(solo)
    assert result.edges == []
    assert result.nodes == ["Alice"]


def test_empty_input():
    result = compute_relationship_graph([])
    assert result.nodes == []
    assert result.edges == []
