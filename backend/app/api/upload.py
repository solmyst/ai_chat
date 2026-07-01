"""
Upload endpoint: accept an exported chat .txt file, parse it, persist it,
and return a summary. This is the entry point of the whole pipeline.
"""
from __future__ import annotations

from datetime import datetime
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile
from sqlalchemy.orm import Session
from fastapi import Depends

from app.db.models import Chat, Message
from app.db.session import DATA_DIR, get_db
from app.parsers.registry import UnsupportedFormatError, get_parser

router = APIRouter(prefix="/api", tags=["upload"])

UPLOADS_DIR = DATA_DIR / "uploads"
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)


@router.post("/upload")
async def upload_chat(file: UploadFile = File(...), db: Session = Depends(get_db)):
    if not file.filename.lower().endswith(".txt"):
        raise HTTPException(status_code=400, detail="Only .txt WhatsApp exports are supported right now.")

    raw_bytes = await file.read()
    try:
        raw_text = raw_bytes.decode("utf-8")
    except UnicodeDecodeError:
        raw_text = raw_bytes.decode("utf-8", errors="replace")

    try:
        parser = get_parser(raw_text)
    except UnsupportedFormatError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    parsed = parser.parse(raw_text)

    # Save the raw upload for reference/debugging.
    safe_name = f"{datetime.utcnow():%Y%m%d%H%M%S}_{Path(file.filename).name}"
    (UPLOADS_DIR / safe_name).write_text(raw_text, encoding="utf-8")

    chat = Chat(
        filename=file.filename,
        source_platform=parsed.source_platform,
        participants=parsed.participants,
        warnings=parsed.warnings,
    )
    chat.messages = [
        Message(
            message_id=m.message_id,
            sender=m.sender,
            timestamp=m.timestamp,
            text=m.text,
            message_type=m.message_type.value,
            reply_to_id=m.reply_to_id,
            mentions=m.mentions,
            is_deleted=m.is_deleted,
            is_media=m.is_media,
            media_placeholder=m.media_placeholder,
        )
        for m in parsed.messages
    ]
    db.add(chat)
    db.commit()
    db.refresh(chat)

    return {
        "chat_id": chat.id,
        "filename": chat.filename,
        "source_platform": chat.source_platform,
        "participants": chat.participants,
        "message_count": len(chat.messages),
        "warning_count": len(parsed.warnings),
        "warnings": parsed.warnings[:20],
        "date_range": {
            "start": min((m.timestamp for m in parsed.messages), default=None),
            "end": max((m.timestamp for m in parsed.messages), default=None),
        },
    }


@router.get("/chats")
def list_chats(db: Session = Depends(get_db)):
    chats = db.query(Chat).order_by(Chat.uploaded_at.desc()).all()
    return [
        {
            "chat_id": c.id,
            "filename": c.filename,
            "participants": c.participants,
            "message_count": len(c.messages),
            "uploaded_at": c.uploaded_at,
        }
        for c in chats
    ]


@router.get("/chats/{chat_id}/messages")
def get_messages(chat_id: int, limit: int = 200, offset: int = 0, db: Session = Depends(get_db)):
    chat = db.get(Chat, chat_id)
    if chat is None:
        raise HTTPException(status_code=404, detail="Chat not found")
    messages = sorted(chat.messages, key=lambda m: m.message_id)[offset : offset + limit]
    return {
        "chat_id": chat.id,
        "total": len(chat.messages),
        "messages": [
            {
                "message_id": m.message_id,
                "sender": m.sender,
                "timestamp": m.timestamp,
                "text": m.text,
                "message_type": m.message_type,
                "mentions": m.mentions,
                "is_deleted": m.is_deleted,
                "is_media": m.is_media,
                "media_placeholder": m.media_placeholder,
            }
            for m in messages
        ],
    }
