from __future__ import annotations

from uuid import uuid4
from typing import Any

from app.services.conversation_store import (
    add_message,
    get_conversation,
    load_messages,
    search_conversations,
    upsert_conversation,
    update_summary,
)


def new_thread_id() -> str:
    return str(uuid4())


def load_thread_context(thread_id: str, limit: int = 12) -> dict[str, Any]:
    conversation = get_conversation(thread_id)
    if conversation is None:
        return {"summary": None, "messages": []}

    return {
        "summary": conversation.get("summary"),
        "messages": load_messages(thread_id, limit=limit),
        "conversation": conversation,
    }


def save_turn(
    *,
    thread_id: str,
    user_id: str,
    agent: str,
    user_message: str,
    assistant_message: str,
    title: str | None = None,
    summary: str | None = None,
) -> None:
    upsert_conversation(thread_id=thread_id, user_id=user_id, agent=agent, title=title, summary=summary)
    add_message(thread_id, "user", user_message)
    add_message(thread_id, "assistant", assistant_message)
    if summary:
        update_summary(thread_id, summary)


def search_user_conversations(user_id: str, query: str | None = None, limit: int = 20) -> list[dict[str, Any]]:
    return search_conversations(user_id=user_id, query=query, limit=limit)