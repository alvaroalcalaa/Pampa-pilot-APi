from __future__ import annotations

from fastapi import APIRouter

from app.routes.agronomist import router as agronomist_router
from app.routes.climate import router as climate_router
from app.routes.dashboard import router as dashboard_router
from app.routes.dtc import router as dtc_router
from app.routes.finance import router as finance_router
from app.routes.lots import router as lots_router
from app.routes.maintenance import router as maintenance_router
from app.routes.ops import router as ops_router
from app.routes.orchestrator import router as orchestrator_router
from app.routes.prescription import router as prescription_router
from app.routes.rag import router as rag_router
from app.routes.seeds import router as seeds_router
from app.routes.satellite import router as satellite_router
from app.routes.soil import router as soil_router
from app.routes.sustainability import router as sustainability_router
from app.routes.telemetry import router as telemetry_router
from app.routes.vision import router as vision_router
from app.routes.yield_route import router as yield_router

router = APIRouter()


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "service": "pampa-pilot-api"}


router.include_router(dashboard_router)
router.include_router(lots_router)
router.include_router(seeds_router)
router.include_router(dtc_router)
router.include_router(finance_router)
router.include_router(orchestrator_router)
router.include_router(agronomist_router)

router.include_router(vision_router)
router.include_router(prescription_router)
router.include_router(rag_router)
router.include_router(satellite_router)
router.include_router(climate_router)
router.include_router(soil_router)
router.include_router(yield_router)
router.include_router(ops_router)
router.include_router(telemetry_router)
router.include_router(sustainability_router)
router.include_router(maintenance_router)