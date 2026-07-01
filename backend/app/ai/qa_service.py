"""Orchestrates retrieval -> prompt building -> provider call for Ask Anything."""
from __future__ import annotations

from app.ai.context import build_report_context
from app.ai.providers.base import AIProvider, AIProviderError
from app.ai.qa_prompt import build_qa_prompt
from app.ai.retrieval import search_messages
from app.analytics.types import AnalyzableMessage


def build_qa_prompt_for_chat(
    messages: list[AnalyzableMessage], question: str, history: list[dict] | None = None
) -> str:
    context = build_report_context(messages)
    retrieved = search_messages(messages, question)
    retrieved_dicts = [
        {"sender": m.sender, "timestamp": m.timestamp.isoformat(), "text": m.text} for m in retrieved
    ]
    return build_qa_prompt(question, context, retrieved_dicts, history)


def answer_question(
    messages: list[AnalyzableMessage],
    question: str,
    provider: AIProvider,
    history: list[dict] | None = None,
) -> str:
    prompt = build_qa_prompt_for_chat(messages, question, history)
    result = provider.generate_json(prompt)
    answer = result.get("answer")
    if not isinstance(answer, str) or not answer.strip():
        raise AIProviderError("Model response didn't include a usable 'answer' field.")
    return answer
