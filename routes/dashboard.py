from __future__ import annotations

from fastapi import APIRouter

from app.schemas import DashboardOverviewResponse
from app.services.dashboard_service import build_dashboard_overview

router = APIRouter(tags=["dashboard"])


@router.get("/dashboard/overview", response_model=DashboardOverviewResponse)
def dashboard_overview() -> DashboardOverviewResponse:
    return build_dashboard_overview()
