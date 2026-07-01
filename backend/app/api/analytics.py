"""
Analytics endpoint: computes participant/chat statistics on demand from the
stored messages. Not persisted/cached yet — chats are small enough (personal
WhatsApp exports, thousands to tens of thousands of messages) that recomputing
per request is fast. Revisit with caching if that stops being true.
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.analytics.engine import compute_chat_analytics
from app.analytics.types import AnalyzableMessage
from app.db.models import Chat
from app.db.session import get_db
from app.models.analytics import ChatAnalytics

router = APIRouter(prefix="/api", tags=["analytics"])


@router.get("/chats/{chat_id}/analytics", response_model=ChatAnalytics)
def get_chat_analytics(chat_id: int, db: Session = Depends(get_db)):
    chat = db.get(Chat, chat_id)
    if chat is None:
        raise HTTPException(status_code=404, detail="Chat not found")

    analyzable = [
        AnalyzableMessage(
            message_id=m.message_id,
            sender=m.sender,
            timestamp=m.timestamp,
            text=m.text,
            message_type=m.message_type,
            mentions=m.mentions or [],
            media_placeholder=m.media_placeholder,
        )
        for m in chat.messages
    ]
    return compute_chat_analytics(analyzable)
