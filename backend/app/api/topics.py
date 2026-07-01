from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.analytics.types import AnalyzableMessage
from app.db.models import Chat
from app.db.session import get_db
from app.models.topics import TopicsResult
from app.topics.engine import extract_topics

router = APIRouter(prefix="/api", tags=["topics"])


@router.get("/chats/{chat_id}/topics", response_model=TopicsResult)
def get_topics(chat_id: int, db: Session = Depends(get_db)):
    chat = db.get(Chat, chat_id)
    if chat is None:
        raise HTTPException(status_code=404, detail="Chat not found")
    messages = [
        AnalyzableMessage(
            message_id=m.message_id, sender=m.sender, timestamp=m.timestamp, text=m.text,
            message_type=m.message_type, mentions=m.mentions or [], media_placeholder=m.media_placeholder,
        )
        for m in chat.messages
    ]
    return extract_topics(messages)
