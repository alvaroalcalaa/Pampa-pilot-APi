from __future__ import annotations

import json
import os
import re
import unicodedata
from typing import Any

from app.schemas import (
    AgronomistAnalyzeRequest,
    AgronomistAnalyzeResponse,
    AgronomistChatRequest,
    AgronomistChatResponse,
)
from app.services.agronomist_rules import build_agronomist_response, lookup_knowledge
from app.services.hf_runtime import hf_chat_json


CROP_ALIASES: dict[str, str] = {
    "maize": "maiz",
    "corn": "maiz",
    "soy": "soja",
    "soybean": "soja",
    "wheat": "trigo",
    "sunflower": "girasol",
    "cotton": "algodon",
}

PRESSURE_ALIASES: dict[str, str] = {
    "low": "low",
    "baja": "low",
    "medio": "medium",
    "media": "medium",
    "medium": "medium",
    "alta": "high",
    "high": "high",
}

DEFAULT_ANALYSIS_VALUES: dict[str, Any] = {
    "area_ha": 1,
    "ndvi": 0.62,
    "phenology_stage": "",
    "soil_moisture_pct": 35,
    "rainfall_last_7d_mm": 0,
    "temp_c": 25,
    "soil_n_ppm": 20,
    "soil_p_ppm": 12,
    "soil_k_ppm": 150,
    "previous_crop": "",
    "weed_pressure": "medium",
    "disease_pressure": "medium",
}


def _normalize_text(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value)
    return "".join(ch for ch in normalized if not unicodedata.combining(ch)).lower().strip()


def _normalize_crop(value: str | None) -> str | None:
    if not value:
        return None

    v = _normalize_text(value)
    if v in {"soja", "maiz", "trigo", "girasol", "algodon", "other"}:
        return v

    return CROP_ALIASES.get(v)


def _history_to_text(history: list[dict[str, str]]) -> str:
    parts: list[str] = []
    for item in history[-8:]:
        role = item.get("role", "user")
        content = item.get("content", "")
        if content:
            parts.append(f"{role}: {content}")
    return "\n".join(parts)


def _detect_crop_from_text(text: str) -> str | None:
    t = _normalize_text(text)
    for alias, canonical in CROP_ALIASES.items():
        if re.search(rf"\b{re.escape(alias)}\b", t):
            return canonical
    for canonical in ("soja", "maiz", "trigo", "girasol", "algodon"):
        if re.search(rf"\b{canonical}\b", t):
            return canonical
    return None


def _detect_pressure_from_text(text: str) -> str | None:
    t = _normalize_text(text)
    if any(word in t for word in ["alta", "high", "mucha", "fuerte"]):
        return "high"
    if any(word in t for word in ["baja", "low", "poca", "leve"]):
        return "low"
    if any(word in t for word in ["media", "medio", "medium", "moderada", "moderado"]):
        return "medium"
    return None


def _detect_location_from_text(text: str) -> str | None:
    """
    Intenta extraer una ubicación sin comerse texto extra.
    Busca frases como:
    - "en La Rioja"
    - "para Pergamino"
    - "location: Pergamino"
    y se queda con un fragmento razonable.
    """
    patterns = [
        r"\b(?:en|para)\s+([A-Za-zÁÉÍÓÚÜÑñ0-9,\- ]{3,80})",
        r"\blocation[:\s]+([A-Za-zÁÉÍÓÚÜÑñ0-9,\- ]{3,80})",
    ]
    for pattern in patterns:
        m = re.search(pattern, text, flags=re.IGNORECASE)
        if m:
            candidate = m.group(1).strip(" ,.;:-")
            candidate = re.split(
                r"\b(?:con|sin|y|pero|ndvi|humedad|lluvia|temperatura|temp|soil|suelo)\b",
                candidate,
                flags=re.IGNORECASE,
            )[0].strip(" ,.;:-")
            if candidate:
                return candidate
    return None


