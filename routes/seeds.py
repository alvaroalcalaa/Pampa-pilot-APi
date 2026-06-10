from __future__ import annotations

from fastapi import APIRouter

from app.schemas import SeedCatalogResponse
from app.services.seeds_service import list_seeds

router = APIRouter(tags=["seeds"])


@router.get("/advisor/semillas", response_model=SeedCatalogResponse)
def get_semillas() -> SeedCatalogResponse:
    return list_seeds()
