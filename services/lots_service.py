from __future__ import annotations

from typing import Any

from app.data.mock_data import LOTS_RAW
from app.schemas import InsightBundle, LotFeature, LotGeometryPoint, LotSummary
from app.repositories.lots_repository import get_all_lots



def _build_feature(raw: dict[str, Any]) -> LotFeature:
    return LotFeature(
        id=raw["id"],
        nombre=raw["nombre"],
        cultivo=raw["cultivo"],
        hectareas=raw["hectareas"],
        rinde=raw["rinde"],
        ndvi=raw["ndvi"],
        humedad=raw["humedad"],
        geometry=[LotGeometryPoint(**point) for point in raw["geometry"]],
        insights={key: InsightBundle(**value) for key, value in raw["insights"].items()},
        recomendacion=raw["recomendacion"],
        historial=list(raw["historial"]),
    )


def _build_summary(raw: dict[str, Any]) -> LotSummary:
    return LotSummary(
        id=raw["id"],
        nombre=raw["nombre"],
        cultivo=raw["cultivo"],
        hectareas=raw["hectareas"],
        rinde=raw["rinde"],
        ndvi=raw["ndvi"],
        humedad=raw["humedad"],
    )


def list_lots() -> list[LotFeature]:
    return sorted([_build_feature(raw) for raw in LOTS_RAW], key=lambda lot: lot.nombre)


def list_lot_summaries() -> list[LotSummary]:
    return sorted(
        [_build_summary(raw) for raw in LOTS_RAW],
        key=lambda lot: (lot.ndvi, lot.humedad),
        reverse=True,
    )


def get_lot_by_id(lot_id: str) -> LotFeature | None:
    normalized = lot_id.strip().lower()
    for raw in LOTS_RAW:
        if raw["id"].lower() == normalized:
            return _build_feature(raw)
    return None

def list_lots():
    lots = get_all_lots()

    return [
        {
            "id": l["id"],
            "name": l["name"],
            "crop": l["crop"],
            "area": l["area"],
            "coordinates": [l["lat"], l["lon"]],
        }
        for l in lots
    ]