from __future__ import annotations

from app.schemas import MaintenanceStatusRequest, MaintenanceStatusResponse


def service_status(req: MaintenanceStatusRequest) -> MaintenanceStatusResponse:
    remaining = req.service_interval_hours - (req.current_hours - req.last_service_hours)

    if remaining <= 0:
        severity = "critical"
        message = "Service vencido."
    elif remaining <= 20:
        severity = "high"
        message = "Service próximo a vencer."
    elif remaining <= 50:
        severity = "medium"
        message = "Mantener monitoreo de mantenimiento."
    else:
        severity = "low"
        message = "Semáforo verde."

    return MaintenanceStatusResponse(
        machine_id=req.machine_id,
        remaining_hours=round(max(0.0, remaining), 1),
        severity=severity,
        message=message,
    )