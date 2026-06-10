from fastapi import APIRouter

from app.schemas import TelemetryAnalyzeRequest, TelemetryAnalyzeResponse
from app.services.telemetry_service import analyze_telemetry

router = APIRouter(prefix="/telemetry", tags=["telemetry"])


@router.post("/analyze", response_model=TelemetryAnalyzeResponse)
def analyze(req: TelemetryAnalyzeRequest):
    return analyze_telemetry(req)