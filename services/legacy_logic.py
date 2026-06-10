from __future__ import annotations

from datetime import datetime, timezone
from math import fsum
from statistics import fmean
from typing import Dict, List

from app.schemas import (
    Climate,
    CostBreakdown,
    DashboardOverviewResponse,
    DtcDiagnosisRequest,
    DtcDiagnosisResponse,
    FinanceSimulationRequest,
    FinanceSimulationResponse,
    KPI,
    MachineAlert,
    MarketQuote,
    OrchestratorAnalyzeRequest,
    OrchestratorAnalyzeResponse,
    LotFeature,
    LotGeometryPoint,
    LotSummary,
    InsightBundle,
    SeedCatalogResponse,
    SeedItem,
    ChartPoint,
)

EXCHANGE_RATE_DEFAULT = 1368.0

SEED_CATALOG: List[SeedItem] = [
    SeedItem(
        marca="Don Mario",
        cultivo="Soja",
        variedad="DM 40R16",
        ciclo="Corto",
        score_ia=94,
        badge="Top match",
        resistencia=["Roya", "Cancro del tallo", "Buena performance en secano"],
    ),
    SeedItem(
        marca="NK",
        cultivo="Maíz",
        variedad="NK 835 VIPTERA",
        ciclo="Intermedio",
        score_ia=89,
        badge="Alta sanidad",
        resistencia=["Tolerancia a roya", "Buen stand inicial"],
    ),
    SeedItem(
        marca="Pioneer",
        cultivo="Soja",
        variedad="P39A70",
        ciclo="Intermedio",
        score_ia=86,
        badge="Estable",
        resistencia=["Estabilidad de rinde", "Comportamiento parejo"],
    ),
]

LOTS_DB: List[LotFeature] = [
    LotFeature(
        id="lot-ombu",
        nombre="El Ombú",
        cultivo="Soja",
        hectareas=182.5,
        rinde=41.2,
        ndvi=0.71,
        humedad=57.0,
        geometry=[
            LotGeometryPoint(lat=-34.72, lng=-61.48),
            LotGeometryPoint(lat=-34.70, lng=-61.41),
            LotGeometryPoint(lat=-34.76, lng=-61.39),
            LotGeometryPoint(lat=-34.78, lng=-61.46),
        ],
        insights={
            "rinde": InsightBundle(
                titulo="Productividad media con variabilidad moderada",
                detalle="El lote muestra zonas de desempeño parejo con algunos ambientes que caen por debajo de la media.",
                recomendacion="Aplicar manejo por ambientes y priorizar nutrición balanceada.",
            ),
            "ndvi": InsightBundle(
                titulo="Vigor vegetativo sano",
                detalle="NDVI consistente con buen cierre de surco y cobertura uniforme.",
                recomendacion="Sostener monitoreo satelital cada 7 días.",
            ),
            "humedad": InsightBundle(
                titulo="Humedad disponible estable",
                detalle="Perfil con humedad suficiente para sostener desarrollo en el corto plazo.",
                recomendacion="Evitar intervenciones que expongan el suelo.",
            ),
        },
        recomendacion="Mantener monitoreo y preparar una corrección nutricional liviana.",
        historial=["Campaña 2024/25: 39 qq/ha", "Campaña 2025/26: 41 qq/ha"],
    ),
    LotFeature(
        id="lot-la-linda",
        nombre="La Linda",
        cultivo="Maíz",
        hectareas=245.0,
        rinde=89.5,
        ndvi=0.82,
        humedad=63.0,
        geometry=[
            LotGeometryPoint(lat=-33.95, lng=-60.95),
            LotGeometryPoint(lat=-33.92, lng=-60.88),
            LotGeometryPoint(lat=-33.99, lng=-60.84),
            LotGeometryPoint(lat=-34.01, lng=-60.92),
        ],
        insights={
            "rinde": InsightBundle(
                titulo="Lote de alto potencial",
                detalle="La curva de productividad es alta y homogénea.",
                recomendacion="Maximizar eficiencia de insumos y logística.",
            ),
            "ndvi": InsightBundle(
                titulo="Vigor excelente",
                detalle="Cobertura foliar alta y muy buena respuesta vegetativa.",
                recomendacion="Solo monitoreo preventivo.",
            ),
            "humedad": InsightBundle(
                titulo="Reserva hídrica favorable",
                detalle="Buen margen para sostener la ventana operativa.",
                recomendacion="Mantener plan de aplicación sin urgencias.",
            ),
        },
        recomendacion="Continuar con estrategia de mantenimiento y monitoreo remoto.",
        historial=["Campaña 2024/25: 84 qq/ha", "Campaña 2025/26: 89 qq/ha"],
    ),
    LotFeature(
        id="lot-los-robles",
        nombre="Los Robles",
        cultivo="Trigo",
        hectareas=133.0,
        rinde=32.8,
        ndvi=0.46,
        humedad=34.5,
        geometry=[
            LotGeometryPoint(lat=-36.10, lng=-62.20),
            LotGeometryPoint(lat=-36.06, lng=-62.10),
            LotGeometryPoint(lat=-36.14, lng=-62.05),
            LotGeometryPoint(lat=-36.18, lng=-62.16),
        ],
        insights={
            "rinde": InsightBundle(
                titulo="Productividad deprimida",
                detalle="El ambiente muestra zonas de bajo desempeño y fuerte variabilidad.",
                recomendacion="Hacer diagnóstico de compactación y nutrición.",
            ),
            "ndvi": InsightBundle(
                titulo="Estrés vegetativo visible",
                detalle="El verde satelital cayó por debajo del umbral de confort.",
                recomendacion="Activar inspección a campo urgente.",
            ),
            "humedad": InsightBundle(
                titulo="Humedad ajustada",
                detalle="La ventana de manejo es sensible a nuevos déficits.",
                recomendacion="Evitar labores que aumenten estrés hídrico.",
            ),
        },
        recomendacion="Priorizar diagnóstico técnico antes de invertir insumos.",
        historial=["Campaña 2024/25: 31 qq/ha", "Campaña 2025/26: 33 qq/ha"],
    ),
]