def _extract_context(payload: AgronomistChatRequest) -> dict[str, Any]:
    history_text = _history_to_text([m.model_dump() for m in payload.history])
    conversation_text = "\n".join([history_text, f"user: {payload.message}"]).strip()

    extracted: dict[str, Any] = {}

    # 1) Intentar extracción con LLM si está habilitado
    if os.getenv("AGRONOMIST_ENABLE_LLM", "0").strip() == "1":
        extractor_messages = [
            {
                "role": "system",
                "content": (
                    "Extraés información agronómica de una conversación en español.\n"
                    "Respondé SOLO JSON válido.\n"
                    "Claves esperadas:\n"
                    "crop, location, area_ha, ndvi, phenology_stage, soil_moisture_pct,\n"
                    "rainfall_last_7d_mm, temp_c, soil_n_ppm, soil_p_ppm, soil_k_ppm,\n"
                    "previous_crop, weed_pressure, disease_pressure, missing_fields,\n"
                    "clarification_question, confidence.\n"
                    "Usá null si no sabés un dato.\n"
                    "Usá valores canónicos para crop: soja, maiz, trigo, girasol, algodon, other.\n"
                    "Usá valores canónicos para pressures: low, medium, high."
                ),
            },
            {"role": "user", "content": conversation_text},
        ]

        try:
            extracted = hf_chat_json(extractor_messages)
            extracted = extracted if isinstance(extracted, dict) else {}
        except Exception:
            extracted = {}

    # 2) Merge manual / contexto extra
    extracted.update({k: v for k, v in payload.context.items() if v is not None})

    # 3) Heurísticas de respaldo
    if not extracted.get("crop"):
        extracted["crop"] = _detect_crop_from_text(conversation_text)

    if not extracted.get("location"):
        extracted["location"] = _detect_location_from_text(conversation_text)

    if not extracted.get("weed_pressure"):
        extracted["weed_pressure"] = _detect_pressure_from_text(conversation_text) or "medium"

    if not extracted.get("disease_pressure"):
        extracted["disease_pressure"] = _detect_pressure_from_text(conversation_text) or "medium"

    return extracted


def _to_float(value: Any, default: float) -> float:
    try:
        if value is None or value == "":
            return default
        return float(value)
    except Exception:
        return default


def _build_analysis_request(extracted: dict[str, Any]) -> tuple[AgronomistAnalyzeRequest | None, str | None]:
    crop = _normalize_crop(extracted.get("crop"))
    if not crop:
        return None, "¿Qué cultivo estás manejando: soja, maíz, trigo, girasol o algodón?"

    data = dict(DEFAULT_ANALYSIS_VALUES)
    data.update(
        {
            "crop": crop,
            "location": str(extracted.get("location") or "sin especificar"),
            "area_ha": _to_float(extracted.get("area_ha"), DEFAULT_ANALYSIS_VALUES["area_ha"]),
            "ndvi": _to_float(extracted.get("ndvi"), DEFAULT_ANALYSIS_VALUES["ndvi"]),
            "phenology_stage": str(extracted.get("phenology_stage") or ""),
            "soil_moisture_pct": _to_float(extracted.get("soil_moisture_pct"), DEFAULT_ANALYSIS_VALUES["soil_moisture_pct"]),
            "rainfall_last_7d_mm": _to_float(extracted.get("rainfall_last_7d_mm"), DEFAULT_ANALYSIS_VALUES["rainfall_last_7d_mm"]),
            "temp_c": _to_float(extracted.get("temp_c"), DEFAULT_ANALYSIS_VALUES["temp_c"]),
            "soil_n_ppm": _to_float(extracted.get("soil_n_ppm"), DEFAULT_ANALYSIS_VALUES["soil_n_ppm"]),
            "soil_p_ppm": _to_float(extracted.get("soil_p_ppm"), DEFAULT_ANALYSIS_VALUES["soil_p_ppm"]),
            "soil_k_ppm": _to_float(extracted.get("soil_k_ppm"), DEFAULT_ANALYSIS_VALUES["soil_k_ppm"]),
            "previous_crop": str(extracted.get("previous_crop") or ""),
            "weed_pressure": str(extracted.get("weed_pressure") or "medium"),
            "disease_pressure": str(extracted.get("disease_pressure") or "medium"),
        }
    )

    try:
        return AgronomistAnalyzeRequest.model_validate(data), None
    except Exception:
        return None, "No pude construir un diagnóstico consistente con lo que me contaste. ¿Me das más datos del lote?"


