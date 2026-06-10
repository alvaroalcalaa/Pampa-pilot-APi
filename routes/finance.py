from __future__ import annotations

from fastapi import APIRouter

from app.schemas import FinanceSimulationRequest, FinanceSimulationResponse
from app.services.finance_service import simulate_finance

router = APIRouter(prefix="/finance", tags=["finance"])


@router.post("/simulate", response_model=FinanceSimulationResponse)
def finance_simulate(payload: FinanceSimulationRequest) -> FinanceSimulationResponse:
    return simulate_finance(payload)
