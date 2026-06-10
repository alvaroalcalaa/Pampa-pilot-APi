from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path
import os
import sqlite3
from typing import Any

DB_PATH = Path(os.getenv("CONVERSATION_DB_PATH", "app/data/conversations.db"))


def _utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


def _connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_store() -> None:
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS conversations (
                thread_id TEXT PRIMARY KEY,
                user_id TEXT NOT NULL,
                agent TEXT NOT NULL,
                title TEXT,
                summary TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                thread_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY(thread_id) REFERENCES conversations(thread_id)
            )
            """
        )
        conn.execute("CREATE INDEX IF NOT EXISTS idx_messages_thread_id ON messages(thread_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_conversations_user_id ON conversations(user_id)")
        conn.commit()


def upsert_conversation(
    thread_id: str,
    user_id: str,
    agent: str,
    title: str | None = None,
    summary: str | None = None,
) -> None:
    init_store()
    now = _utcnow()

    with _connect() as conn:
        row = conn.execute(
            "SELECT thread_id FROM conversations WHERE thread_id = ?",
            (thread_id,),
        ).fetchone()

        if row is None:
            conn.execute(
                """
                INSERT INTO conversations (thread_id, user_id, agent, title, summary, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (thread_id, user_id, agent, title, summary, now, now),
            )
        else:
            conn.execute(
                """
                UPDATE conversations
                SET user_id = ?, agent = ?, title = COALESCE(?, title), summary = COALESCE(?, summary), updated_at = ?
                WHERE thread_id = ?
                """,
                (user_id, agent, title, summary, now, thread_id),
            )
        conn.commit()


def update_summary(thread_id: str, summary: str) -> None:
    init_store()
    with _connect() as conn:
        conn.execute(
            "UPDATE conversations SET summary = ?, updated_at = ? WHERE thread_id = ?",
            (summary, _utcnow(), thread_id),
        )
        conn.commit()


def add_message(thread_id: str, role: str, content: str) -> None:
    init_store()
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO messages (thread_id, role, content, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (thread_id, role, content, _utcnow()),
        )
        conn.execute(
            "UPDATE conversations SET updated_at = ? WHERE thread_id = ?",
            (_utcnow(), thread_id),
        )
        conn.commit()


def load_messages(thread_id: str, limit: int = 20) -> list[dict[str, str]]:
    init_store()
    with _connect() as conn:
        rows = conn.execute(
            """
            SELECT role, content
            FROM messages
            WHERE thread_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (thread_id, limit),
        ).fetchall()

    messages = [{"role": row["role"], "content": row["content"]} for row in rows]
    return list(reversed(messages))


def get_conversation(thread_id: str) -> dict[str, Any] | None:
    init_store()
    with _connect() as conn:
        row = conn.execute(
            """
            SELECT thread_id, user_id, agent, title, summary, created_at, updated_at
            FROM conversations
            WHERE thread_id = ?
            """,
            (thread_id,),
        ).fetchone()

        if row is None:
            return None

        message_rows = conn.execute(
            """
            SELECT role, content, created_at
            FROM messages
            WHERE thread_id = ?
            ORDER BY id ASC
            """,
            (thread_id,),
        ).fetchall()

    return {
        "thread_id": row["thread_id"],
        "user_id": row["user_id"],
        "agent": row["agent"],
        "title": row["title"],
        "summary": row["summary"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
        "messages": [
            {"role": m["role"], "content": m["content"], "created_at": m["created_at"]}
            for m in message_rows
        ],
    }


def search_conversations(user_id: str, query: str | None = None, limit: int = 20) -> list[dict[str, Any]]:
    init_store()
    q = (query or "").strip()
    params: list[Any] = [user_id]

    sql = """
        SELECT c.thread_id, c.user_id, c.agent, c.title, c.summary, c.updated_at,
               COUNT(m.id) AS turns
        FROM conversations c
        LEFT JOIN messages m ON c.thread_id = m.thread_id
        WHERE c.user_id = ?
    """

    if q:
        sql += """
            AND (
                c.title LIKE ?
                OR c.summary LIKE ?
                OR EXISTS (
                    SELECT 1
                    FROM messages m2
                    WHERE m2.thread_id = c.thread_id
                      AND m2.content LIKE ?
                )
            )
        """
        like = f"%{q}%"
        params.extend([like, like, like])

    sql += """
        GROUP BY c.thread_id
        ORDER BY c.updated_at DESC
        LIMIT ?
    """
    params.append(limit)

    with _connect() as conn:
        rows = conn.execute(sql, tuple(params)).fetchall()

    return [
        {
            "thread_id": row["thread_id"],
            "user_id": row["user_id"],
            "agent": row["agent"],
            "title": row["title"],
            "summary": row["summary"],
            "updated_at": row["updated_at"],
            "turns": row["turns"],
        }
        for row in rows
    ]