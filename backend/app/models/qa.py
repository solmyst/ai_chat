"""Pydantic schemas for the Ask Anything feature."""
from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel


class HistoryTurn(BaseModel):
    role: str  # "user" | "assistant"
    content: str


class AskRequest(BaseModel):
    question: str
    provider: str  # "gemini" | "manual"
    history: list[HistoryTurn] = []


class AskPromptResponse(BaseModel):
    """Returned for the manual-bridge flow: the prompt to copy, nothing stored yet."""

    chat_id: int
    question: str
    prompt: str


class AskAnswerResponse(BaseModel):
    id: int
    chat_id: int
    question: str
    answer: str
    provider: str
    created_at: datetime


class ManualAskRequest(BaseModel):
    question: str
    raw_response: str
