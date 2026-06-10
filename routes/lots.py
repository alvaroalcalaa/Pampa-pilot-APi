from __future__ import annotations

from fastapi import APIRouter

from app.schemas import LotFeature
from app.services.lots_service import list_lots

router = APIRouter(tags=["lots"])


@router.get("/mapa/lotes", response_model=list[LotFeature])
def get_lotes() -> list[LotFeature]:
    return list_lots()
