"""
Gemini free-tier provider.

Uses the legacy but still-fully-supported `generateContent` REST endpoint
(not the newer Interactions API) — simpler for a one-shot "give me JSON back"
call, and less likely to have breaking changes land under us. Verified
against Google's live docs as of this writing:
https://ai.google.dev/gemini-api/docs/generate-content/text-generation

Setup: get a free key at https://aistudio.google.com/apikey, then set
GEMINI_API_KEY (and optionally GEMINI_MODEL) in backend/.env.

Default model is gemini-2.5-flash rather than the newer gemini-3.5-flash:
free-tier availability for 2.5-flash was directly confirmed at the time this
was written, and 3.5-flash's free-tier status wasn't independently verified.
If you've confirmed a newer model is free on your account (check
https://aistudio.google.com/rate-limit), set GEMINI_MODEL to switch.
"""
from __future__ import annotations

import json
import os

import httpx

from app.ai.providers.base import AIProvider, AIProviderError

DEFAULT_MODEL = "gemini-2.5-flash"
API_BASE = "https://generativelanguage.googleapis.com/v1beta/models"


class GeminiProvider(AIProvider):
    name = "gemini"

    def __init__(self, api_key: str | None = None, model: str | None = None, client: httpx.Client | None = None):
        self.api_key = api_key or os.environ.get("GEMINI_API_KEY")
        self.model = model or os.environ.get("GEMINI_MODEL", DEFAULT_MODEL)
        # trust_env=False: don't inherit system/VPN proxy env vars. This is a
        # personal local tool talking directly to Google's public API -- no
        # legitimate reason to route through an inherited proxy, and a
        # malformed proxy env var (seen in some sandboxed/corporate setups)
        # would otherwise crash client construction entirely instead of just
        # failing the request.
        self._client = client or httpx.Client(timeout=60.0, trust_env=False)

    def generate_json(self, prompt: str) -> dict:
        if not self.api_key:
            raise AIProviderError(
                "No Gemini API key configured. Get a free key at "
                "https://aistudio.google.com/apikey and set GEMINI_API_KEY in backend/.env."
            )

        url = f"{API_BASE}/{self.model}:generateContent"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json"},
        }
        headers = {"x-goog-api-key": self.api_key, "Content-Type": "application/json"}

        try:
            response = self._client.post(url, json=payload, headers=headers)
        except httpx.HTTPError as exc:
            raise AIProviderError(f"Could not reach Gemini API: {exc}") from exc

        if response.status_code == 401 or response.status_code == 403:
            raise AIProviderError("Gemini API key was rejected. Double-check GEMINI_API_KEY in backend/.env.")
        if response.status_code == 429:
            raise AIProviderError("Gemini free-tier rate limit hit. Wait a bit and try again.")
        if response.status_code != 200:
            raise AIProviderError(f"Gemini API returned {response.status_code}: {response.text[:300]}")

        try:
            body = response.json()
        except ValueError as exc:
            raise AIProviderError("Gemini API returned a non-JSON response.") from exc

        candidates = body.get("candidates") or []
        if not candidates:
            feedback = body.get("promptFeedback", {})
            raise AIProviderError(f"Gemini returned no candidates (possibly blocked): {feedback}")

        parts = candidates[0].get("content", {}).get("parts", [])
        text = "".join(p.get("text", "") for p in parts).strip()
        if not text:
            raise AIProviderError("Gemini returned an empty response.")

        try:
            return json.loads(text)
        except json.JSONDecodeError as exc:
            raise AIProviderError(
                f"Gemini's response wasn't valid JSON despite responseMimeType=json: {text[:300]}"
            ) from exc
