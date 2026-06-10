from __future__ import annotations

from app.schemas import CostBreakdown, FinanceSimulationRequest, FinanceSimulationResponse


def _round(value: float) -> float:
    return round(float(value), 2)


def _recommendation(margin_usd: float, gross_revenue_usd: float) -> str:
    if gross_revenue_usd <= 0:
        return "mantener_posicion"
    ratio = margin_usd / gross_revenue_usd
    if ratio >= 0.08:
        return "comprar_insumos"
    if ratio <= -0.05:
        return "cubrir_ventas"
    return "mantener_posicion"


def simulate_finance(payload: FinanceSimulationRequest) -> FinanceSimulationResponse:
    exchange_rate = float(payload.exchange_rate_ars_usd)
    area_ha = float(payload.area_ha)

    yield_ton_ha = float(payload.yield_kg_ha) / 1000.0
    gross_revenue_usd_ha = yield_ton_ha * float(payload.price_usd_ton)
    gross_revenue_usd = gross_revenue_usd_ha * area_ha
    gross_revenue_ars = gross_revenue_usd * exchange_rate

    dex_impact_usd = gross_revenue_usd * (float(payload.dex_rate_pct) / 100.0)
    urea_cost_usd = area_ha * (float(payload.urea_kg_ha) / 1000.0) * float(payload.urea_price_usd_ton)
    gasoil_price_usd_l = float(payload.gasoil_price_ars_l) / exchange_rate
    gasoil_cost_usd = area_ha * float(payload.gasoil_l_ha) * gasoil_price_usd_l

    total_cost_usd = urea_cost_usd + gasoil_cost_usd
    margin_usd = gross_revenue_usd - (dex_impact_usd + total_cost_usd)
    margin_ars = margin_usd * exchange_rate
    cost_ars = (dex_impact_usd + total_cost_usd) * exchange_rate
    impact_usd = margin_usd
    impact_ars = margin_ars

    recommendation = _recommendation(margin_usd, gross_revenue_usd)

    return FinanceSimulationResponse(
        area_ha=_round(area_ha),
        exchange_rate_ars_usd=_round(exchange_rate),
        gross_revenue_usd=_round(gross_revenue_usd),
        gross_revenue_ars=_round(gross_revenue_ars),
        cost_ars=_round(cost_ars),
        margin_ars=_round(margin_ars),
        margin_usd=_round(margin_usd),
        impact_usd=_round(impact_usd),
        impact_ars=_round(impact_ars),
        delta_ars_vs_base=_round(margin_ars),
        delta_usd_vs_base=_round(margin_usd),
        recommendation=recommendation,
        assumptions=[
            f"Tipo de cambio usado: {exchange_rate}",
            f"DEX aplicado: {payload.dex_rate_pct}%",
            "Urea y gasoil calculados por hectárea",
        ],
        notes="Modelo económico simple para decisiones rápidas. Luego se puede enchufar sensibilidad o escenarios múltiples.",
        cost_breakdown=CostBreakdown(
            dex_impact_usd=_round(dex_impact_usd),
            urea_cost_usd=_round(urea_cost_usd),
            gasoil_cost_usd=_round(gasoil_cost_usd),
            total_cost_usd=_round(dex_impact_usd + total_cost_usd),
        ),
    )