def _timestamp() -> datetime:
    return datetime.now(timezone.utc)

def build_dashboard() -> DashboardOverviewResponse:
    total_area = round(fsum(l.hectareas for l in LOTS_DB), 1)
    avg_ndvi = round(fmean(l.ndvi for l in LOTS_DB), 2)
    avg_rinde = round(fmean(l.rinde for l in LOTS_DB), 1)
    alerts = sum(1 for l in LOTS_DB if l.ndvi < 0.5 or l.humedad < 40)

    chart = [
        ChartPoint(label="Ene", realized=248.0, projected=260.0),
        ChartPoint(label="Feb", realized=252.0, projected=268.0),
        ChartPoint(label="Mar", realized=261.0, projected=272.0),
        ChartPoint(label="Abr", realized=268.0, projected=279.0),
        ChartPoint(label="May", realized=275.0, projected=286.0),
        ChartPoint(label="Jun", realized=281.0, projected=294.0),
    ]

    clima = Climate(
        ubicacion="Zona núcleo · Santa Fe",
        temp=23.4,
        condicion="Parcialmente nublado",
        humedad=61.0,
        viento=14.0,
        pronostico="Ventana estable en 72 h con baja probabilidad de lluvia.",
    )

    pizarra = [
        MarketQuote(producto="Soja Mayo", precio="USD 342", unidad="/tn", delta="+1.8%"),
        MarketQuote(producto="Maíz Julio", precio="USD 198", unidad="/tn", delta="-0.7%"),
        MarketQuote(producto="Trigo Dic", precio="USD 221", unidad="/tn", delta="+0.4%"),
    ]

    most_critical = sorted(LOTS_DB, key=lambda l: (l.ndvi, l.humedad))[0]
    machine_alert = MachineAlert(
        titulo="Monitoreo preventivo",
        subtitle=f"{most_critical.nombre} requiere inspección satelital y recorrida puntual.",
        severity="medium" if alerts else "low",
        confidence=0.78,
        progress=42,
        action="Abrir análisis técnico",
    )

    kpis = [
        KPI(label="Hectáreas monitoreadas", value=f"{total_area:,.1f}", unit="ha", delta="+4.2%", positive=True),
        KPI(label="Lotes activos", value=str(len(LOTS_DB)), unit="", delta="+2", positive=True),
        KPI(label="NDVI promedio", value=f"{avg_ndvi:.2f}", unit="", delta="+0.03", positive=True),
        KPI(label="Rinde medio", value=f"{avg_rinde:.1f}", unit="qq/ha", delta="+1.1", positive=True),
        KPI(label="Alertas críticas", value=str(alerts), unit="", delta="-1", positive=False),
    ]

    recent_lots = [
        LotSummary(
            id=lot.id,
            nombre=lot.nombre,
            cultivo=lot.cultivo,
            hectareas=lot.hectareas,
            rinde=lot.rinde,
            ndvi=lot.ndvi,
            humedad=lot.humedad,
        )
        for lot in LOTS_DB
    ]

    return DashboardOverviewResponse(
        generated_at=_timestamp(),
        kpis=kpis,
        chart=chart,
        clima=clima,
        pizarra_rosario=pizarra,
        machine_alert=machine_alert,
        recent_lots=recent_lots,
    )

