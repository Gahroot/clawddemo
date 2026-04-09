"""Pydantic models for the memory/persistence layer."""

from datetime import datetime, timezone
from uuid import uuid4

from pydantic import BaseModel, Field


class ChatMessage(BaseModel):
    """A single chat message within a session."""

    id: str = Field(default_factory=lambda: str(uuid4()))
    role: str
    content: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    session_id: str


class MemoryRecord(BaseModel):
    """A stored memory entry with optional metadata."""

    id: str = Field(default_factory=lambda: str(uuid4()))
    content: str
    metadata: dict = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class SearchResult(BaseModel):
    """A vector search result with relevance score."""

    content: str
    score: float
    metadata: dict = Field(default_factory=dict)
