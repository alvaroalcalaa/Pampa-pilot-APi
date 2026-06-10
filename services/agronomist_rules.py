from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Any, Literal
import json
import os
import unicodedata

from app.data.agronomist_kb import (
    AGRONOMIST_GENERIC_RULES,
    AGRONOMIST_KNOWLEDGE,
    AGRONOMIST_SOURCE_REFS,
    KnowledgeHit,
    search_knowledge,
)
from app.schemas import AgronomistAnalyzeRequest, AgronomistAnalyzeResponse, Severity
from app.services.hf_runtime import llm_refine_json

FocusType = Literal["water", "nutrition", "sanity", "sowing", "mixed"]


@dataclass(frozen=True, slots=True)
class AgronomistSignalPack:
    focus: FocusType
    stress_score: float
    confidence: float
    evidence: tuple[str, ...]

def _llm_refine(payload: AgronomistAnalyzeRequest, draft: AgronomistAnalyzeResponse) -> dict[str, Any]:
    if os.getenv("AGRONOMIST_ENABLE_LLM", "0") != "1":
        return {}

    context = {
        "crop": payload.crop,
        "location": payload.location,
        "soil_status": draft.soil_status,
        "vegetation_status": draft.vegetation_status,
        "disease_risk": draft.disease_risk,
        "weed_risk": draft.weed_risk,
        "sowing_window": draft.sowing_window,
        "confidence": draft.confidence,
        "fertilization_plan": draft.fertilization_plan,
        "irrigation_plan": draft.irrigation_plan,
        "scouting_actions": draft.scouting_actions,
        "next_steps": draft.next_steps,
    }

    prompt = json.dumps(context, ensure_ascii=False, indent=2)

    messages = [
        {
            "role": "system",
            "content": (
                "You are an agronomist AI.\n"
                "Return ONLY valid JSON.\n"
                "Do NOT include explanations.\n"
                "Improve recommendations if needed.\n"
                "Schema:\n"
                "{summary, notes, next_steps, scouting_actions, fertilization_plan, irrigation_plan}"
            ),
        },
        {"role": "user", "content": prompt},
    ]

    result = llm_refine_json(messages)

    return result if isinstance(result, dict) else {}


def _severity_from_score(score: float) -> Severity:
    if score >= 0.8:
        return "critical"
    if score >= 0.6:
        return "high"
    if score >= 0.4:
        return "medium"
    return "low"


def _normalize_text(value: str) -> str:
    normalized = unicodedata.normalize("NFKD", value)
    return "".join(ch for ch in normalized if not unicodedata.combining(ch)).lower().strip()


def _entry_text(entry: dict[str, Any]) -> str:
    parts: list[str] = []

    def walk(value: Any) -> None:
        if isinstance(value, dict):
            for sub_value in value.values():
                walk(sub_value)
        elif isinstance(value, list):
            for item in value:
                walk(item)
        elif value is not None:
            parts.append(_normalize_text(str(value)))

    walk(entry)
    return " ".join(parts)


def _payload_keywords(payload: AgronomistAnalyzeRequest) -> list[str]:
    keywords = {
        payload.crop,
        payload.location,
        payload.phenology_stage,
        payload.previous_crop or "",
        payload.weed_pressure,
        payload.disease_pressure,
    }

    focus = assess_focus(payload)
    if focus == "water":
        keywords.update({"agua", "hidrico", "riego", "gdd", "evapotranspiracion", "eto", "penman"})
    elif focus == "nutrition":
        keywords.update({"nutricion", "nitrógeno", "nitrogeno", "fosforo", "potasio", "bray", "fertilizacion"})
    elif focus == "sanity":
        keywords.update({"sanidad", "plaga", "enfermedad", "umbral", "incidencia", "defoliacion", "davis"})
    elif focus == "sowing":
        keywords.update({"siembra", "emergencia", "implantacion", "implantación"})

    return [k for k in (_normalize_text(k) for k in keywords) if k]


def assess_soil_status(payload: AgronomistAnalyzeRequest) -> str:
    if payload.soil_moisture_pct < 25:
        return "Déficit hídrico"
    if payload.soil_moisture_pct < 40:
        return "Humedad ajustada"
    return "Humedad adecuada"


