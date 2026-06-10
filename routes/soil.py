from fastapi import APIRouter

from app.schemas import (
    NutrientBalanceRequest,
    NutrientBalanceResponse,
    SoilProductivityRequest,
    SoilProductivityResponse,
)
from app.services.soil_service import available_months, calculate_nutrient_balance, calculate_productivity_index

router = APIRouter(prefix="/soil", tags=["soil"])


@router.post("/productivity-index", response_model=SoilProductivityResponse)
def productivity_index(req: SoilProductivityRequest):
    return calculate_productivity_index(req)


@router.post("/nutrients/balance", response_model=NutrientBalanceResponse)
def nutrients_balance(req: NutrientBalanceRequest):
    return calculate_nutrient_balance(req)


@router.get("/productivity/months")
def productivity_months():
    return available_months()

@router.post("/productivity-index", response_model=SoilProductivityResponse)
def productivity_index(req: SoilProductivityRequest):
   return calculate_productivity_index(req)


@router.post("/nutrients/balance", response_model=NutrientBalanceResponse)
def nutrients_balance(req: NutrientBalanceRequest):
   return calculate_nutrient_balance(req)


@router.get("/productivity/months")
def productivity_months():
   return available_months()