def diagnose_dtc(payload: DtcDiagnosisRequest) -> DtcDiagnosisResponse:
    text = f"{payload.code} {payload.equipment} {payload.symptom} {payload.context}".lower()

    if any(k in text for k in ["hidraul", "pressure", "presion", "presión"]):
        module = "hidráulica"
        severity = "high"
        likely_causes = [
            "Bajo nivel o contaminación de aceite",
            "Filtro hidráulico obstruido",
            "Bomba con desgaste o cavitación",
        ]
        immediate_actions = [
            "Detener la máquina si la presión cae fuera de rango operativo",
            "Verificar nivel y temperatura de aceite",
            "Inspeccionar filtros y conexiones",
        ]
        corrective_actions = [
            "Cambiar filtro hidráulico",
            "Revisar bomba, mangueras y válvulas",
            "Correr test de presión con manómetro",
        ]
        stop_conditions = [
            "Presión por debajo del umbral del fabricante",
            "Temperatura de aceite fuera de rango",
        ]
        diagnosis = f"Posible falla del circuito hidráulico en {payload.equipment}"
        confidence = 0.89

    elif any(k in text for k in ["motor", "temperatura", "overheat", "oil", "aceite"]):
        module = "motor"
        severity = "medium"
        likely_causes = [
            "Filtro de aire sucio",
            "Sobrecarga térmica",
            "Nivel de fluidos bajo",
        ]
        immediate_actions = [
            "Reducir carga y monitorear temperatura",
            "Revisar refrigeración y filtros",
        ]
        corrective_actions = [
            "Limpiar radiador",
            "Reemplazar filtros",
            "Validar sensores",
        ]
        stop_conditions = [
            "Temperatura sostenida sobre el límite seguro",
        ]
        diagnosis = f"Condición anómala en el sistema motor de {payload.equipment}"
        confidence = 0.83

    elif any(k in text for k in ["electr", "sensor", "ecu", "can", "cable"]):
        module = "eléctrico"
        severity = "medium"
        likely_causes = [
            "Sensor intermitente",
            "Falla de cableado",
            "Bajo voltaje de batería",
        ]
        immediate_actions = [
            "Reiniciar y registrar código",
            "Medir voltaje y continuidad",
        ]
        corrective_actions = [
            "Revisar arnés y conectores",
            "Calibrar o reemplazar sensor",
        ]
        stop_conditions = [
            "Falla recurrente durante la operación",
        ]
        diagnosis = f"Posible falla eléctrica/electrónica en {payload.equipment}"
        confidence = 0.79

    else:
        module = "general"
        severity = "low"
        likely_causes = [
            "Evento no tipificado en la base actual",
            "Requiere revisión manual del manual técnico",
        ]
        immediate_actions = [
            "Registrar evidencia fotográfica",
            "Validar contexto de operación",
        ]
        corrective_actions = [
            "Cruzar con manual de servicio",
            "Elevar a diagnóstico asistido",
        ]
        stop_conditions = [
            "Repetición del código en la próxima corrida",
        ]
        diagnosis = f"Evento no categorizado para {payload.equipment}"
        confidence = 0.62

    notes = (
        f"Código {payload.code} evaluado con contexto operativo. "
        f"Prioridad según severidad: {severity}."
    )

    return DtcDiagnosisResponse(
        diagnosis=diagnosis,
        module=module,
        severity=severity,  # type: ignore[arg-type]
        confidence=confidence,
        likely_causes=likely_causes,
        immediate_actions=immediate_actions,
        corrective_actions=corrective_actions,
        stop_conditions=stop_conditions,
        notes=notes,
        source_refs=[
            "manual-servicio-interno",
            f"unidad:{payload.equipment}",
            f"codigo:{payload.code}",
        ],
    )

def simulate_finance(payload: FinanceSimulationRequest) -> FinanceSimulationResponse:
    tons_per_ha = payload.yield_qq_ha / 10.0
    gross_revenue_usd = tons_per_ha * payload.price_usd_ton * payload.area_ha
    gross_revenue_ars = gross_revenue_usd * payload.exchange_rate_ars_usd

    dex_impact_usd = gross_revenue_usd * (payload.dex_pct / 100.0)
    urea_cost_usd = (payload.area_ha * payload.urea_kg_ha / 1000.0) * payload.urea_price_usd_ton
    gasoil_cost_ars = payload.area_ha * payload.gasoil_l_ha * payload.gasoil_price_ars_l
    gasoil_cost_usd = gasoil_cost_ars / payload.exchange_rate_ars_usd

    total_cost_usd = dex_impact_usd + urea_cost_usd + gasoil_cost_usd
    impact_usd = gross_revenue_usd - total_cost_usd
    impact_ars = impact_usd * payload.exchange_rate_ars_usd

    if impact_usd >= 0:
        recommendation = "La combinación actual deja margen positivo; conviene sostener el plan técnico con seguimiento de costos."
    elif impact_usd >= -5000:
        recommendation = "Margen ajustado: revisar dosis de urea y gasto de gasoil antes de escalar superficie."
    else:
        recommendation = "Margen negativo: priorizar recorte de costos y reevaluar estrategia comercial."

    return FinanceSimulationResponse(
        area_ha=payload.area_ha,
        exchange_rate_ars_usd=payload.exchange_rate_ars_usd,
        gross_revenue_usd=round(gross_revenue_usd, 2),
        gross_revenue_ars=round(gross_revenue_ars, 2),
        impact_usd=round(impact_usd, 2),
        impact_ars=round(impact_ars, 2),
        cost_breakdown=CostBreakdown(
            dex_impact_usd=round(dex_impact_usd, 2),
            urea_cost_usd=round(urea_cost_usd, 2),
            gasoil_cost_usd=round(gasoil_cost_usd, 2),
            total_cost_usd=round(total_cost_usd, 2),
        ),
        recommendation=recommendation,
    )

