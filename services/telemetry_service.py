from __future__ import annotations

from app.schemas import TelemetryAnalyzeRequest, TelemetryAnalyzeResponse


def analyze_telemetry(req: TelemetryAnalyzeRequest) -> TelemetryAnalyzeResponse:
    alerts: list[str] = []

    idle = req.engine_on and req.speed_kmh == 0 and req.fuel_l_h > 0
    overspeed = req.speed_kmh > 8.0

    if idle:
        alerts.append("Ralentí detectado: motor encendido con velocidad cero y consumo activo.")
    if overspeed:
        alerts.append("Velocidad de trabajo excesiva para siembra / aplicación.")

    if not alerts:
        alerts.append("Telemetría normal.")

    return TelemetryAnalyzeResponse(
        machine_id=req.machine_id,
        idle_detected=idle,
        overspeed_detected=overspeed,
        alerts=alerts,
        note="Reglas descriptivas simples; luego puede escalar a anomalías estadísticas.",
    )