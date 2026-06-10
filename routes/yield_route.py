from fastapi import APIRouter

from app.schemas import DryDownRequest, DryDownResponse, YieldProjectionRequest, YieldProjectionResponse
from app.services.yield_service import estimate_drydown, project_yield

router = APIRouter(prefix="/yield", tags=["yield"])


@router.post("/projection", response_model=YieldProjectionResponse)
def projection(req: YieldProjectionRequest):
    return project_yield(req)


@router.post("/drydown", response_model=DryDownResponse)
def drydown(req: DryDownRequest):
    return estimate_drydown(req)