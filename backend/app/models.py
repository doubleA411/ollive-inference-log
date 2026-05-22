import uuid
from datetime import datetime, timezone
from sqlalchemy import String, Integer, Text, ForeignKey, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import UUID
from app.db import Base


def utcnow():
    return datetime.now(timezone.utc)


class Conversation(Base):
    __tablename__ = "conversations"

    id:         Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id: Mapped[str]       = mapped_column(String, nullable=False, index=True)
    title:      Mapped[str]       = mapped_column(Text, default="New conversation")
    status:     Mapped[str]       = mapped_column(String, default="active")   # active | cancelled | completed
    created_at: Mapped[datetime]  = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime]  = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    messages:       Mapped[list["Message"]]      = relationship(back_populates="conversation", cascade="all, delete-orphan")
    inference_logs: Mapped[list["InferenceLog"]] = relationship(back_populates="conversation", cascade="all, delete-orphan")


class Message(Base):
    __tablename__ = "messages"

    id:              Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    conversation_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("conversations.id"), nullable=False)
    role:            Mapped[str]       = mapped_column(String, nullable=False)   # user | assistant | system
    content:         Mapped[str]       = mapped_column(Text, nullable=False)
    created_at:      Mapped[datetime]  = mapped_column(DateTime(timezone=True), default=utcnow)

    conversation: Mapped["Conversation"]    = relationship(back_populates="messages")
    inference_log: Mapped["InferenceLog"]   = relationship(back_populates="message", uselist=False)


class InferenceLog(Base):
    __tablename__ = "inference_logs"

    id:                Mapped[uuid.UUID]    = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    conversation_id:   Mapped[uuid.UUID]    = mapped_column(UUID(as_uuid=True), ForeignKey("conversations.id"), nullable=False)
    message_id:        Mapped[uuid.UUID]    = mapped_column(UUID(as_uuid=True), ForeignKey("messages.id"), nullable=True)
    provider:          Mapped[str]          = mapped_column(String, nullable=False)
    model:             Mapped[str]          = mapped_column(String, nullable=False)
    status:            Mapped[str]          = mapped_column(String, nullable=False)   # success | error
    error:             Mapped[str]          = mapped_column(Text, nullable=True)
    latency_ms:        Mapped[int]          = mapped_column(Integer, nullable=True)
    prompt_tokens:     Mapped[int]          = mapped_column(Integer, nullable=True)
    completion_tokens: Mapped[int]          = mapped_column(Integer, nullable=True)
    total_tokens:      Mapped[int]          = mapped_column(Integer, nullable=True)
    input_preview:     Mapped[str]          = mapped_column(Text, nullable=True)
    output_preview:    Mapped[str]          = mapped_column(Text, nullable=True)
    created_at:        Mapped[datetime]     = mapped_column(DateTime(timezone=True), default=utcnow)

    conversation: Mapped["Conversation"] = relationship(back_populates="inference_logs")
    message:      Mapped["Message"]      = relationship(back_populates="inference_log")
