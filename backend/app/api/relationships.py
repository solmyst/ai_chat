from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.analytics.types import AnalyzableMessage
from app.db.models import Chat
from app.db.session import get_db
from app.models.relationships import RelationshipGraph
from app.relationships.engine import compute_relationship_graph

router = APIRouter(prefix="/api", tags=["relationships"])


def _to_analyzable(chat: Chat) -> list[AnalyzableMessage]:
    return [
        AnalyzableMessage(
            message_id=m.message_id, sender=m.sender, timestamp=m.timestamp, text=m.text,
            message_type=m.message_type, mentions=m.mentions or [], media_placeholder=m.media_placeholder,
        )
        for m in chat.messages
    ]


@router.get("/chats/{chat_id}/relationships", response_model=RelationshipGraph)
def get_relationships(chat_id: int, db: Session = Depends(get_db)):
    chat = db.get(Chat, chat_id)
    if chat is None:
        raise HTTPException(status_code=404, detail="Chat not found")
    return compute_relationship_graph(_to_analyzable(chat))
