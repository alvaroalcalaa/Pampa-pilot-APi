from __future__ import annotations

from functools import lru_cache
from typing import Any

from app.schemas import (
    NutrientBalanceRequest,
    NutrientBalanceResponse,
    SoilProductivityRequest,
    SoilProductivityResponse,
)

PRODUCTIVITY_CATALOG: list[dict[str, Any]] = [
   {
       "provincia": "Buenos Aires",
       "departamento": "Pergamino",
       "cultivo": "maiz",
       "historical_yield": 92,
       "risk_score": 18,
       "recommended_max_ha": 25000,
       "ideal_months": [9, 10, 11],
   },
   {
       "provincia": "Buenos Aires",
       "departamento": "Pergamino",
       "cultivo": "soja",
       "historical_yield": 88,
       "risk_score": 20,
       "recommended_max_ha": 26000,
       "ideal_months": [10, 11, 12],
   },
   {
       "provincia": "Cordoba",
       "departamento": "Marcos Juarez",
       "cultivo": "maiz",
       "historical_yield": 95,
       "risk_score": 14,
       "recommended_max_ha": 30000,
       "ideal_months": [9, 10, 11],
   },
   {
       "provincia": "Santa Fe",
       "departamento": "General Lopez",
       "cultivo": "soja",
       "historical_yield": 90,
       "risk_score": 17,
       "recommended_max_ha": 22000,
       "ideal_months": [10, 11, 12],
   },
   {
       "provincia": "Chaco",
       "departamento": "Comandante Fernandez",
       "cultivo": "algodon",
       "historical_yield": 62,
       "risk_score": 58,
       "recommended_max_ha": 18000,
       "ideal_months": [11, 12, 1],
   },
]


def _normalize_text(value: str) -> str:
   return " ".join(value.lower().strip().split())


@lru_cache(maxsize=1)
def load_productivity_catalog() -> tuple[dict[str, Any], ...]:
   return tuple(PRODUCTIVITY_CATALOG)


def available_months() -> dict[int, str]:
   return {
       1: "Enero",
       2: "Febrero",
       3: "Marzo",
       4: "Abril",
       5: "Mayo",
       6: "Junio",
       7: "Julio",
       8: "Agosto",
       9: "Septiembre",
       10: "Octubre",
       11: "Noviembre",
       12: "Diciembre",
   }


def _month_name(month: int) -> str:
   return available_months().get(month, "Mes inválido")


def get_zone_crop_data(
   provincia: str,
   departamento: str,
   cultivo: str,
) -> dict[str, Any] | None:
   province_key = _normalize_text(provincia)
   department_key = _normalize_text(departamento)
   crop_key = _normalize_text(cultivo)

   for row in load_productivity_catalog():
       if (
           _normalize_text(str(row["provincia"])) == province_key
           and _normalize_text(str(row["departamento"])) == department_key
           and _normalize_text(str(row["cultivo"])) == crop_key
       ):
           return dict(row)

   return None


def month_fit_score(month: int, ideal_months: list[int]) -> int:
   if month in ideal_months:
       return 95

   for m in ideal_months:
       if abs(month - m) == 1:
           return 75

   for m in ideal_months:
       if abs(month - m) == 2:
           return 55

   return 30


def calculate_productivity_index_score(
   historical_yield: float,
   risk_score: float,
   month_score: int,
   surface_ha: float,
   recommended_max_ha: float,
) -> tuple[float, list[str]]:
   details: list[str] = []
   score = 0.0

   yield_points = historical_yield * 0.40
   score += yield_points
   details.append(f"+{yield_points:.1f} rendimiento histórico")

   season_points = month_score * 0.35
   score += season_points
   details.append(f"+{season_points:.1f} compatibilidad época de siembra")

   risk_penalty = risk_score * 0.20
   score -= risk_penalty
   details.append(f"-{risk_penalty:.1f} riesgo climático")

   if surface_ha > recommended_max_ha:
       extra_ratio = surface_ha / recommended_max_ha
       size_penalty = min((extra_ratio - 1) * 20, 15)
       score -= size_penalty
       details.append(f"-{size_penalty:.1f} superficie mayor a recomendada")
   else:
       score += 5
       details.append("+5.0 escala operativa eficiente")

   score = max(0, min(100, score))
   return round(score, 2), details


