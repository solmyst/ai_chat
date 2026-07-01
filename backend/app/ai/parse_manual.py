"""
Parses whatever text the user pastes back from a manual Claude.ai session.
Claude often wraps JSON in a ```json ... ``` fence even when asked not to —
strip that before parsing, and give a clear error if it's still not valid JSON.
"""
from __future__ import annotations

import json
import re

_FENCE_RE = re.compile(r"^```(?:json)?\s*|\s*```$", re.MULTILINE)


class ManualResponseParseError(Exception):
    pass


def parse_manual_response(raw_text: str) -> dict:
    cleaned = _FENCE_RE.sub("", raw_text.strip()).strip()
    try:
        parsed = json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise ManualResponseParseError(
            f"That doesn't look like valid JSON (error near: {exc.msg}). "
            "Paste exactly what the assistant returned, including the outer { }."
        ) from exc
    if not isinstance(parsed, dict):
        raise ManualResponseParseError("Expected a JSON object at the top level.")
    return parsed
