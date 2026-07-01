from datetime import datetime

from app.ai.retrieval import extract_keywords, mentions_participant, search_messages
from app.analytics.types import AnalyzableMessage


def _m(mid, sender, ts, text):
    return AnalyzableMessage(message_id=mid, sender=sender, timestamp=datetime.fromisoformat(ts), text=text, message_type="text")


def test_extract_keywords_strips_stopwords():
    kws = extract_keywords("find every joke about Goa")
    assert "goa" in kws
    assert "joke" in kws
    assert "the" not in kws
    assert "about" not in kws  # not a stopword length check but should still work reasonably


def test_search_messages_ranks_by_keyword_hits():
    messages = [
        _m(0, "Alice", "2024-01-01T09:00:00", "remember the Goa trip joke"),
        _m(1, "Bob", "2024-01-01T09:01:00", "totally unrelated message about weather"),
        _m(2, "Alice", "2024-01-02T09:00:00", "another Goa joke for you"),
    ]
    results = search_messages(messages, "find every joke about Goa")
    assert results[0].message_id in (0, 2)
    assert all("goa" in m.text.lower() or "joke" in m.text.lower() for m in results[:2])


def test_search_messages_no_keyword_match_falls_back_to_recent():
    messages = [_m(i, "Alice", f"2024-01-0{i+1}T09:00:00", "hello there") for i in range(3)]
    results = search_messages(messages, "xyzxyzxyz", limit=2)
    assert len(results) == 2
    assert results[-1].message_id == 2  # most recent last


def test_search_messages_respects_limit():
    messages = [_m(i, "Alice", f"2024-01-01T{9+i:02d}:00:00", "goa goa goa") for i in range(10)]
    results = search_messages(messages, "goa", limit=3)
    assert len(results) == 3


def test_mentions_participant_case_insensitive():
    result = mentions_participant("what does bob think about this", ["Alice", "Bob", "Charlie"])
    assert result == ["Bob"]


def test_mentions_participant_none_found():
    assert mentions_participant("random question", ["Alice", "Bob"]) == []


def test_search_messages_empty_input():
    assert search_messages([], "anything") == []
