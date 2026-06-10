from fastapi import APIRouter

from app.schemas import MaintenanceStatusRequest, MaintenanceStatusResponse
from app.services.maintenance_service import service_status

router = APIRouter(prefix="/maintenance", tags=["maintenance"])


@router.post("/status", response_model=MaintenanceStatusResponse)
def status(req: MaintenanceStatusRequest):
    return service_status(req)