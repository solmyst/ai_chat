"""
SQLAlchemy ORM tables.

Phase 1 scope: just enough to persist an uploaded chat and its parsed
messages, so the Phase 2+ analytics/relationship/AI stages have something
durable to read from instead of re-parsing the .txt on every request.
"""
from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, JSON, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.session import Base


class Chat(Base):
    __tablename__ = "chats"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    filename: Mapped[str] = mapped_column(String(255))
    source_platform: Mapped[str] = mapped_column(String(32), default="whatsapp")
    uploaded_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    participants: Mapped[list] = mapped_column(JSON, default=list)
    warnings: Mapped[list] = mapped_column(JSON, default=list)

    messages: Mapped[list["Message"]] = relationship(back_populates="chat", cascade="all, delete-orphan")


class Report(Base):
    __tablename__ = "reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    chat_id: Mapped[int] = mapped_column(ForeignKey("chats.id"))
    mode: Mapped[str] = mapped_column(String(64))
    provider: Mapped[str] = mapped_column(String(32))
    sections: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class QAExchange(Base):
    __tablename__ = "qa_exchanges"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    chat_id: Mapped[int] = mapped_column(ForeignKey("chats.id"))
    question: Mapped[str] = mapped_column(Text)
    answer: Mapped[str] = mapped_column(Text)
    provider: Mapped[str] = mapped_column(String(32))
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)


class Message(Base):
    __tablename__ = "messages"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    chat_id: Mapped[int] = mapped_column(ForeignKey("chats.id"))
    message_id: Mapped[int] = mapped_column(Integer)  # sequential ID within the chat
    sender: Mapped[str] = mapped_column(String(128))
    timestamp: Mapped[datetime] = mapped_column(DateTime)
    text: Mapped[str] = mapped_column(Text, default="")
    message_type: Mapped[str] = mapped_column(String(16), default="text")
    reply_to_id: Mapped[int | None] = mapped_column(Integer, nullable=True)
    mentions: Mapped[list] = mapped_column(JSON, default=list)
    is_deleted: Mapped[bool] = mapped_column(default=False)
    is_media: Mapped[bool] = mapped_column(default=False)
    media_placeholder: Mapped[str | None] = mapped_column(String(64), nullable=True)

    chat: Mapped["Chat"] = relationship(back_populates="messages")
