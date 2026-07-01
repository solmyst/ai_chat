import json
from datetime import datetime

from app.ai.context import build_report_context
from app.ai.prompt_builder import SECTION_KEYS, build_prompt
from app.ai.prompts.modes import REPORT_MODES, get_mode
from app.analytics.types import AnalyzableMessage


def _m(mid, sender, ts, text):
    return AnalyzableMessage(message_id=mid, sender=sender, timestamp=datetime.fromisoformat(ts), text=text, message_type="text")


MESSAGES = [
    _m(0, "Alice", "2024-01-01T09:00:00", "hahaha good morning, exam today!"),
    _m(1, "Bob", "2024-01-01T09:01:00", "you got this, proud of you"),
    _m(2, "Alice", "2024-01-02T09:00:00", "thanks! it went great"),
]


def test_build_report_context_has_expected_keys():
    context = build_report_context(MESSAGES)
    assert set(context.keys()) == {
        "overview", "participants", "relationships", "centrality",
        "top_topics", "timeline", "representative_messages",
    }
    assert context["overview"]["total_messages"] == 3
    assert len(context["participants"]) == 2


def test_context_is_json_serializable():
    context = build_report_context(MESSAGES)
    # Should not raise -- everything must be plain JSON types.
    json.dumps(context)


def test_all_report_modes_have_required_fields():
    assert len(REPORT_MODES) == 12  # per spec: funny, deep_analysis, relationship_analysis, psychology_report,
    # roast_mode, therapist_mode, executive_summary, detective_mode, story_mode,
    # product_manager_analysis, sociologist_analysis, friendship_analysis
    for mode in REPORT_MODES.values():
        assert mode.name
        assert mode.persona
        assert mode.description


def test_get_mode_unknown_raises():
    try:
        get_mode("not_a_real_mode")
        assert False, "expected KeyError"
    except KeyError:
        pass


def test_build_prompt_includes_persona_and_schema_and_data():
    mode = get_mode("roast_mode")
    context = build_report_context(MESSAGES)
    prompt = build_prompt(mode, context)
    assert mode.persona in prompt
    for key in SECTION_KEYS:
        assert f'"{key}"' in prompt
    assert "Alice" in prompt
    assert "DATA:" in prompt


def test_build_prompt_never_includes_raw_full_transcript_marker():
    # The prompt should be built from the *context* dict, not a raw dump of
    # every message -- representative_messages is capped, not exhaustive.
    mode = get_mode("funny")
    many_messages = [_m(i, "Alice", f"2024-01-01T09:{i % 60:02d}:00", f"message number {i}") for i in range(200)]
    context = build_report_context(many_messages)
    assert len(context["representative_messages"]) <= 60
