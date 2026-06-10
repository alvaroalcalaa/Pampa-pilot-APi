from __future__ import annotations

from app.core.config import EXCHANGE_RATE_DEFAULT, NDVI_FINANCIAL_THRESHOLD, NDVI_TECHNICAL_THRESHOLD
from app.schemas import (
    AgronomistAnalyzeRequest,
    DtcDiagnosisRequest,
    FinanceSimulationRequest,
    OrchestratorAnalyzeRequest,
    OrchestratorAnalyzeResponse,
)
from app.services.agronomist_service import analyze_agronomist
from app.services.dtc_service import diagnose_dtc
from app.services.finance_service import simulate_finance


def _crop_defaults(crop: str) -> tuple[float, float]:
    crop = crop.lower().strip()
    if crop == "maiz":
        return 195.0, 9200.0
    if crop == "trigo":
        return 230.0, 3800.0
    if crop == "girasol":
        return 360.0, 2600.0
    if crop == "algodon":
        return 550.0, 2500.0
    return 340.0, 3400.0


def analyze_orchestrator(payload: OrchestratorAnalyzeRequest) -> OrchestratorAnalyzeResponse:
    ndvi = payload.ndvi
    location_label = payload.location.get("label", "lote")
    area_ha = payload.area_ha or 100.0

    technical_request = DtcDiagnosisRequest(
        code="000107.00",
        equipment="Equipo no informado",
        symptom="Consulta generada desde orquestador",
        context=f"NDVI={ndvi:.2f} en {location_label}",
    )

    agronomist_request = AgronomistAnalyzeRequest(
        crop=payload.crop,
        location=location_label,
        area_ha=area_ha,
        ndvi=ndvi,
        phenology_stage="vegetativo",
        soil_moisture_pct=35 if ndvi >= NDVI_FINANCIAL_THRESHOLD else 25,
        rainfall_last_7d_mm=8 if ndvi >= NDVI_FINANCIAL_THRESHOLD else 2,
        temp_c=28,
        soil_n_ppm=22,
        soil_p_ppm=13,
        soil_k_ppm=165,
        weed_pressure="medium" if ndvi >= 0.5 else "high",
        disease_pressure="medium" if ndvi >= 0.5 else "high",
    )

    price, yield_kg_ha = _crop_defaults(payload.crop)
    finance_request = FinanceSimulationRequest(
        area_ha=area_ha,
        yield_kg_ha=yield_kg_ha,
        price_usd_ton=price,
        dex_rate_pct=12.0,
        urea_kg_ha=60.0 if ndvi < NDVI_FINANCIAL_THRESHOLD else 45.0,
        urea_price_usd_ton=550.0,
        gasoil_l_ha=18.0 if ndvi < NDVI_FINANCIAL_THRESHOLD else 14.0,
        gasoil_price_ars_l=1200.0,
        exchange_rate_ars_usd=EXCHANGE_RATE_DEFAULT,
    )

    if ndvi < NDVI_TECHNICAL_THRESHOLD:
        technical = diagnose_dtc(technical_request)
        agronomist = analyze_agronomist(agronomist_request)
        return OrchestratorAnalyzeResponse(
            decision="technical",
            decision_type="technical",
            summary="El lote muestra estrés agronómico y conviene resolver lo técnico primero.",
            recommendation="Priorizar diagnóstico técnico y recorrida a campo.",
            reason="NDVI bajo con potencial impacto productivo y necesidad de corrección temprana.",
            confidence=0.92,
            suggested_flow="agronomist",
            next_actions=[
                "Abrir diagnóstico técnico",
                "Hacer recorrida de campo en 24 h",
                "Validar humedad, densidad y foco sanitario",
            ],
            technical=technical,
            financial=None,
            agronomist=agronomist,
        )

    if ndvi < NDVI_FINANCIAL_THRESHOLD:
        technical = diagnose_dtc(technical_request)
        financial = simulate_finance(finance_request)
        agronomist = analyze_agronomist(agronomist_request)
        return OrchestratorAnalyzeResponse(
            decision="mixed",
            decision_type="mixed",
            summary="La señal de biomasa está en zona intermedia: conviene cruzar ambiente y margen antes de decidir.",
            recommendation="Cruzar la señal agronómica con el impacto económico antes de intervenir.",
            reason="Hay variabilidad, pero todavía hay margen para decidir entre corrección técnica y optimización económica.",
            confidence=0.87,
            suggested_flow="orchestrator",
            next_actions=[
                "Abrir técnico + agronómico",
                "Evaluar costos de intervención",
                "Consolidar una sola recomendación operativa",
            ],
            technical=technical,
            financial=financial,
            agronomist=agronomist,
        )

    financial = simulate_finance(finance_request)
    agronomist = analyze_agronomist(agronomist_request)
    return OrchestratorAnalyzeResponse(
        decision="financial",
        decision_type="financial",
        summary="La señal del lote es estable y la decisión principal es financiera.",
        recommendation="El lote está agronómicamente estable; conviene optimizar el margen y la comercialización.",
        reason="NDVI sólido y suficiente estabilidad para pasar la decisión al plano económico.",
        confidence=0.88,
        suggested_flow="finance",
        next_actions=[
            "Revisar margen y sensibilidad de costos",
            "Definir estrategia comercial",
            "Mantener monitoreo remoto del lote",
        ],
        technical=None,
        financial=financial,
        agronomist=agronomist,
    )