def _fallback_reply(
    analysis: AgronomistAnalyzeResponse,
    knowledge_topics: list[str],
    clarification_question: str | None = None,
) -> str:
    if clarification_question:
        return clarification_question

    topics = ", ".join(knowledge_topics[:3]) if knowledge_topics else "reglas agronómicas base"
    first_steps = "; ".join(analysis.next_steps[:2]) if analysis.next_steps else "hacer una recorrida de campo"

    return (
        f"{analysis.summary} "
        f"Prioridad operativa: {first_steps}. "
        f"Temas considerados: {topics}."
    )


def _compose_reply(
    chat_payload: AgronomistChatRequest,
    extracted: dict[str, Any],
    analysis: AgronomistAnalyzeResponse | None,
    knowledge_topics: list[str],
    clarification_question: str | None,
) -> tuple[str, bool, str | None, dict[str, Any]]:
    if analysis is None:
        reply = clarification_question or "Necesito más datos para darte una recomendación confiable."
        llm_used = False
        provider = None

        if os.getenv("AGRONOMIST_ENABLE_LLM", "0").strip() == "1":
            final_messages = [
                {
                    "role": "system",
                    "content": (
                        "Sos un asistente agronómico senior. "
                        "Respondé SOLO JSON válido con claves: reply, follow_up_question. "
                        "reply debe ser una pregunta breve y clara en español si faltan datos."
                    ),
                },
                {
                    "role": "user",
                    "content": json.dumps(
                        {
                            "message": chat_payload.message,
                            "extracted_context": extracted,
                            "missing_reason": clarification_question,
                        },
                        ensure_ascii=False,
                        indent=2,
                    ),
                },
            ]
            llm_patch = hf_chat_json(final_messages)
            if isinstance(llm_patch, dict) and llm_patch:
                reply = str(llm_patch.get("reply") or reply).strip() or reply
                clarification_question = str(llm_patch.get("follow_up_question") or clarification_question or "").strip() or None
                llm_used = True
                provider = "huggingface"

        return reply, llm_used, provider, {
            "clarification_question": clarification_question,
        }

    final_messages = [
        {
            "role": "system",
            "content": (
                "Sos un ingeniero agrónomo senior de Argentina. "
                "Respondé SOLO JSON válido con claves: reply, follow_up_question.\n"
                "reply debe ser una respuesta natural, clara y profesional en español.\n"
                "No inventes datos nuevos. Usá solo el análisis, las reglas y los temas recuperados.\n"
                "Si falta algo, sugerí un próximo paso concreto."
            ),
        },
        {
            "role": "user",
            "content": json.dumps(
                {
                    "user_message": chat_payload.message,
                    "extracted_context": extracted,
                    "analysis": analysis.model_dump(),
                    "knowledge_topics": knowledge_topics,
                },
                ensure_ascii=False,
                indent=2,
            ),
        },
    ]

    llm_patch = hf_chat_json(final_messages)
    if isinstance(llm_patch, dict) and llm_patch:
        reply = str(llm_patch.get("reply") or "").strip()
        follow_up_question = str(llm_patch.get("follow_up_question") or "").strip() or None
        if reply:
            return reply, True, "huggingface", {"follow_up_question": follow_up_question}

    return _fallback_reply(analysis, knowledge_topics, clarification_question), False, None, {
        "follow_up_question": clarification_question,
    }


def chat_agronomist(payload: AgronomistChatRequest) -> AgronomistChatResponse:
    extracted = _extract_context(payload)
    analysis_request, clarification_question = _build_analysis_request(extracted)

    knowledge_topics: list[str] = []
    analysis: AgronomistAnalyzeResponse | None = None

    if analysis_request is not None:
        knowledge_hits = lookup_knowledge(analysis_request)
        analysis = build_agronomist_response(analysis_request, knowledge_hits=knowledge_hits)
        knowledge_topics = [
            str(hit.get("topic", "")).strip()
            for hit in knowledge_hits
            if hit.get("topic")
        ]

    reply, llm_used, llm_provider, extra = _compose_reply(
        chat_payload=payload,
        extracted=extracted,
        analysis=analysis,
        knowledge_topics=knowledge_topics,
        clarification_question=clarification_question,
    )

    needs_clarification = analysis is None
    if extra.get("follow_up_question"):
        needs_clarification = True

    return AgronomistChatResponse(
        reply=reply,
        needs_clarification=needs_clarification,
        clarification_question=extra.get("follow_up_question"),
        extracted_context=extracted,
        analysis=analysis,
        knowledge_topics=knowledge_topics,
        llm_used=llm_used,
        llm_provider=llm_provider,
    )