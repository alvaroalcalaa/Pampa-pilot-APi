from fastapi import APIRouter

from app.schemas import CarbonRequest, CarbonResponse
from app.services.sustainability_service import calculate_carbon

router = APIRouter(prefix="/sustainability", tags=["sustainability"])


@router.post("/carbon", response_model=CarbonResponse)
def carbon(req: CarbonRequest):
    return calculate_carbon(req)