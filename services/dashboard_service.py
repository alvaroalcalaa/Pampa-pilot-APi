from __future__ import annotations

from collections import Counter
from datetime import datetime, timezone

from app.data.mock_data import CLIMATE_RAW, CHART_SERIES, MARKET_QUOTES_RAW
from app.schemas import ChartPoint, Climate, DashboardOverviewResponse, KPI, MachineAlert, MarketQuote
from app.services.lots_service import list_lot_summaries


def build_dashboard_overview() -> DashboardOverviewResponse:
    lots = list_lot_summaries()
    quotes = [MarketQuote(**item) for item in MARKET_QUOTES_RAW]

    total_area = round(sum(l.hectareas for l in lots), 1)
    avg_ndvi = round(sum(l.ndvi for l in lots) / len(lots), 2) if lots else 0.0
    avg_rinde = round(sum(l.rinde for l in lots) / len(lots), 1) if lots else 0.0
    alerts = sum(1 for l in lots if l.ndvi < 0.5 or l.humedad < 40)

    crop_counter = Counter(l.cultivo for l in lots)
    main_lot = lots[0] if lots else None

    climate = Climate(**CLIMATE_RAW)
    chart = [ChartPoint(**item) for item in CHART_SERIES]

    machine_alert = MachineAlert(
        titulo="Monitoreo preventivo",
        subtitle=f"{main_lot.nombre if main_lot else 'Lote'} requiere inspección satelital y recorrida puntual.",
        severity="medium" if alerts else "low",
        confidence=0.78,
        progress=42,
        action="Abrir análisis técnico",
    )

    kpis = [
        KPI(label="Hectáreas monitoreadas", value=f"{total_area:,.1f}", unit="ha", delta="+4.2%", positive=True),
        KPI(label="Lotes activos", value=str(len(lots)), unit="", delta="+2", positive=True),
        KPI(label="NDVI promedio", value=f"{avg_ndvi:.2f}", unit="", delta="+0.03", positive=True),
        KPI(label="Rinde medio", value=f"{avg_rinde:.1f}", unit="qq/ha", delta="+1.1", positive=True),
        KPI(label="Alertas críticas", value=str(alerts), unit="", delta="-1", positive=False),
    ]

    return DashboardOverviewResponse(
        generated_at=datetime.now(timezone.utc),
        kpis=kpis,
        chart=chart,
        clima=climate,
        pizarra_rosario=quotes,
        machine_alert=machine_alert,
        recent_lots=lots,
    )