def assess_vegetation_status(payload: AgronomistAnalyzeRequest) -> str:
    if payload.ndvi >= 0.7:
        return "Vigor excelente"
    if payload.ndvi >= 0.55:
        return "Vigor estable"
    if payload.ndvi >= 0.4:
        return "Vigor por debajo de lo esperado"
    return "Estrés vegetativo"


def estimate_disease_risk(payload: AgronomistAnalyzeRequest) -> Severity:
    score = 0.0
    if payload.disease_pressure == "high":
        score += 0.35
    elif payload.disease_pressure == "medium":
        score += 0.18
    if payload.rainfall_last_7d_mm > 20:
        score += 0.1
    if payload.phenology_stage.lower() in {"floración", "floracion", "llenado", "reproductivo"}:
        score += 0.1
    if payload.ndvi < 0.5:
        score += 0.1
    return _severity_from_score(score)


def estimate_weed_risk(payload: AgronomistAnalyzeRequest) -> Severity:
    score = 0.0
    if payload.weed_pressure == "high":
        score += 0.35
    elif payload.weed_pressure == "medium":
        score += 0.18
    if payload.ndvi < 0.55:
        score += 0.08
    if payload.previous_crop:
        score += 0.05
    return _severity_from_score(score)


def suggest_sowing_window(payload: AgronomistAnalyzeRequest) -> str:
    if payload.soil_moisture_pct >= 35 and payload.temp_c >= 12:
        return "Apta"
    if payload.soil_moisture_pct >= 25:
        return "Ventana sensible"
    return "Postergar / monitorear"


def build_fertilization_plan(payload: AgronomistAnalyzeRequest) -> list[str]:
    plan: list[str] = []
    if payload.soil_n_ppm < 20:
        plan.append("Ajustar nitrógeno: evaluar refertilización fraccionada.")
    else:
        plan.append("Nitrógeno en rango de seguimiento.")

    if payload.soil_p_ppm < 12:
        plan.append("Corregir fósforo con foco en arrancador o reposición al suelo.")
    else:
        plan.append("Fósforo sin urgencia de corrección.")

    if payload.soil_k_ppm < 150:
        plan.append("Revisar potasio si el sistema es intensivo o de alta extracción.")
    else:
        plan.append("Potasio adecuado para seguimiento.")

    return plan


def build_irrigation_plan(payload: AgronomistAnalyzeRequest) -> list[str]:
    plan: list[str] = []
    if payload.soil_moisture_pct < 25:
        plan.append("Prioridad alta: monitorear déficit hídrico y ventana de riego/lluvia.")
    elif payload.soil_moisture_pct < 40:
        plan.append("Mantener monitoreo frecuente de humedad y estrés.")
    else:
        plan.append("Sin urgencia hídrica inmediata.")

    if payload.temp_c > 32:
        plan.append("Demanda evaporativa alta: ajustar frecuencia de control.")

    return plan


def build_scouting_actions(payload: AgronomistAnalyzeRequest) -> list[str]:
    actions = [
        "Recorrer borde y centro del lote con foco en uniformidad de emergencia",
        "Revisar envés de hojas, manchas y síntomas de deficiencias",
        "Validar densidad real de plantas por metro lineal",
    ]
    if payload.weed_pressure == "high":
        actions.append("Buscar escapes de malezas y definir ventana de control.")
    if payload.disease_pressure == "high":
        actions.append("Buscar focos de enfermedad y mapear sectores críticos.")
    return actions


def build_next_steps(payload: AgronomistAnalyzeRequest) -> list[str]:
    steps = [
        "Hacer recorrida a campo en las próximas 24-48 horas",
        "Corroborar humedad, densidad y estado sanitario",
        "Cruzar análisis de lote con costo de intervención",
    ]
    if payload.ndvi < 0.45:
        steps.insert(0, "Priorizar diagnóstico agronómico antes de invertir insumos.")
    elif payload.ndvi >= 0.7:
        steps.insert(0, "Mantener monitoreo y ajustar por ambiente, no por reacción.")
    return steps


