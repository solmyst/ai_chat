from datetime import datetime

import pytest

from app.ai.providers.base import AIProviderError
from app.ai.qa_service import answer_question, build_qa_prompt_for_chat
from app.analytics.types import AnalyzableMessage


def _m(mid, sender, ts, text):
    return AnalyzableMessage(message_id=mid, sender=sender, timestamp=datetime.fromisoformat(ts), text=text, message_type="text")


MESSAGES = [
    _m(0, "Alice", "2024-01-01T09:00:00", "remember the great Goa trip joke"),
    _m(1, "Bob", "2024-01-01T09:01:00", "hahaha yes the Goa joke never gets old"),
    _m(2, "Alice", "2024-01-02T09:00:00", "unrelated message about weather"),
]


class _FakeProvider:
    name = "fake"

    def __init__(self, response):
        self._response = response

    def generate_json(self, prompt: str) -> dict:
        self.last_prompt = prompt
        return self._response


def test_build_qa_prompt_includes_question_and_retrieved_messages():
    prompt = build_qa_prompt_for_chat(MESSAGES, "find every joke about Goa")
    assert "find every joke about Goa" in prompt
    assert "Goa" in prompt
    assert "QUESTION:" in prompt


def test_build_qa_prompt_includes_history():
    history = [{"role": "user", "content": "who talks the most?"}, {"role": "assistant", "content": "Alice does."}]
    prompt = build_qa_prompt_for_chat(MESSAGES, "why?", history=history)
    assert "who talks the most?" in prompt
    assert "Alice does." in prompt


def test_answer_question_returns_answer_field():
    provider = _FakeProvider({"answer": "Alice and Bob joke about Goa twice."})
    result = answer_question(MESSAGES, "find every joke about Goa", provider)
    assert result == "Alice and Bob joke about Goa twice."


def test_answer_question_missing_answer_field_raises():
    provider = _FakeProvider({"not_answer": "oops"})
    with pytest.raises(AIProviderError, match="answer"):
        answer_question(MESSAGES, "who talks the most?", provider)


def test_answer_question_empty_answer_raises():
    provider = _FakeProvider({"answer": "   "})
    with pytest.raises(AIProviderError):
        answer_question(MESSAGES, "why?", provider)
