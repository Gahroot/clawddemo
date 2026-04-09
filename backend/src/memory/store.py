"""SQLite-backed chat message store using aiosqlite."""

from __future__ import annotations

from datetime import datetime, timezone

import aiosqlite

from .models import ChatMessage


class MemoryStore:
    """Async SQLite store for persisting chat messages."""

    def __init__(self, db_path: str) -> None:
        self.db_path = db_path

    async def initialize(self) -> None:
        """Create the chat_messages table if it does not exist."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute("PRAGMA journal_mode=WAL")
            await db.execute(
                """
                CREATE TABLE IF NOT EXISTS chat_messages (
                    id TEXT PRIMARY KEY,
                    role TEXT,
                    content TEXT,
                    timestamp TEXT,
                    session_id TEXT
                )
                """
            )
            await db.commit()

    async def add_message(self, message: ChatMessage) -> None:
        """Insert a chat message into the database."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "INSERT INTO chat_messages (id, role, content, timestamp, session_id) "
                "VALUES (?, ?, ?, ?, ?)",
                (
                    message.id,
                    message.role,
                    message.content,
                    message.timestamp.isoformat(),
                    message.session_id,
                ),
            )
            await db.commit()

    async def get_history(
        self, session_id: str, limit: int = 50
    ) -> list[ChatMessage]:
        """Retrieve recent messages for a session, ordered by timestamp ASC."""
        async with aiosqlite.connect(self.db_path) as db:
            cursor = await db.execute(
                "SELECT id, role, content, timestamp, session_id "
                "FROM chat_messages "
                "WHERE session_id = ? "
                "ORDER BY timestamp ASC "
                "LIMIT ?",
                (session_id, limit),
            )
            rows = await cursor.fetchall()

        return [
            ChatMessage(
                id=row[0],
                role=row[1],
                content=row[2],
                timestamp=datetime.fromisoformat(row[3]).replace(
                    tzinfo=timezone.utc
                ),
                session_id=row[4],
            )
            for row in rows
        ]

    async def clear_session(self, session_id: str) -> None:
        """Delete all messages for the given session."""
        async with aiosqlite.connect(self.db_path) as db:
            await db.execute(
                "DELETE FROM chat_messages WHERE session_id = ?",
                (session_id,),
            )
            await db.commit()
