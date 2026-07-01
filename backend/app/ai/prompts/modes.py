"""
Report mode definitions. Every mode produces the SAME JSON section schema
(see report_service.SECTION_KEYS) so the frontend renderer stays generic —
only the persona/tone instruction changes per mode. This keeps 11 report
"flavors" as 11 short text blocks instead of 11 different schemas to maintain.
"""
from __future__ import annotations

from dataclasses import dataclass

from app.ai.prompts.voice_guide import WRAPPED_VOICE_GUIDE


@dataclass
class ReportMode:
    id: str
    name: str
    description: str
    persona: str  # the tone/lens instruction injected into the prompt
    # Optional overrides for modes that need a different section schema than
    # the shared 12-key default (see ai/prompt_builder.py). None means "use
    # the default" -- every mode from Phase 4 relies on that default.
    section_keys: list[str] | None = None
    section_guidance: str | None = None
    voice_guide: str | None = None


REPORT_MODES: dict[str, ReportMode] = {
    "funny": ReportMode(
        id="funny",
        name="Funny Report",
        description="Lighthearted, meme-y, Spotify-Wrapped-style highlights.",
        persona="Write like a witty friend doing a Spotify-Wrapped-style recap. Be playful, "
        "use humor, lean into the funniest and most absurd moments. Light roasting is fine, "
        "cruelty is not.",
    ),
    "deep_analysis": ReportMode(
        id="deep_analysis",
        name="Deep Analysis",
        description="Thorough, balanced, data-grounded breakdown.",
        persona="Write as a thoughtful, balanced analyst. Ground every claim in the provided "
        "statistics and samples. Avoid overclaiming — flag where evidence is thin.",
    ),
    "relationship_analysis": ReportMode(
        id="relationship_analysis",
        name="Relationship Analysis",
        description="Focused on dynamics between participants.",
        persona="Write as a relationship-dynamics analyst. Focus on how participants interact: "
        "reciprocity, support, conflict, closeness, and how those dynamics shift over time.",
    ),
    "psychology_report": ReportMode(
        id="psychology_report",
        name="Psychology Report",
        description="Personality and behavioral patterns, non-clinical.",
        persona="Write as a psychologically-informed observer describing communication styles, "
        "emotional tendencies, and behavioral patterns. Explicitly note you are not making "
        "clinical diagnoses — this is observational, not medical.",
    ),
    "roast_mode": ReportMode(
        id="roast_mode",
        name="Roast Mode",
        description="Comedic roast — sharp but affectionate.",
        persona="Write a comedic roast of each participant based on their chat habits. Be sharp "
        "and funny, but affectionate, not genuinely mean — this should read like something "
        "friends would laugh at together, not something that would hurt someone.",
    ),
    "therapist_mode": ReportMode(
        id="therapist_mode",
        name="Therapist Mode",
        description="Warm, reflective, growth-oriented.",
        persona="Write as a warm, non-judgmental therapist reflecting the group's dynamics back "
        "to them. Focus on emotional patterns, growth opportunities, and healthy vs. strained "
        "dynamics. Gentle, never diagnostic.",
    ),
    "executive_summary": ReportMode(
        id="executive_summary",
        name="Executive Summary",
        description="Crisp, high-signal, business-memo tone.",
        persona="Write like a crisp executive memo: short, high-signal, no fluff. Lead with the "
        "most important findings. Use plain, direct language.",
    ),
    "detective_mode": ReportMode(
        id="detective_mode",
        name="Detective Mode",
        description="Investigative — clues, patterns, deductions.",
        persona="Write as a detective piecing together clues from the evidence. Frame findings "
        "as deductions from specific observed patterns. Playful noir tone is welcome.",
    ),
    "story_mode": ReportMode(
        id="story_mode",
        name="Story Mode",
        description="Narrative retelling of the chat's story.",
        persona="Write as a narrative storyteller recounting this chat's story — its arc, its "
        "characters, its turning points. Still ground it in the real data provided.",
    ),
    "product_manager_analysis": ReportMode(
        id="product_manager_analysis",
        name="Product Manager Analysis",
        description="Framed as engagement/retention metrics and 'growth loops'.",
        persona="Write as a product manager analyzing this chat like a product: engagement, "
        "retention, power users, drop-off, growth loops. Slightly tongue-in-cheek but genuinely "
        "insightful.",
    ),
    "sociologist_analysis": ReportMode(
        id="sociologist_analysis",
        name="Sociologist Analysis",
        description="Group dynamics, roles, and social structure.",
        persona="Write as a sociologist studying this group's social structure: roles, norms, "
        "power dynamics, in-jokes as cultural artifacts, how the group's culture evolved.",
    ),
    "friendship_analysis": ReportMode(
        id="friendship_analysis",
        name="Friendship Analysis",
        description="Focused on the health and texture of the friendship(s).",
        persona="Write focused specifically on the quality and texture of the friendship(s) in "
        "this chat: what makes it work, what's fragile, what's genuinely special about it.",
    ),
}