def _crop_defaults(crop: str) -> Dict[str, float]:
    key = crop.lower().strip()
    if key == "maiz":
        return {"price_usd_ton": 195.0, "yield_qq_ha": 92.0}
    if key == "trigo":
        return {"price_usd_ton": 230.0, "yield_qq_ha": 38.0}
    if key == "girasol":
        return {"price_usd_ton": 360.0, "yield_qq_ha": 24.0}
    return {"price_usd_ton": 340.0, "yield_qq_ha": 32.0}

def get_lotes_db() -> List[LotFeature]:
    return LOTS_DB

def get_seed_catalog() -> SeedCatalogResponse:
    return SeedCatalogResponse(items=SEED_CATALOG)

def analyze_orchestrator(payload: OrchestratorAnalyzeRequest) -> OrchestratorAnalyzeResponse:
    if payload.ndvi < 0.45:
        technical_req = DtcDiagnosisRequest(
            code=payload.code or "000107.00",
            equipment=payload.equipment or "Equipo no informado",
            symptom=payload.symptom or "Caída de vigor vegetativo",
            context=payload.context or f"NDVI bajo detectado en {payload.location} para {payload.crop}",
        )
        technical = diagnose_dtc(technical_req)

        return OrchestratorAnalyzeResponse(
            decision_type="technical",
            summary="El lote muestra estrés agronómico y requiere diagnóstico técnico primero.",
            confidence=0.91,
            recommended_module="dtc",
            next_step="Abrir diagnóstico técnico y tomar muestra/recorrida a campo.",
            technical=technical,
            financial=None,
        )

    if payload.ndvi < 0.68:
        technical_req = DtcDiagnosisRequest(
            code=payload.code or "000107.00",
            equipment=payload.equipment or "Equipo no informado",
            symptom=payload.symptom or "Variabilidad moderada del lote",
            context=payload.context or f"NDVI intermedio en {payload.location} para {payload.crop}",
        )
        technical = diagnose_dtc(technical_req)

        finance_defaults = _crop_defaults(payload.crop)
        finance_req = FinanceSimulationRequest(
            area_ha=payload.area_ha or 100.0,
            price_usd_ton=finance_defaults["price_usd_ton"],
            yield_qq_ha=finance_defaults["yield_qq_ha"],
            dex_pct=12.0,
            urea_kg_ha=60.0,
            urea_price_usd_ton=550.0,
            gasoil_l_ha=18.0,
            gasoil_price_ars_l=1200.0,
            exchange_rate_ars_usd=EXCHANGE_RATE_DEFAULT,
        )
        financial = simulate_finance(finance_req)

        return OrchestratorAnalyzeResponse(
            decision_type="mixed",
            summary="Se recomienda cruzar señal agronómica con impacto económico antes de decidir la intervención.",
            confidence=0.86,
            recommended_module="orchestrator",
            next_step="Abrir técnico + financiero y consolidar una única recomendación.",
            technical=technical,
            financial=financial,
        )

    finance_defaults = _crop_defaults(payload.crop)
    finance_req = FinanceSimulationRequest(
        area_ha=payload.area_ha or 100.0,
        price_usd_ton=finance_defaults["price_usd_ton"],
        yield_qq_ha=finance_defaults["yield_qq_ha"],
        dex_pct=12.0,
        urea_kg_ha=45.0,
        urea_price_usd_ton=550.0,
        gasoil_l_ha=14.0,
        gasoil_price_ars_l=1200.0,
        exchange_rate_ars_usd=EXCHANGE_RATE_DEFAULT,
    )
    financial = simulate_finance(finance_req)

    return OrchestratorAnalyzeResponse(
        decision_type="financial",
        summary="El lote está agronómicamente estable; conviene optimizar el margen y la comercialización.",
        confidence=0.88,
        recommended_module="finance",
        next_step="Abrir simulador financiero y revisar sensibilidad de costos.",
        technical=None,
        financial=financial,
    )