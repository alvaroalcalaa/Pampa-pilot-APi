from __future__ import annotations

from app.schemas import RAGQueryRequest, RAGQueryResponse


def answer_query(req: RAGQueryRequest) -> RAGQueryResponse:
    q = req.query.lower()

    if "oruga militar" in q and "maiz" in q:
        return RAGQueryResponse(
            answer="En maíz tardío, la decisión depende del umbral de daño y del estadio fenológico; priorizá monitoreo y validación de presencia real antes de aplicar.",
            source_refs=["inta", "aapresid", "agro-guideline"],
            confidence=0.86,
            topic="manejo de plagas",
        )

    if "septoria" in q or "mancha marrón" in q:
        return RAGQueryResponse(
            answer="Para manchas foliares, conviene confirmar diagnóstico por imagen y estadio del cultivo antes de definir fungicida.",
            source_refs=["inta", "sanidad-vegetal"],
            confidence=0.84,
            topic="sanidad vegetal",
        )

    return RAGQueryResponse(
        answer="No encontré una coincidencia exacta; necesito más contexto agronómico para responder con precisión.",
        source_refs=["base-rag"],
        confidence=0.56,
        topic="consulta general",
    )