WRAPPED_SECTION_KEYS = [
    "cover",
    "executive_summary",
    "group_snapshot",
    "conversation_story",
    "cast_of_characters",
    "relationship_map",
    "conversation_dna",
    "hidden_patterns",
    "timeline",
    "topic_evolution",
    "funniest_moments",
    "awards",
    "interesting_statistics",
    "ai_insights",
    "predictions",
    "final_letter",
]

WRAPPED_SECTION_GUIDANCE = """\
Section-by-section shape (use these exact top-level keys; substructure is your call, but
follow the intent of each):

- cover: {"title": a short evocative name for this chat, "tagline": one killer sentence
  capturing what this chat actually is, "participants": [names], "period": human-readable
  date range}. The tagline is the single most important sentence in the whole report -- make
  it count.
- executive_summary: 3-5 paragraphs, magazine-intro style. Overall personality of the group,
  communication style, emotional tone, humor, what makes THIS chat unique. No statistics
  dumped here -- interpretation, not a report.
- group_snapshot: {"highlights": [{"label": ..., "value": ..., "note": a one-line human
  translation of why this number matters}], "narrative": a short paragraph tying the numbers
  together}. Use the snapshot/overview data given -- don't recompute or invent numbers.
- conversation_story: a narrative of how this chat evolved using the eras data given (quiet
  periods, active periods, peak period) -- describe the JOURNEY, not a list of dates. Use
  phrases that evoke change over time, not a chronology of timestamps.
- cast_of_characters: an object keyed by participant name, each value: {"role": their role in
  the group, "communication_style": ..., "personality": ..., "contribution": ..., "strengths":
  ..., "weaknesses": ..., "fun_observations": ..., "signature_behavior": ..., "favorite_emoji":
  use the given top_emoji verbatim, "typical_reply_speed": a human description (not a number)
  of their given avg_reply_time_minutes, "archetype": use the given archetype label verbatim,
  don't invent a different one}.
- relationship_map: {"narrative": overall read on how this group relates to each other, using
  the given relationship metrics, closest_pair and most_playful_pair, "pairs": [{"pair":
  [name, name], "description": what's actually going on between these two, grounded in their
  given metrics}]}.
- conversation_dna: {"if_this_chat_were_a_person": a vivid character sketch -- how they'd talk,
  what kind of friend they'd be, their sense of humor -- synthesized from the group's aggregate
  personality (sentiment, humor, support/conflict balance across the group)}.
- hidden_patterns: a list of specific, surprising observations. Use the hidden_pattern_hints
  given (who replies first after silence, weekend vs weekday behavior) as real findings to
  interpret -- don't just restate them, explain what they reveal.
- timeline: a narrative walk through the given timeline events in chronological order --
  tell it like a story, not a bulleted log.
- topic_evolution: {"narrative": ..., "rising": use the given rising topics, "fading": use the
  given fading topics, "returning": use the given returning topics} -- explain what the shift
  in topics reveals about the group, don't just list the topic names.
- funniest_moments: a list of the funniest moments from the representative_messages given, each
  with why it's funny -- specific, not generic.
- awards: a list matching the given awards data EXACTLY on title and winner -- your only job
  per award is writing an entertaining "reason" grounded in the given basis. Do not invent new
  awards or change winners.
- interesting_statistics: a curated list (5-8 max) of the most memorable numbers from everything
  given -- not everything, just what's actually surprising or fun.
- ai_insights: a list of paragraphs explaining WHY things happened -- interpret the patterns,
  don't just restate them. This is the "explain the friendship" section.
- predictions: a short list of playful, clearly-speculative predictions about this group's
  future, grounded in the trends given (not absolute claims).
- final_letter: a heartfelt closing paragraph, documentary-narrator-finishing-the-story energy.
  Should leave the reader smiling. This is the emotional landing, don't rush it.
"""


def get_mode(mode_id: str) -> ReportMode:
    if mode_id not in REPORT_MODES:
        raise KeyError(f"Unknown report mode '{mode_id}'. Available: {', '.join(REPORT_MODES)}")
    return REPORT_MODES[mode_id]


REPORT_MODES["wrapped"] = ReportMode(
    id="wrapped",
    name="Wrapped",
    description="Spotify-Wrapped-style cinematic story of this chat -- the flagship report.",
    persona="You're writing the flagship report for this chat: a Spotify-Wrapped-style, "
    "documentary-narrator-meets-funniest-friend story of this specific group.",
    section_keys=WRAPPED_SECTION_KEYS,
    section_guidance=WRAPPED_SECTION_GUIDANCE,
    voice_guide=WRAPPED_VOICE_GUIDE,
)
