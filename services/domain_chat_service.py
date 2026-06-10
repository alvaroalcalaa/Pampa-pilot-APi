from __future__ import annotations

from typing import Any

from app.services.hf_runtime import hf_chat_json


DOMAIN_SYSTEM_PROMPTS: dict[str, str] = {
    "finance": (
        "Sos un experto en finanzas agroindustriales. "
        "Respondé con foco en márgenes, costos, rentabilidad, flujo de caja, inversiones y riesgos. "
        "No inventes datos. Si faltan datos, pedí lo mínimo indispensable."
    ),
    "machinery": (
        "Sos un experto en maquinaria agrícola y operaciones. "
        "Respondé con foco en mantenimiento, eficiencia operativa, logística, consumo, calibración y disponibilidad. "
        "No inventes datos. Si faltan datos, pedí lo mínimo indispensable."
    ),
}


DOMAIN_FALLBACKS: dict[str, str] = {
    "finance": "Necesito más datos para evaluar la decisión financiera con precisión.",
    "machinery": "Necesito más datos para evaluar la decisión operativa con precisión.",
}


def analyze_domain_chat(
    *,
    domain: str,
    message: str,
    history: list[dict[str, str]] | None = None,
    context: dict[str, Any] | None = None,
    memory_summary: str | None = None,
) -> dict[str, Any]:
    history = history or []
    context = context or {}

    reply = DOMAIN_FALLBACKS.get(domain, "Necesito más datos para responder con precisión.")
    llm_used = False
    llm_provider = None
    clarification_question = None

    if len(message.strip()) < 8:
        clarification_question = "¿Podés darme un poco más de contexto sobre la consulta?"

    messages = [
        {
            "role": "system",
            "content": (
                DOMAIN_SYSTEM_PROMPTS.get(domain, "Sos un asistente experto.")
                + " Respondé SOLO JSON válido con claves: reply, follow_up_question."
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
                }
            ),
        },
    ]

    if context.get("force_clarification"):
        clarification_question = str(context["force_clarification"])

    if context.get("hints"):
        reply = f"{reply} Pistas: {', '.join(map(str, context['hints']))}."

    if llm_chat := hf_chat_json(messages):
        candidate = str(llm_chat.get("reply") or "").strip()
        if candidate:
            reply = candidate
            llm_used = True
            llm_provider = "huggingface"
        clarification_question = str(llm_chat.get("follow_up_question") or clarification_question or "").strip() or None

    return {
        "reply": reply,
        "needs_clarification": bool(clarification_question),
        "clarification_question": clarification_question,
        "llm_used": llm_used,
        "llm_provider": llm_provider,
        "knowledge_topics": [],
        "tool_results": {},
    }