from fastapi import APIRouter

from app.schemas import CapacityRequest, CapacityResponse, OverlapRequest, OverlapResponse
from app.services.ops_service import calculate_capacity, calculate_overlap

router = APIRouter(prefix="/ops", tags=["ops"])


@router.post("/capacity", response_model=CapacityResponse)
def capacity(req: CapacityRequest):
    return calculate_capacity(req)


@router.post("/overlap", response_model=OverlapResponse)
def overlap(req: OverlapRequest):
    return calculate_overlap(req)