def _legacy_productivity_index(req: SoilProductivityRequest) -> SoilProductivityResponse:
   series_name = req.series_name or ""
   capacity_class = (req.capacity_class or "I").upper()
   base_yield = float(req.base_yield_tn_ha or 0)

   class_factor = {
       "I": 1.0,
       "II": 0.9,
       "III": 0.8,
       "IV": 0.7,
       "V": 0.6,
   }.get(capacity_class, 0.85)

   series_norm = _normalize_text(series_name)
   series_factor = (
       0.95
       if "pergamino" in series_norm
       else 0.90
       if "marcos" in series_norm
       else 0.85
   )

   index = round(100 * class_factor * series_factor, 1)
   coefficient = round(index / 100.0, 2)
   adjusted = round(base_yield * coefficient, 2)

   return SoilProductivityResponse(
       mode="legacy",
       series_name=series_name,
       capacity_class=capacity_class,
       index=index,
       coefficient=coefficient,
       adjusted_yield_tn_ha=adjusted,
       productivity_index=index,
       explanation=[
           f"Clase de capacidad: {capacity_class}",
           f"Factor de serie: {series_factor:.2f}",
           f"Coeficiente aplicado: {coefficient:.2f}",
           f"Rinde ajustado estimado: {adjusted:.2f} t/ha",
       ],
       recommendation="Índice calculado con el esquema legado del proyecto.",
       data_source="legacy-mock",
   )


def _zone_productivity_index(req: SoilProductivityRequest) -> SoilProductivityResponse:
   row = get_zone_crop_data(
       provincia=str(req.provincia or ""),
       departamento=str(req.departamento or ""),
       cultivo=str(req.cultivo or ""),
   )

   if row is None:
       return SoilProductivityResponse(
           mode="zone",
           provincia=req.provincia,
           departamento=req.departamento,
           cultivo=req.cultivo,
           mes_siembra=_month_name(int(req.mes_siembra or 0)),
           superficie_ha=req.superficie_ha,
           productivity_index=0.0,
           index=0.0,
           coefficient=0.0,
           explanation=["Combinación no encontrada en el catálogo mock de productividad."],
           recommendation="Revisar provincia, departamento y cultivo.",
           data_source="mock",
       )

   month = int(req.mes_siembra or 1)
   surface_ha = float(req.superficie_ha or 0)

   month_score = month_fit_score(month, list(row["ideal_months"]))
   score, details = calculate_productivity_index_score(
       historical_yield=float(row["historical_yield"]),
       risk_score=float(row["risk_score"]),
       month_score=month_score,
       surface_ha=surface_ha,
       recommended_max_ha=float(row["recommended_max_ha"]),
   )

   coefficient = round(score / 100.0, 2)

   if score >= 80:
       recommendation = "Aptitud alta: la combinación zona-cultivo-mes es favorable."
   elif score >= 60:
       recommendation = "Aptitud media: conviene monitorear riesgos y ajustar manejo."
   else:
       recommendation = "Aptitud baja: revisar estrategia de implantación y escala."

   explanation = [
       f"Provincia: {row['provincia']}",
       f"Departamento: {row['departamento']}",
       f"Cultivo: {row['cultivo']}",
       f"Mes de siembra: {_month_name(month)}",
       f"Score por mes: {month_score}",
   ] + details

   return SoilProductivityResponse(
       mode="zone",
       provincia=row["provincia"],
       departamento=row["departamento"],
       cultivo=row["cultivo"],
       mes_siembra=_month_name(month),
       superficie_ha=surface_ha,
       productivity_index=score,
       index=score,
       coefficient=coefficient,
       explanation=explanation,
       recommendation=recommendation,
       data_source="mock",
   )


def calculate_productivity_index(req: SoilProductivityRequest) -> SoilProductivityResponse:
   has_zone_fields = all(
       value is not None
       for value in (
           req.provincia,
           req.departamento,
           req.cultivo,
           req.mes_siembra,
           req.superficie_ha,
       )
   )

   if has_zone_fields:
       return _zone_productivity_index(req)

   return _legacy_productivity_index(req)


