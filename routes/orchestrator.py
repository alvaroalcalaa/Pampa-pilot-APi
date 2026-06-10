from __future__ import annotations

from fastapi import APIRouter

from app.schemas import OrchestratorAnalyzeRequest, OrchestratorAnalyzeResponse
from app.services.orchestrator_service import analyze_orchestrator

router = APIRouter(prefix="/orchestrator", tags=["orchestrator"])


@router.post("/analyze", response_model=OrchestratorAnalyzeResponse)
def orchestrator_analyze(payload: OrchestratorAnalyzeRequest) -> OrchestratorAnalyzeResponse:
    return analyze_orchestrator(payload)
