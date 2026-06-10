from __future__ import annotations

from fastapi import APIRouter, Query

from app.schemas import (
    ConversationDetailResponse,
    ConversationSearchResponse,
    SupervisorChatRequest,
    SupervisorChatResponse,
    ChatMessage,
)
from app.services.conversation_store import get_conversation
from app.services.memory_service import search_user_conversations
from app.agents.supervisor_graph import run_supervisor_chat

router = APIRouter(prefix="/chat", tags=["chat"])


@router.post("", response_model=SupervisorChatResponse)
def chat(payload: SupervisorChatRequest) -> SupervisorChatResponse:
    return run_supervisor_chat(payload)


@router.get("/search", response_model=ConversationSearchResponse)
def search_conversations(
    user_id: str = Query(..., min_length=2),
    query: str | None = Query(default=None),
) -> ConversationSearchResponse:
    items = search_user_conversations(user_id=user_id, query=query, limit=20)
    return ConversationSearchResponse(items=items)


@router.get("/{thread_id}", response_model=ConversationDetailResponse)
def get_conversation(thread_id: str) -> ConversationDetailResponse:
    convo = get_conversation(thread_id)
    if convo is None:
        return ConversationDetailResponse(
            thread_id=thread_id,
            user_id="",
            agent="agronomist",
            messages=[],
        )

    return ConversationDetailResponse(
        thread_id=convo["thread_id"],
        user_id=convo["user_id"],
        agent=convo["agent"],
        title=convo.get("title"),
        summary=convo.get("summary"),
        updated_at=convo.get("updated_at"),
        messages=[ChatMessage(role=m["role"], content=m["content"]) for m in convo["messages"]],
    )