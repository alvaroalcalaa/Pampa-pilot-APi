from __future__ import annotations

from typing import Any

from app.data.mock_data import SEEDS_RAW
from app.schemas import SeedCatalogResponse, SeedItem


def _build_seed(raw: dict[str, Any]) -> SeedItem:
    return SeedItem(
        marca=raw["marca"],
        cultivo=raw["cultivo"],
        variedad=raw["variedad"],
        ciclo=raw["ciclo"],
        score_ia=raw["score_ia"],
        badge=raw.get("badge"),
        resistencia=list(raw.get("resistencia", [])),
    )


def list_seeds() -> SeedCatalogResponse:
    items = sorted([_build_seed(raw) for raw in SEEDS_RAW], key=lambda seed: seed.score_ia, reverse=True)
    return SeedCatalogResponse(items=items)