def assess_focus(payload: AgronomistAnalyzeRequest) -> FocusType:
    candidates: list[tuple[str, float]] = []
    if payload.soil_moisture_pct < 25 or payload.rainfall_last_7d_mm < 5 or payload.temp_c > 32:
        candidates.append(("water", 1.0))
    if payload.soil_n_ppm < 20 or payload.soil_p_ppm < 12 or payload.soil_k_ppm < 150:
        candidates.append(("nutrition", 0.9))
    if payload.weed_pressure == "high" or payload.disease_pressure == "high":
        candidates.append(("sanity", 0.95))
    if payload.phenology_stage.lower() in {"siembra", "emergencia", "implantación", "implantacion"}:
        candidates.append(("sowing", 0.85))

    if not candidates:
        return "mixed"
    return max(candidates, key=lambda item: item[1])[0]  # type: ignore[return-value]


def estimate_stress_score(payload: AgronomistAnalyzeRequest) -> float:
    stress_score = 0.0
    if payload.soil_moisture_pct < 25:
        stress_score += 0.35
    elif payload.soil_moisture_pct < 40:
        stress_score += 0.2
    if payload.rainfall_last_7d_mm < 5:
        stress_score += 0.15
    elif payload.rainfall_last_7d_mm < 15:
        stress_score += 0.08
    if payload.temp_c > 32:
        stress_score += 0.15
    if payload.ndvi < 0.45:
        stress_score += 0.25
    elif payload.ndvi < 0.62:
        stress_score += 0.12
    if payload.soil_n_ppm < 20:
        stress_score += 0.08
    if payload.soil_p_ppm < 12:
        stress_score += 0.06
    if payload.soil_k_ppm < 150:
        stress_score += 0.04
    return min(stress_score, 1.0)


def estimate_confidence_from_state(payload: AgronomistAnalyzeRequest, focus: FocusType) -> float:
    stress_score = estimate_stress_score(payload)
    base = 1.0 - (stress_score / 1.5)
    if focus == "mixed":
        base -= 0.02
    return round(max(0.5, min(base, 0.96)), 2)


def lookup_knowledge(payload: AgronomistAnalyzeRequest) -> list[dict[str, Any]]:
    crop = payload.crop.lower().strip()
    keywords = _payload_keywords(payload)

    # Si no hay keywords, devolvemos la estructura del cultivo igual.
    hits = search_knowledge(crop)

    ranked: list[tuple[int, dict[str, Any]]] = []
    for hit in hits:
        payload_dict = hit.payload if hasattr(hit, "payload") else hit
        text = _entry_text(payload_dict)

        if not keywords:
            ranked.append((1, payload_dict))
            continue

        score = sum(1 for kw in keywords if kw in text)
        if score > 0:
            ranked.append((score, payload_dict))

    ranked.sort(key=lambda item: item[0], reverse=True)

    results: list[dict[str, Any]] = []
    for score, item in ranked[:6]:
        source_refs = item.get("source_refs", [])
        if not isinstance(source_refs, list):
            source_refs = []

        results.append(
            {
                "crop": crop,
                "topic": item.get("topic", ""),
                "path": item.get("_path", ""),
                "score": score,
                "payload": item,
                "source_refs": [str(ref) for ref in source_refs if ref],
            }
        )

    return results


def build_source_refs(
    crop: str,
    focus: FocusType,
    knowledge_hits: list[dict[str, Any]] | None = None,
) -> list[str]:
    kb = AGRONOMIST_KNOWLEDGE.get(crop.lower().strip(), {})
    refs = list(kb.get("source_refs", [])) if isinstance(kb.get("source_refs", []), list) else []
    refs.extend(AGRONOMIST_SOURCE_REFS)
    refs.extend(["Base de Conocimientos Agro Argentina RAG", *AGRONOMIST_GENERIC_RULES[:1]])

    if focus == "sanity":
        refs.append("Manejo Integrado de Plagas y Enfermedades")
    elif focus == "water":
        refs.append("Balance hídrico y GDD")
    elif focus == "nutrition":
        refs.append("Nutrición balanceada")

    if knowledge_hits:
        for hit in knowledge_hits:
            for ref in hit.get("source_refs", []):
                refs.append(str(ref))
            topic = hit.get("topic")
            if topic:
                refs.append(str(topic))

    return list(dict.fromkeys(refs))


