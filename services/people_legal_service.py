from __future__ import annotations

from typing import Any

from app.data.people_legal_kb import search_people_legal_knowledge
from app.services.hf_runtime import hf_chat_json


def analyze_people_legal(
    *,
    message: str,
    history: list[dict[str, str]] | None = None,
    context: dict[str, Any] | None = None,
    memory_summary: str | None = None,
) -> dict[str, Any]:
    history = history or []
    context = context or {}

    hits = search_people_legal_knowledge(message)
    topics = [hit["topic"] for hit in hits]

    clarification_question = None
    if not any(key in context for key in ("country", "jurisdiction", "company_policy")) and len(hits) == 0:
        clarification_question = "¿Esto aplica a una política interna, un contrato o un caso de personal?"

    messages = [
        {
            "role": "system",
            "content": (
                "Sos un experto en personal y legales de apoyo operativo. "
                "Ayudás con políticas internas, contratos, licencias, vacaciones, confidencialidad, altas/bajas y procedimientos. "
                "No sos un sustituto de un abogado. "
                "Respondé SOLO JSON válido con claves: reply, follow_up_question."
            ),
        },
        {
            "role": "user",
            "content": str(
                {
                    "message": message,
                    "history": history,
                    "context": context,
                    "memory_summary": memory_summary,
                    "knowledge_hits": hits,
                }
            ),
        },
    ]

    reply = (
        "Puedo ayudarte a ordenar el caso, pero necesito un poco más de contexto para responder con precisión."
        if clarification_question
        else "Te doy una guía operativa y prudente sobre el caso."
    )
    llm_used = False
    llm_provider = None

    llm_patch = hf_chat_json(messages) if len(message.strip()) > 0 else {}
    if llm_patch:
        candidate = str(llm_patch.get("reply") or "").strip()
        if candidate:
            reply = candidate
            llm_used = True
            llm_provider = "huggingface"
        clarification_question = str(llm_patch.get("follow_up_question") or clarification_question or "").strip() or None

    if not llm_used and topics:
        reply = (
            f"Detecté estos temas internos: {', '.join(topics)}. "
            "Puedo ayudarte a redactar un criterio operativo y a listar los pasos mínimos."
        )

    return {
        "reply": reply,
        "needs_clarification": bool(clarification_question),
        "clarification_question": clarification_question,
        "llm_used": llm_used,
        "llm_provider": llm_provider,
        "knowledge_topics": topics,
        "tool_results": {
            "people_legal_hits": hits,
        },
    }