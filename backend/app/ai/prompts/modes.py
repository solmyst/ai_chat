"""
Report mode definitions. Every mode produces the SAME JSON section schema
(see report_service.SECTION_KEYS) so the frontend renderer stays generic —
only the persona/tone instruction changes per mode. This keeps 11 report
"flavors" as 11 short text blocks instead of 11 different schemas to maintain.
"""
from __future__ import annotations

from dataclasses import dataclass


@dataclass
class ReportMode:
    id: str
    name: str
    description: str
    persona: str  # the tone/lens instruction injected into the prompt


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


def get_mode(mode_id: str) -> ReportMode:
    if mode_id not in REPORT_MODES:
        raise KeyError(f"Unknown report mode '{mode_id}'. Available: {', '.join(REPORT_MODES)}")
    return REPORT_MODES[mode_id]
