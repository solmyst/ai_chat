"""
Builds the prompt for a single "ask anything" question.

Retrieval-scoped, not a full reprocessing: the model gets the same compact
stats/relationships/topics context every report gets, PLUS a small set of
keyword-retrieved messages relevant to *this specific question*, PLUS the
recent conversation history for follow-ups. Never the full transcript.
"""
from __future__ import annotations

import json

from app.ai.prompts.voice_guide import QA_VOICE_GUIDE

MAX_HISTORY_TURNS = 6


def build_qa_prompt(
    question: str,
    context: dict,
    retrieved_messages: list[dict],
    history: list[dict] | None = None,
) -> str:
    history = (history or [])[-MAX_HISTORY_TURNS:]
    history_block = ""
    if history:
        lines = [f"{'You' if h['role'] == 'user' else 'Assistant'}: {h['content']}" for h in history]
        history_block = "Recent conversation so far:\n" + "\n".join(lines) + "\n\n"

    return f"""You are answering a question about a personal group chat export, for the person \
who owns it. You have pre-computed statistics, relationship metrics, topics, and a timeline for \
the whole chat, plus a small set of messages retrieved specifically because they're relevant to \
this question — not the full transcript.

{QA_VOICE_GUIDE}
Answer directly and specifically, grounded only in the data given. If the data doesn't actually \
support a confident answer, say so plainly rather than guessing.

{history_block}CHAT DATA (stats, relationships, topics, timeline):
{json.dumps(context, indent=2, default=str)}

MESSAGES RETRIEVED FOR THIS QUESTION:
{json.dumps(retrieved_messages, indent=2, default=str)}

QUESTION: {question}

Respond with ONLY a JSON object: {{"answer": "your answer here"}}
"""
