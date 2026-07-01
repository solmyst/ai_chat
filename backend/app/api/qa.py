"""
Ask Anything endpoints. Same two-provider pattern as reports.py: Gemini is
answered and stored server-side; manual returns a prompt to copy, then a
second call accepts the pasted-back answer and stores it identically.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.ai.parse_manual import ManualResponseParseError, parse_manual_response
from app.ai.providers.base import AIProviderError
from app.ai.providers.gemini import GeminiProvider
from app.ai.qa_service import answer_question, build_qa_prompt_for_chat
from app.analytics.types import AnalyzableMessage
from app.db.models import Chat, QAExchange
from app.db.session import get_db
from app.models.qa import AskAnswerResponse, AskPromptResponse, AskRequest, ManualAskRequest

router = APIRouter(prefix="/api", tags=["ask"])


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


def _row_to_response(row: QAExchange) -> AskAnswerResponse:
    return AskAnswerResponse(
        id=row.id, chat_id=row.chat_id, question=row.question, answer=row.answer,
        provider=row.provider, created_at=row.created_at,
    )


@router.post("/chats/{chat_id}/ask")
def ask_question(chat_id: int, body: AskRequest, db: Session = Depends(get_db)):
    chat = _get_chat_or_404(chat_id, db)
    messages = _to_analyzable(chat)
    history = [h.model_dump() for h in body.history]

    if body.provider == "manual":
        prompt = build_qa_prompt_for_chat(messages, body.question, history)
        return AskPromptResponse(chat_id=chat_id, question=body.question, prompt=prompt)

    if body.provider == "gemini":
        provider = GeminiProvider()
        try:
            answer = answer_question(messages, body.question, provider, history)
        except AIProviderError as exc:
            raise HTTPException(status_code=502, detail=str(exc)) from exc
        row = QAExchange(chat_id=chat_id, question=body.question, answer=answer, provider="gemini")
        db.add(row)
        db.commit()
        db.refresh(row)
        return _row_to_response(row)

    raise HTTPException(status_code=400, detail=f"Unknown provider '{body.provider}'. Use 'gemini' or 'manual'.")


@router.post("/chats/{chat_id}/ask/manual", response_model=AskAnswerResponse)
def submit_manual_answer(chat_id: int, body: ManualAskRequest, db: Session = Depends(get_db)):
    _get_chat_or_404(chat_id, db)
    try:
        parsed = parse_manual_response(body.raw_response)
    except ManualResponseParseError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    answer = parsed.get("answer")
    if not isinstance(answer, str) or not answer.strip():
        raise HTTPException(status_code=422, detail="Pasted response didn't include a usable 'answer' field.")

    row = QAExchange(chat_id=chat_id, question=body.question, answer=answer, provider="manual")
    db.add(row)
    db.commit()
    db.refresh(row)
    return _row_to_response(row)


@router.get("/chats/{chat_id}/ask/history", response_model=list[AskAnswerResponse])
def get_ask_history(chat_id: int, db: Session = Depends(get_db)):
    _get_chat_or_404(chat_id, db)
    rows = (
        db.query(QAExchange)
        .filter(QAExchange.chat_id == chat_id)
        .order_by(QAExchange.created_at.asc())
        .all()
    )
    return [_row_to_response(r) for r in rows]
