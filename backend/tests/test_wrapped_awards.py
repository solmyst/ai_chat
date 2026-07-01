from datetime import datetime

from app.analytics.engine import compute_chat_analytics
from app.analytics.types import AnalyzableMessage
from app.relationships.engine import compute_relationship_graph
from app.wrapped.awards import compute_awards
from app.wrapped.signals import compute_participant_signals


def _m(mid, sender, ts, text):
    return AnalyzableMessage(message_id=mid, sender=sender, timestamp=datetime.fromisoformat(ts), text=text, message_type="text")


MESSAGES = (
    [_m(i, "Alice", f"2024-01-01T{9+i%10:02d}:00:00", f"question number {i}?") for i in range(20)]
    + [_m(100 + i, "Bob", f"2024-01-01T{9+i%10:02d}:02:00", "hahaha lmao 😂😂") for i in range(20)]
    + [_m(200, "Charlie", "2024-01-01T09:10:00", "hi")]
    + [_m(201, "Charlie", "2024-03-01T09:10:00", "back after ages")]
)


def _build(messages):
    analytics = compute_chat_analytics(messages)
    relationships = compute_relationship_graph(messages)
    signals = compute_participant_signals(messages)
    return compute_awards(analytics, relationships, signals)


def test_awards_have_title_winner_basis():
    awards = _build(MESSAGES)
    assert len(awards) > 0
    for a in awards:
        assert a.title
        assert a.winner
        assert a.basis


def test_main_character_is_highest_volume_sender():
    awards = {a.title: a.winner for a in _build(MESSAGES)}
    assert awards["The Main Character"] in ("Alice", "Bob")  # both sent 20; either is a valid winner


def test_professional_ghost_is_charlie():
    awards = {a.title: a.winner for a in _build(MESSAGES)}
    assert awards["Professional Ghost"] == "Charlie"


def test_emoji_champion_requires_positive_and_picks_bob():
    awards = {a.title: a.winner for a in _build(MESSAGES)}
    assert awards.get("Emoji Champion") == "Bob"


def test_question_master_is_alice():
    awards = {a.title: a.winner for a in _build(MESSAGES)}
    assert awards["Question Master"] == "Alice"


def test_no_duplicate_award_titles():
    awards = _build(MESSAGES)
    titles = [a.title for a in awards]
    assert len(titles) == len(set(titles))


def test_empty_input_returns_empty_list():
    assert compute_awards(
        compute_chat_analytics([]), compute_relationship_graph([]), compute_participant_signals([])
    ) == []
