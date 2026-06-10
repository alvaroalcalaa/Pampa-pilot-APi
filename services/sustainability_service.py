from __future__ import annotations

from app.schemas import CarbonRequest, CarbonResponse


def calculate_carbon(req: CarbonRequest) -> CarbonResponse:
    total = req.liters_diesel * req.kg_co2_per_liter
    per_ha = total / req.area_ha
    return CarbonResponse(
        total_kg_co2=round(total, 2),
        kg_co2_ha=round(per_ha, 2),
        recommendation="Usar este indicador para costos y reportes de sustentabilidad.",
    )