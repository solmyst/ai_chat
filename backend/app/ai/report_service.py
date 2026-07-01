"""Orchestrates context building -> prompt construction -> provider call."""
from __future__ import annotations

from app.ai.context import build_report_context
from app.ai.prompt_builder import build_prompt
from app.ai.prompts.modes import get_mode
from app.ai.providers.base import AIProvider
from app.analytics.types import AnalyzableMessage
from app.wrapped.engine import build_wrapped_context


def build_context_for_mode(messages: list[AnalyzableMessage], mode_id: str) -> dict:
    """The Wrapped mode needs the richer wrapped/engine.py context (archetypes,
    awards, eras, hidden patterns); every other mode uses the standard report
    context from Phase 4."""
    if mode_id == "wrapped":
        return build_wrapped_context(messages)
    return build_report_context(messages)


def build_prompt_for_chat(messages: list[AnalyzableMessage], mode_id: str) -> str:
    mode = get_mode(mode_id)
    context = build_context_for_mode(messages, mode_id)
    return build_prompt(mode, context)


def generate_report_sections(messages: list[AnalyzableMessage], mode_id: str, provider: AIProvider) -> dict:
    prompt = build_prompt_for_chat(messages, mode_id)
    return provider.generate_json(prompt)