def _apply_llm_patch(
    response: AgronomistAnalyzeResponse,
    llm_patch: dict[str, Any] | None,
) -> AgronomistAnalyzeResponse:
    if not llm_patch:
        return response

    updates: dict[str, Any] = {}

    if isinstance(llm_patch.get("summary"), str) and llm_patch["summary"].strip():
        updates["summary"] = llm_patch["summary"].strip()

    if isinstance(llm_patch.get("notes"), str) and llm_patch["notes"].strip():
        updates["notes"] = llm_patch["notes"].strip()

    for key in ("next_steps", "scouting_actions", "fertilization_plan", "irrigation_plan", "stop_conditions"):
        value = llm_patch.get(key)
        if isinstance(value, list) and all(isinstance(item, str) for item in value):
            updates[key] = value

    if updates:
        response = response.model_copy(update=updates)

    return response


def build_agronomist_response(
    payload: AgronomistAnalyzeRequest,
    knowledge_hits: list[dict[str, Any]] | None = None,
    llm_patch: dict[str, Any] | None = None,
) -> AgronomistAnalyzeResponse:
    disease_risk = estimate_disease_risk(payload)
    weed_risk = estimate_weed_risk(payload)
    soil_status = assess_soil_status(payload)
    vegetation_status = assess_vegetation_status(payload)
    sowing_window = suggest_sowing_window(payload)
    fertilization_plan = build_fertilization_plan(payload)
    irrigation_plan = build_irrigation_plan(payload)
    scouting_actions = build_scouting_actions(payload)
    next_steps = build_next_steps(payload)
    focus = assess_focus(payload)
    confidence = estimate_confidence_from_state(payload, focus)

    if knowledge_hits is None:
        knowledge_hits = lookup_knowledge(payload)

    source_refs = build_source_refs(payload.crop, focus, knowledge_hits)

    stress_label = (
        "bajo"
        if confidence >= 0.8
        else "moderado"
        if confidence >= 0.65
        else "alto"
    )

    summary = (
        f"Evaluación agronómica para {payload.crop.upper()} en {payload.location}. "
        f"Foco principal: {focus}. Estado del suelo: {soil_status}. Vegetación: {vegetation_status}. "
        f"Nivel de estrés estimado: {stress_label}."
    )

    if knowledge_hits:
        topics_preview = ", ".join(
            str(hit.get("topic", "")).strip()
            for hit in knowledge_hits[:3]
            if hit.get("topic")
        )
        if topics_preview:
            summary += f" Se recuperaron reglas técnicas sobre: {topics_preview}."
        else:
            summary += " Se encontraron reglas técnicas compatibles con el caso consultado."

    stop_conditions = [
        "Caída sostenida de NDVI durante dos cortes consecutivos",
        "Incremento de enfermedad o malezas en focos repetidos",
        "Humedad crítica sin pronóstico de recarga",
    ]

    if focus == "sanity":
        stop_conditions.append("Escalada rápida de síntomas sin confirmar diagnóstico a campo")
    elif focus == "water":
        stop_conditions.append("Persistencia del déficit hídrico por más de 48-72 h")

    notes = (
        "Módulo agronómico basado en reglas interpretables y conocimiento de base. "
        "Puede ampliarse con mapas de suelo, clima y series históricas."
    )

    if knowledge_hits:
        notes += f" Se recuperaron {len(knowledge_hits)} referencias técnicas relevantes del compendio."
        if source_refs:
            notes += f" Referencias base: {', '.join(source_refs[:4])}."

    response = AgronomistAnalyzeResponse(
        crop=payload.crop,
        location=payload.location,
        summary=summary,
        confidence=confidence,
        soil_status=soil_status,
        vegetation_status=vegetation_status,
        disease_risk=disease_risk,
        weed_risk=weed_risk,
        sowing_window=sowing_window,
        fertilization_plan=fertilization_plan,
        irrigation_plan=irrigation_plan,
        scouting_actions=scouting_actions,
        next_steps=next_steps,
        stop_conditions=stop_conditions,
        notes=notes,
    )

    llm_patch = _llm_refine(payload, response)
    response = _apply_llm_patch(response, llm_patch)
    return response


@lru_cache(maxsize=1)
def legacy_rulebook() -> tuple[str, ...]:
    return tuple(AGRONOMIST_GENERIC_RULES)