def calculate_nutrient_balance(req: NutrientBalanceRequest) -> NutrientBalanceResponse:
   factor = {
       "soja": 1.0,
       "maiz": 1.2,
       "trigo": 0.9,
       "girasol": 1.1,
       "algodon": 1.0,
       "other": 1.0,
   }[req.crop]

   extraction_n = round(req.target_yield_tn_ha * 35 * factor, 1)
   extraction_p = round(req.target_yield_tn_ha * 8 * factor, 1)
   extraction_s = round(req.target_yield_tn_ha * 5 * factor, 1)

   deficit_n = round(max(0.0, extraction_n - req.applied_n_kg_ha), 1)
   deficit_p = round(max(0.0, extraction_p - req.applied_p_kg_ha), 1)
   deficit_s = round(max(0.0, extraction_s - req.applied_s_kg_ha), 1)

   recommendation = (
       "Balance nutricional aceptable"
       if max(deficit_n, deficit_p, deficit_s) == 0
       else "Revisar reposición de nutrientes antes de cerrar la prescripción"
   )

   return NutrientBalanceResponse(
       crop=req.crop,
       extraction_n_kg_ha=extraction_n,
       extraction_p_kg_ha=extraction_p,
       extraction_s_kg_ha=extraction_s,
       deficit_n_kg_ha=deficit_n,
       deficit_p_kg_ha=deficit_p,
       deficit_s_kg_ha=deficit_s,
       recommendation=recommendation,
   )

def _normalize_text(value: str) -> str:
    return " ".join(value.lower().strip().split())


@lru_cache(maxsize=1)
def load_productivity_catalog() -> tuple[dict[str, Any], ...]:
    return tuple(PRODUCTIVITY_CATALOG)


def available_months() -> dict[int, str]:
    return {
        1: "Enero",
        2: "Febrero",
        3: "Marzo",
        4: "Abril",
        5: "Mayo",
        6: "Junio",
        7: "Julio",
        8: "Agosto",
        9: "Septiembre",
        10: "Octubre",
        11: "Noviembre",
        12: "Diciembre",
    }


def _month_name(month: int) -> str:
    return available_months().get(month, "Mes inválido")


def get_zone_crop_data(
    provincia: str,
    departamento: str,
    cultivo: str,
) -> dict[str, Any] | None:
    province_key = _normalize_text(provincia)
    department_key = _normalize_text(departamento)
    crop_key = _normalize_text(cultivo)

    for row in load_productivity_catalog():
        if (
            _normalize_text(str(row["provincia"])) == province_key
            and _normalize_text(str(row["departamento"])) == department_key
            and _normalize_text(str(row["cultivo"])) == crop_key
        ):
            return dict(row)

    return None


def month_fit_score(month: int, ideal_months: list[int]) -> int:
    if month in ideal_months:
        return 95

    for m in ideal_months:
        if abs(month - m) == 1:
            return 75

    for m in ideal_months:
        if abs(month - m) == 2:
            return 55

    return 30


def calculate_productivity_index_score(
    historical_yield: float,
    risk_score: float,
    month_score: int,
    surface_ha: float,
    recommended_max_ha: float,
) -> tuple[float, list[str]]:
    details: list[str] = []
    score = 0.0

    yield_points = historical_yield * 0.40
    score += yield_points
    details.append(f"+{yield_points:.1f} rendimiento histórico")

    season_points = month_score * 0.35
    score += season_points
    details.append(f"+{season_points:.1f} compatibilidad época de siembra")

    risk_penalty = risk_score * 0.20
    score -= risk_penalty
    details.append(f"-{risk_penalty:.1f} riesgo climático")

    if surface_ha > recommended_max_ha:
        extra_ratio = surface_ha / recommended_max_ha
        size_penalty = min((extra_ratio - 1) * 20, 15)
        score -= size_penalty
        details.append(f"-{size_penalty:.1f} superficie mayor a recomendada")
    else:
        score += 5
        details.append("+5.0 escala operativa eficiente")

    score = max(0, min(100, score))
    return round(score, 2), details


def _legacy_productivity_index(req: SoilProductivityRequest) -> SoilProductivityResponse:
    series_name = req.series_name or ""
    capacity_class = (req.capacity_class or "I").upper()
    base_yield = float(req.base_yield_tn_ha or 0)

    class_factor = {
        "I": 1.0,
        "II": 0.9,
        "III": 0.8,
        "IV": 0.7,
        "V": 0.6,
    }.get(capacity_class, 0.85)

    series_norm = _normalize_text(series_name)
    series_factor = (
        0.95
        if "pergamino" in series_norm
        else 0.90
        if "marcos" in series_norm
        else 0.85
    )

    index = round(100 * class_factor * series_factor, 1)
    coefficient = round(index / 100.0, 2)
    adjusted = round(base_yield * coefficient, 2)

    return SoilProductivityResponse(
        mode="legacy",
        series_name=series_name,
        capacity_class=capacity_class,
        index=index,
        coefficient=coefficient,
        adjusted_yield_tn_ha=adjusted,
        productivity_index=index,
        explanation=[
            f"Clase de capacidad: {capacity_class}",
            f"Factor de serie: {series_factor:.2f}",
            f"Coeficiente aplicado: {coefficient:.2f}",
            f"Rinde ajustado estimado: {adjusted:.2f} t/ha",
        ],
        recommendation="Índice calculado con el esquema legado del proyecto.",
        data_source="legacy-mock",
    )


