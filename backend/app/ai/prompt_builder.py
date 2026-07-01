"""
Combines a report mode's persona with the structured context into the final
prompt string sent to (or copied for) the AI provider.
"""
from __future__ import annotations

import json

from app.ai.prompts.modes import ReportMode

# Every report mode produces this same section schema — only tone changes.
# Keeps the frontend renderer generic instead of needing 11 different shapes.
SECTION_KEYS = [
    "overview",
    "conversation_summary",
    "participant_profiles",
    "awards",
    "funniest_moments",
    "relationship_map",
    "interesting_statistics",
    "hidden_patterns",
    "topic_analysis",
    "timeline",
    "predictions",
    "conclusion",
]

_SCHEMA_HINT = "{\n" + ",\n".join(f'  "{k}": ...' for k in SECTION_KEYS) + "\n}"


_DEFAULT_GUIDANCE = """\
Guidance per section:
- overview: 2-3 sentence high-level summary of the chat.
- conversation_summary: a short narrative summary of what this chat is generally about.
- participant_profiles: object keyed by participant name, each a short profile in your persona's voice.
- awards: a list of fun/insightful "awards" (e.g. {"title": "...", "winner": "...", "reason": "..."}).
- funniest_moments: list of the funniest moments from the representative samples, with why they're funny.
- relationship_map: your read on the relationship dynamics, grounded in the relationship metrics given.
- interesting_statistics: list of the most interesting/surprising numbers from the data, each explained.
- hidden_patterns: patterns a casual reader wouldn't notice at a glance.
- topic_analysis: what this group actually talks about, and how that's shifted over time if visible.
- timeline: your narrative read on the detected milestones, in chronological order.
- predictions: a few lighthearted, clearly-speculative predictions about this chat's future.
- conclusion: a closing takeaway in your persona's voice.
"""


def build_prompt(mode: ReportMode, context: dict) -> str:
    section_keys = mode.section_keys or SECTION_KEYS
    section_guidance = mode.section_guidance or _DEFAULT_GUIDANCE
    schema_hint = "{\n" + ",\n".join(f'  "{k}": ...' for k in section_keys) + "\n}"
    voice_block = f"\n{mode.voice_guide}\n" if mode.voice_guide else ""

    return f"""You are analyzing a personal group chat export for the person who owns it. \
This is for personal use only — be genuinely insightful and specific, not generic.

{mode.persona}
{voice_block}
You are given pre-computed statistics, relationship metrics, topics, a timeline, and a small \
set of representative message samples — NOT the full chat transcript. Base every claim on this \
data. Do not invent participants, events, or quotes that aren't grounded in what's provided.

Respond with ONLY a single JSON object (no markdown fences, no commentary before or after) with \
exactly these top-level keys:
{schema_hint}

{section_guidance}

DATA:
{json.dumps(context, indent=2, default=str)}
"""
