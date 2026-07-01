"""
Report generation endpoints.

Two ways to generate a report, both producing the same stored Report shape:
- provider="gemini": calls the Gemini free-tier API server-side, stores the
  result immediately.
- provider="manual": returns the built prompt for the user to paste into
  claude.ai themselves (their existing subscription, $0 marginal cost); a
  second call (POST .../reports/manual) accepts the pasted-back response and
  stores it the same way a Gemini call would have.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.ai.parse_manual import ManualResponseParseError, parse_manual_response
from app.ai.prompt_builder import build_prompt
from app.ai.prompts.modes import REPORT_MODES, get_mode
from app.ai.providers.base import AIProviderError
from app.ai.providers.gemini import GeminiProvider
from app.ai.report_service import build_report_context
from app.analytics.types import AnalyzableMessage
from app.db.models import Chat
from app.db.models import Report as ReportRow
from app.db.session import get_db
from app.models.report import (
    GeneratePromptResponse,
    GenerateReportRequest,
    ManualReportRequest,
    Report,
    ReportModeInfo,
    ReportSummary,
)

router = APIRouter(prefix="/api", tags=["reports"])


def _to_analyzable(chat: Chat) -> list[AnalyzableMessage]:
    return [
        AnalyzableMessage(
            message_id=m.message_id, sender=m.sender, timestamp=m.timestamp, text=m.text,
            message_type=m.message_type, mentions=m.mentions or [], media_placeholder=m.media_placeholder,
        )
        for m in chat.messages
    ]


def _get_chat_or_404(chat_id: int, db: Session) -> Chat:
    chat = db.get(Chat, chat_id)
    if chat is None:
        raise HTTPException(status_code=404, detail="Chat not found")
    return chat


@router.get("/reports/modes", response_model=list[ReportModeInfo])
def list_report_modes():
    return [ReportModeInfo(id=m.id, name=m.name, description=m.description) for m in REPORT_MODES.values()]


@router.post("/chats/{chat_id}/reports/generate")
def generate_report(chat_id: int, body: GenerateReportRequest, db: Session = Depends(get_db)):
    chat = _get_chat_or_404(chat_id, db)
    try:
        mode = get_mode(body.mode)
    except KeyError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    messages = _to_analyzable(chat)
    context = build_report_context(messages)
    prompt = build_prompt(mode, context)

    if body.provider == "manual":
        return GeneratePromptResponse(mode=mode.id, chat_id=chat_id, prompt=prompt)

    if body.provider == "gemini":
        provider = GeminiProvider()
        try:
            sections = provider.generate_json(prompt)
        except AIProviderError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc
        row = ReportRow(chat_id=chat_id, mode=mode.id, provider="gemini", sections=sections)
        db.add(row)
        db.commit()
        db.refresh(row)
        return Report(id=row.id, chat_id=row.chat_id, mode=row.mode, provider=row.provider,
                      sections=row.sections, created_at=row.created_at)

    raise HTTPException(status_code=400, detail=f"Unknown provider '{body.provider}'. Use 'gemini' or 'manual'.")


@router.post("/chats/{chat_id}/reports/manual", response_model=Report)
def submit_manual_report(chat_id: int, body: ManualReportRequest, db: Session = Depends(get_db)):
    _get_chat_or_404(chat_id, db)
    try:
        get_mode(body.mode)
    except KeyError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    try:
        sections = parse_manual_response(body.raw_response)
    except ManualResponseParseError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    row = ReportRow(chat_id=chat_id, mode=body.mode, provider="manual", sections=sections)
    db.add(row)
    db.commit()
    db.refresh(row)
    return Report(id=row.id, chat_id=row.chat_id, mode=row.mode, provider=row.provider,
                  sections=row.sections, created_at=row.created_at)


@router.get("/chats/{chat_id}/reports", response_model=list[ReportSummary])
def list_reports(chat_id: int, db: Session = Depends(get_db)):
    _get_chat_or_404(chat_id, db)
    rows = (
        db.query(ReportRow)
        .filter(ReportRow.chat_id == chat_id)
        .order_by(ReportRow.created_at.desc())
        .all()
    )
    return [
        ReportSummary(id=r.id, chat_id=r.chat_id, mode=r.mode, provider=r.provider, created_at=r.created_at)
        for r in rows
    ]


@router.get("/reports/{report_id}", response_model=Report)
def get_report(report_id: int, db: Session = Depends(get_db)):
    row = db.get(ReportRow, report_id)
    if row is None:
        raise HTTPException(status_code=404, detail="Report not found")
    return Report(id=row.id, chat_id=row.chat_id, mode=row.mode, provider=row.provider,
                  sections=row.sections, created_at=row.created_at)