def _zone_productivity_index(req: SoilProductivityRequest) -> SoilProductivityResponse:
    row = get_zone_crop_data(
        provincia=str(req.provincia or ""),
        departamento=str(req.departamento or ""),
        cultivo=str(req.cultivo or ""),
    )

    if row is None:
        return SoilProductivityResponse(
            mode="zone",
            provincia=req.provincia,
            departamento=req.departamento,
            cultivo=req.cultivo,
            mes_siembra=_month_name(int(req.mes_siembra or 0)),
            superficie_ha=req.superficie_ha,
            productivity_index=0.0,
            index=0.0,
            coefficient=0.0,
            explanation=["Combinación no encontrada en el catálogo mock de productividad."],
            recommendation="Revisar provincia, departamento y cultivo.",
            data_source="mock",
        )

    month = int(req.mes_siembra or 1)
    surface_ha = float(req.superficie_ha or 0)

    month_score = month_fit_score(month, list(row["ideal_months"]))
    score, details = calculate_productivity_index_score(
        historical_yield=float(row["historical_yield"]),
        risk_score=float(row["risk_score"]),
        month_score=month_score,
        surface_ha=surface_ha,
        recommended_max_ha=float(row["recommended_max_ha"]),
    )

    coefficient = round(score / 100.0, 2)

    if score >= 80:
        recommendation = "Aptitud alta: la combinación zona-cultivo-mes es favorable."
    elif score >= 60:
        recommendation = "Aptitud media: conviene monitorear riesgos y ajustar manejo."
    else:
        recommendation = "Aptitud baja: revisar estrategia de implantación y escala."

    explanation = [
        f"Provincia: {row['provincia']}",
        f"Departamento: {row['departamento']}",
        f"Cultivo: {row['cultivo']}",
        f"Mes de siembra: {_month_name(month)}",
        f"Score por mes: {month_score}",
    ] + details

    return SoilProductivityResponse(
        mode="zone",
        provincia=row["provincia"],
        departamento=row["departamento"],
        cultivo=row["cultivo"],
        mes_siembra=_month_name(month),
        superficie_ha=surface_ha,
        productivity_index=score,
        index=score,
        coefficient=coefficient,
        explanation=explanation,
        recommendation=recommendation,
        data_source="mock",
    )


def calculate_productivity_index(req: SoilProductivityRequest) -> SoilProductivityResponse:
    has_zone_fields = all(
        value is not None
        for value in (
            req.provincia,
            req.departamento,
            req.cultivo,
            req.mes_siembra,
            req.superficie_ha,
        )
    )

    if has_zone_fields:
        return _zone_productivity_index(req)

    return _legacy_productivity_index(req)


def calculate_nutrient_balance(req: NutrientBalanceRequest) -> NutrientBalanceResponse:
    factor = {
        "soja": 1.0,
        "maiz": 1.2,
        "trigo": 0.9,
        "girasol": 1.1,
        "algodon": 1.0,
        "other": 1.0,
    }[req.crop]

    extraction_n = round(req.target_yield_tn_ha * 35 * factor, 1)
    extraction_p = round(req.target_yield_tn_ha * 8 * factor, 1)
    extraction_s = round(req.target_yield_tn_ha * 5 * factor, 1)

    deficit_n = round(max(0.0, extraction_n - req.applied_n_kg_ha), 1)
    deficit_p = round(max(0.0, extraction_p - req.applied_p_kg_ha), 1)
    deficit_s = round(max(0.0, extraction_s - req.applied_s_kg_ha), 1)

    recommendation = (
        "Balance nutricional aceptable"
        if max(deficit_n, deficit_p, deficit_s) == 0
        else "Revisar reposición de nutrientes antes de cerrar la prescripción"
    )

    return NutrientBalanceResponse(
        crop=req.crop,
        extraction_n_kg_ha=extraction_n,
        extraction_p_kg_ha=extraction_p,
        extraction_s_kg_ha=extraction_s,
        deficit_n_kg_ha=deficit_n,
        deficit_p_kg_ha=deficit_p,
        deficit_s_kg_ha=deficit_s,
        recommendation=recommendation,
    )