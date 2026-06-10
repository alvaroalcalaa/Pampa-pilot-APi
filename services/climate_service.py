from __future__ import annotations

from app.schemas import (
    GDDRequest,
    GDDResponse,
    SowingWindowRequest,
    SowingWindowResponse,
    WaterBalanceRequest,
    WaterBalanceResponse,
)


def calculate_gdd(req: GDDRequest) -> GDDResponse:
    gdd = max(0.0, ((req.tmax + req.tmin) / 2.0) - req.tbase)
    progress_pct = min(100.0, round((gdd / 1200.0) * 100.0, 1))
    stage = "vegetativo" if progress_pct < 35 else "floración" if progress_pct < 70 else "llenado"

    return GDDResponse(
        gdd=round(gdd, 2),
        progress_pct=progress_pct,
        stage=stage,
    )


def calculate_water_balance(req: WaterBalanceRequest) -> WaterBalanceResponse:
    water_remaining = max(0.0, req.available_water_mm + req.rainfall_mm - req.etc_mm)
    pct = 0.0 if req.field_capacity_mm == 0 else min(100.0, round((water_remaining / req.field_capacity_mm) * 100.0, 1))

    alert = "Estrés hídrico rojo" if pct < 20 else "Seguimiento" if pct < 45 else "Sin alerta"

    return WaterBalanceResponse(
        water_remaining_mm=round(water_remaining, 2),
        water_available_pct=pct,
        alert=alert,
    )


def calculate_sowing_window(req: SowingWindowRequest) -> SowingWindowResponse:
    if req.soil_moisture_pct < 25 or req.temp_c < 8:
        return SowingWindowResponse(
            recommendation="Postergar siembra",
            confidence=0.88,
            next_window_days=5,
            reason="Humedad o temperatura fuera de rango operativo.",
        )

    if req.rainfall_next_5d_mm >= 10:
        return SowingWindowResponse(
            recommendation="Esperar lluvia y entrar después",
            confidence=0.83,
            next_window_days=4,
            reason="La recarga hídrica mejora implantación.",
        )

    return SowingWindowResponse(
        recommendation="Ventana apta para siembra",
        confidence=0.9,
        next_window_days=1,
        reason="Humedad y temperatura compatibles con una buena implantación.",
    )