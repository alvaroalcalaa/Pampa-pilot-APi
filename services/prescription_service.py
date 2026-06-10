from __future__ import annotations

from app.schemas import PrescriptionGenerateRequest, PrescriptionGenerateResponse


def generate_prescription(req: PrescriptionGenerateRequest) -> PrescriptionGenerateResponse:
    productivity_factor = max(0.7, min(1.15, req.soil_productivity_index / 100.0))
    ndvi_factor = 0.85 if req.ndvi < 0.45 else 0.95 if req.ndvi < 0.65 else 1.05

    crop_base_density = {
        "soja": 280000,
        "maiz": 65000,
        "trigo": 160000,
        "girasol": 55000,
        "algodon": 90000,
        "other": 120000,
    }[req.crop]

    density_pl_ha = round(crop_base_density * productivity_factor * ndvi_factor, 0)
    seed_rate_kg_ha = round(density_pl_ha / 10000.0, 1)

    n_need = max(0.0, req.target_yield_tn_ha * 35 - req.soil_n_ppm * 1.2)
    p_need = max(0.0, req.target_yield_tn_ha * 8 - req.soil_p_ppm * 0.8)
    k_need = max(0.0, req.target_yield_tn_ha * 10 - req.soil_k_ppm * 0.4)

    fertilizer_plan = [
        f"Nitrógeno objetivo: {round(n_need, 1)} kg/ha",
        f"Fósforo objetivo: {round(p_need, 1)} kg/ha",
        f"Potasio objetivo: {round(k_need, 1)} kg/ha",
    ]

    warnings: list[str] = []
    if req.ndvi < 0.45:
        warnings.append("NDVI bajo: conviene bajar densidad y revisar limitantes antes de invertir.")
    if req.soil_productivity_index < 60:
        warnings.append("Índice de productividad bajo: usar manejo por ambientes.")

    return PrescriptionGenerateResponse(
        lot_id=req.lot_id,
        crop=req.crop,
        density_pl_ha=density_pl_ha,
        seed_rate_kg_ha=seed_rate_kg_ha,
        fertilizer_plan=fertilizer_plan,
        notes="Prescripción base generada con reglas agronómicas interpretables.",
        warnings=warnings,
    )