from datetime import datetime

from app.ai.prompt_builder import build_prompt
from app.ai.prompts.modes import WRAPPED_SECTION_KEYS, get_mode
from app.ai.report_service import build_context_for_mode, build_prompt_for_chat
from app.analytics.types import AnalyzableMessage


def _m(mid, sender, ts, text):
    return AnalyzableMessage(message_id=mid, sender=sender, timestamp=datetime.fromisoformat(ts), text=text, message_type="text")


MESSAGES = [
    _m(0, "Alice", "2024-01-01T09:00:00", "hahaha good morning, exam today?"),
    _m(1, "Bob", "2024-01-01T09:01:00", "you got this, proud of you"),
]


def test_wrapped_mode_registered_with_16_sections():
    mode = get_mode("wrapped")
    assert mode.section_keys == WRAPPED_SECTION_KEYS
    assert len(WRAPPED_SECTION_KEYS) == 16


def test_wrapped_prompt_includes_voice_guide_and_all_sections():
    mode = get_mode("wrapped")
    context = build_context_for_mode(MESSAGES, "wrapped")
    prompt = build_prompt(mode, context)
    assert "bhai" in prompt or "yaar" in prompt  # voice guide present
    for key in WRAPPED_SECTION_KEYS:
        assert f'"{key}"' in prompt
    assert "cast_of_characters" in prompt


def test_wrapped_prompt_forbids_robotic_phrases_instruction_present():
    mode = get_mode("wrapped")
    context = build_context_for_mode(MESSAGES, "wrapped")
    prompt = build_prompt(mode, context)
    assert "As an AI" in prompt  # listed as a forbidden phrase, should appear in the instruction


def test_build_context_for_mode_uses_wrapped_engine_for_wrapped():
    context = build_context_for_mode(MESSAGES, "wrapped")
    assert "awards" in context
    assert "archetype" in context["participants"][0]


def test_build_context_for_mode_uses_standard_context_for_other_modes():
    context = build_context_for_mode(MESSAGES, "funny")
    assert "archetype" not in context.get("participants", [{}])[0] if context.get("participants") else True
    assert "top_topics" in context


def test_non_wrapped_prompt_unaffected_by_wrapped_changes():
    prompt = build_prompt_for_chat(MESSAGES, "roast_mode")
    assert "conclusion" in prompt  # old default schema still intact
    assert "cast_of_characters" not in prompt
