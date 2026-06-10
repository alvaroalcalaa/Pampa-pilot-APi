from __future__ import annotations

from app.schemas import CapacityRequest, CapacityResponse, OverlapRequest, OverlapResponse


def calculate_capacity(req: CapacityRequest) -> CapacityResponse:
    ha_per_hour = (req.width_m * req.speed_kmh * (req.efficiency_pct / 100.0)) / 10.0
    return CapacityResponse(
        ha_per_hour=round(ha_per_hour, 2),
        formula="(ancho_m * velocidad_kmh * eficiencia) / 10",
    )


def calculate_overlap(req: OverlapRequest) -> OverlapResponse:
    efficiency_pct = round((req.covered_area_ha / req.total_area_ha) * 100.0, 1)
    overlap_pct = round((req.overlap_area_ha / req.total_area_ha) * 100.0, 1)
    uncovered = round(max(0.0, req.total_area_ha - req.covered_area_ha), 2)
    alert = "Overlap crítico" if overlap_pct > 5 else "Overlap aceptable" if overlap_pct > 0 else "Sin overlap"
    return OverlapResponse(
        efficiency_pct=efficiency_pct,
        overlap_pct=overlap_pct,
        uncovered_area_ha=uncovered,
        alert=alert,
    )