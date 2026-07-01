"""Pydantic schemas for generated reports."""
from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel


class ReportModeInfo(BaseModel):
    id: str
    name: str
    description: str


class Report(BaseModel):
    id: int
    chat_id: int
    mode: str
    provider: str
    sections: dict[str, Any]
    created_at: datetime


class ReportSummary(BaseModel):
    id: int
    chat_id: int
    mode: str
    provider: str
    created_at: datetime


class GeneratePromptResponse(BaseModel):
    """Returned for the manual-bridge flow: the prompt to copy, nothing stored yet."""

    mode: str
    chat_id: int
    prompt: str


class GenerateReportRequest(BaseModel):
    mode: str
    provider: str  # "gemini" | "manual"


class ManualReportRequest(BaseModel):
    mode: str
    raw_response: str
