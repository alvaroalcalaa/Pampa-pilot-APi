from fastapi import APIRouter

from app.schemas import (
    GDDRequest,
    GDDResponse,
    SowingWindowRequest,
    SowingWindowResponse,
    WaterBalanceRequest,
    WaterBalanceResponse,
)
from app.services.climate_service import (
    calculate_gdd,
    calculate_sowing_window,
    calculate_water_balance,
)

router = APIRouter(prefix="/climate", tags=["climate"])


@router.post("/gdd", response_model=GDDResponse)
def gdd(req: GDDRequest):
    return calculate_gdd(req)


@router.post("/water-balance", response_model=WaterBalanceResponse)
def water_balance(req: WaterBalanceRequest):
    return calculate_water_balance(req)


@router.post("/sowing-window", response_model=SowingWindowResponse)
def sowing_window(req: SowingWindowRequest):
    return calculate_sowing_window(req)