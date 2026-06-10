from __future__ import annotations

import re
from typing import Any

from app.data.mock_data import DTC_KB
from app.schemas import DtcDiagnosisRequest, DtcDiagnosisResponse

_CODE_PATTERN = re.compile(r"^\d{6}\.\d{2}$")


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower().strip())


def _score_entry(entry: dict[str, Any], haystack: str) -> int:
    score = 0
    if entry["code"] in haystack:
        score += 10
    for keyword in entry.get("keywords", []):
        if keyword in haystack:
            score += 2
    return score


def _pick_entry(payload: DtcDiagnosisRequest) -> dict[str, Any] | None:
    haystack = _normalize(" ".join([payload.code or "", payload.equipment or "", payload.symptom or "", payload.context or ""]))
    exact = next((entry for entry in DTC_KB if entry["code"] == payload.code.strip()), None)
    if exact is not None:
        return exact
    ranked = sorted(DTC_KB, key=lambda entry: _score_entry(entry, haystack), reverse=True)
    best = ranked[0] if ranked else None
    if best is not None and _score_entry(best, haystack) > 0:
        return best
    return None


def diagnose_dtc(payload: DtcDiagnosisRequest) -> DtcDiagnosisResponse:
    code = payload.code.strip()
    if not _CODE_PATTERN.match(code):
        return DtcDiagnosisResponse(
            diagnosis="Formato de código inválido",
            module="validación",
            severity="low",
            confidence=0.1,
            likely_causes=["El código no respeta el patrón esperado"],
            immediate_actions=["Verificar formato del DTC"],
            corrective_actions=["Reingresar el código correcto"],
            stop_conditions=["No aplicar correcciones sobre un código inválido"],
            notes="El código debe cumplir el patrón 000000.00.",
            source_refs=["Validación de entrada"],
        )

    match = _pick_entry(payload)
    if match is None:
        return DtcDiagnosisResponse(
            diagnosis="No hay coincidencia técnica confiable en la base de diagnóstico",
            module="Desconocido",
            severity="medium",
            confidence=0.28,
            likely_causes=[
                "Falta de cobertura documental para ese código o síntoma.",
                "Necesitás ampliar contexto operativo y validar el DTC exacto.",
            ],
            immediate_actions=[
                "Registrar código exacto, equipo, síntoma y contexto.",
                "Revisar el manual técnico correspondiente.",
            ],
            corrective_actions=[
                "Ingestar el manual correcto y volver a consultar.",
                "No tomar decisiones de mantenimiento sin validar la falla.",
            ],
            stop_conditions=["Si la máquina está en condición insegura, detener la operación."],
            notes="La búsqueda no encontró un match técnico suficientemente confiable.",
            source_refs=["Base técnica AgroCopilot"],
        )

    confidence = float(match.get("confidence", 0.85))
    return DtcDiagnosisResponse(
        diagnosis=match["diagnosis"],
        module=match["module"],
        severity=match["severity"],
        confidence=confidence,
        likely_causes=list(match["likely_causes"]),
        immediate_actions=list(match["immediate_actions"]),
        corrective_actions=list(match["corrective_actions"]),
        stop_conditions=list(match["stop_conditions"]),
        notes=match["notes"],
        source_refs=list(match["source_refs"]),
    )
