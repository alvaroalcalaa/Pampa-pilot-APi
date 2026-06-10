from __future__ import annotations

from datetime import datetime, timedelta, timezone

from app.schemas import (
    DryDownRequest,
    DryDownResponse,
    YieldProjectionRequest,
    YieldProjectionResponse,
)


def project_yield(req: YieldProjectionRequest) -> YieldProjectionResponse:
    projected = req.historical_yield_tn_ha * (req.soil_productivity_index / 100.0) * req.climate_factor
    gap_pct = round(max(0.0, 1.0 - (projected / req.historical_yield_tn_ha)) * 100.0, 1)
    confidence = round(min(0.95, max(0.55, req.soil_productivity_index / 120.0)), 2)
    note = "Brecha moderada" if gap_pct > 30 else "Brecha controlada" if gap_pct > 10 else "Proyección estable"
    return YieldProjectionResponse(
        crop=req.crop,
        projected_yield_tn_ha=round(projected, 2),
        yield_gap_pct=gap_pct,
        confidence=confidence,
        note=note,
    )


def estimate_drydown(req: DryDownRequest) -> DryDownResponse:
    delta = max(0.0, req.current_moisture_pct - req.target_moisture_pct)
    days = int(delta / req.daily_loss_pct) if req.daily_loss_pct > 0 else 0
    target_date = datetime.now(timezone.utc) + timedelta(days=days)
    return DryDownResponse(
        days_to_target=days,
        estimated_date=target_date,
        recommendation="Programar cosecha cuando la humedad llegue al estándar comercial.",
    )