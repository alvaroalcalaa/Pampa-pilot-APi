from __future__ import annotations

from app.schemas import SatelliteNdviRequest, SatelliteNdviResponse


def analyze_ndvi(req: SatelliteNdviRequest) -> SatelliteNdviResponse:
    if req.ndvi < 0.4:
        return SatelliteNdviResponse(
            lot_id=req.lot_id,
            ndvi=req.ndvi,
            trend="bajando",
            alert="Caída de vigor detectada",
            recommendation="Revisar estrés hídrico, plagas o compactación.",
        )
    if req.ndvi < 0.65:
        return SatelliteNdviResponse(
            lot_id=req.lot_id,
            ndvi=req.ndvi,
            trend="estable",
            alert="Seguimiento preventivo",
            recommendation="Mantener monitoreo semanal.",
        )
    return SatelliteNdviResponse(
        lot_id=req.lot_id,
        ndvi=req.ndvi,
        trend="subiendo",
        alert="Sin alerta",
        recommendation="Continuar con manejo normal.",
    )