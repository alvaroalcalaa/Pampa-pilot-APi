from fastapi import APIRouter

from app.schemas import SatelliteNdviRequest, SatelliteNdviResponse
from app.services.satellite_service import analyze_ndvi

router = APIRouter(prefix="/satellite", tags=["satellite"])


@router.post("/ndvi/analyze", response_model=SatelliteNdviResponse)
def analyze(req: SatelliteNdviRequest):
    return analyze_ndvi(req)