from __future__ import annotations

from fastapi import APIRouter

from app.schemas import DtcDiagnosisRequest, DtcDiagnosisResponse
from app.services.dtc_service import diagnose_dtc

router = APIRouter(prefix="/dtc", tags=["dtc"])


@router.post("/diagnose", response_model=DtcDiagnosisResponse)
def dtc_diagnose(payload: DtcDiagnosisRequest) -> DtcDiagnosisResponse:
    return diagnose_dtc(payload)
