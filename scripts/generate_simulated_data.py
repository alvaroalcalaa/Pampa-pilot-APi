from __future__ import annotations

import argparse
import random
from datetime import date, datetime, timedelta
from pathlib import Path
from statistics import mean
from typing import Any

SOIL_SERIES_RAW = [
    {"nombre_serie": "Serie Pergamino", "indice_productividad": 95.0},
    {"nombre_serie": "Serie Rojas", "indice_productividad": 92.0},
    {"nombre_serie": "Serie Junín", "indice_productividad": 90.0},
    {"nombre_serie": "Serie Venado Tuerto", "indice_productividad": 93.0},
    {"nombre_serie": "Serie Balcarce", "indice_productividad": 88.0},
    {"nombre_serie": "Serie Tandil", "indice_productividad": 85.0},
    {"nombre_serie": "Serie Azul", "indice_productividad": 87.0},
]


def iso(d: date) -> str:
    return d.isoformat()


def clamp(value: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, value))


def rnd(rng: random.Random, a: float, b: float, ndigits: int = 2) -> float:
    return round(rng.uniform(a, b), ndigits)


def make_geometry(rng: random.Random, lat: float, lng: float, spread: float = 0.03) -> list[dict[str, float]]:
    return [
        {
            "lat": round(lat + rng.uniform(-spread, spread), 5),
            "lng": round(lng + rng.uniform(-spread, spread), 5),
        }
        for _ in range(4)
    ]


def build_dtc_kb() -> list[dict[str, Any]]:
    return [
        {
            "code": "000107.00",
            "module": "hidráulica",
            "severity": "high",
            "confidence": 0.91,
            "diagnosis": "Posible caída de presión hidráulica en el circuito principal.",
            "keywords": ["hidraul", "presion", "pressure", "aceite", "bomba"],
            "likely_causes": [
                "Nivel de aceite por debajo de rango",
                "Filtro hidráulico obstruido",
                "Bomba con desgaste o cavitación",
            ],
            "immediate_actions": [
                "Detener la operación si la presión cae fuera de especificación",
                "Verificar nivel y temperatura de aceite",
                "Inspeccionar filtros y conexiones",
            ],
            "corrective_actions": [
                "Cambiar filtro hidráulico",
                "Revisar bomba, mangueras y válvulas",
                "Ejecutar test de presión con manómetro",
            ],
            "stop_conditions": [
                "Presión por debajo del umbral del fabricante",
                "Temperatura de aceite fuera de rango",
            ],
            "notes": "Código de falla asociado a pérdidas de presión o flujo insuficiente.",
            "source_refs": ["Manual de servicio", "Base técnica interna"],
        },
        {
            "code": "020334.01",
            "module": "motor",
            "severity": "medium",
            "confidence": 0.84,
            "diagnosis": "Temperatura de motor elevada o condición de sobrecarga térmica.",
            "keywords": ["motor", "temperatura", "overheat", "refrigeracion", "radiador"],
            "likely_causes": [
                "Filtro de aire sucio",
                "Radiador con obstrucción",
                "Nivel de fluidos bajo",
            ],
            "immediate_actions": [
                "Reducir carga y monitorear temperatura",
                "Revisar sistema de refrigeración",
            ],
            "corrective_actions": [
                "Limpiar radiador",
                "Reemplazar filtros",
                "Validar sensores de temperatura",
            ],
            "stop_conditions": ["Temperatura sostenida sobre el límite seguro"],
            "notes": "Requiere inspección preventiva antes de continuar la labor.",
            "source_refs": ["Manual de servicio", "Base técnica interna"],
        },
        {
            "code": "030501.02",
            "module": "eléctrico",
            "severity": "medium",
            "confidence": 0.79,
            "diagnosis": "Posible falla eléctrica o de señal en sensores críticos.",
            "keywords": ["electr", "sensor", "ecu", "can", "cable", "voltaje"],
            "likely_causes": [
                "Sensor intermitente",
                "Falla de cableado",
                "Bajo voltaje de batería",
            ],
            "immediate_actions": [
                "Registrar el código y reiniciar si el procedimiento lo permite",
                "Medir voltaje y continuidad",
            ],
            "corrective_actions": [
                "Revisar arnés y conectores",
                "Calibrar o reemplazar sensor",
            ],
            "stop_conditions": ["Falla recurrente durante la operación"],
            "notes": "La cadena de señal puede estar interrumpida o degradada.",
            "source_refs": ["Manual de servicio", "Base técnica interna"],
        },
        {
            "code": "040225.00",
            "module": "cosecha",
            "severity": "high",
            "confidence": 0.87,
            "diagnosis": "Obstrucción o bloqueo en sistema de alimentación/corte.",
            "keywords": ["atasco", "bloqueo", "corte", "alimentacion", "hedera"],
            "likely_causes": [
                "Material acumulado en el sistema",
                "Desgaste de componentes de alimentación",
                "Ajuste incorrecto del cabezal",
            ],
            "immediate_actions": [
                "Detener la labor y despejar el circuito",
                "Inspeccionar cabezal y cadenas de arrastre",
            ],
            "corrective_actions": [
                "Limpiar y lubricar componentes",
                "Ajustar alturas y tolerancias",
                "Verificar alineación",
            ],
            "stop_conditions": ["Repetición del bloqueo tras limpieza"],
            "notes": "La condición puede comprometer productividad y seguridad.",
            "source_refs": ["Manual de servicio", "Base técnica interna"],
        },
    ]


def build_soil_series() -> list[dict[str, Any]]:
    return [
        {"id": 1, "nombre_serie": "Pergamino", "clase_capacidad": "I", "indice_productividad": 95.0, "coeficiente_ajuste": 1.00, "textura": "franca", "agua_util_mm": 155, "n_base_ppm": 24},
        {"id": 2, "nombre_serie": "Marcos Juárez", "clase_capacidad": "II", "indice_productividad": 89.0, "coeficiente_ajuste": 0.94, "textura": "franco-limosa", "agua_util_mm": 142, "n_base_ppm": 20},
        {"id": 3, "nombre_serie": "Rafaela", "clase_capacidad": "II", "indice_productividad": 86.0, "coeficiente_ajuste": 0.91, "textura": "franca", "agua_util_mm": 138, "n_base_ppm": 18},
        {"id": 4, "nombre_serie": "9 de Julio", "clase_capacidad": "III", "indice_productividad": 76.0, "coeficiente_ajuste": 0.82, "textura": "franco-arenosa", "agua_util_mm": 118, "n_base_ppm": 14},
        {"id": 5, "nombre_serie": "Tres Arroyos", "clase_capacidad": "IV", "indice_productividad": 68.0, "coeficiente_ajuste": 0.74, "textura": "arenosa", "agua_util_mm": 98, "n_base_ppm": 11},
        {"id": 6, "nombre_serie": "Villa Mercedes", "clase_capacidad": "III", "indice_productividad": 73.0, "coeficiente_ajuste": 0.79, "textura": "franco-arenosa", "agua_util_mm": 112, "n_base_ppm": 15},
    ]


def build_nutrient_table() -> list[dict[str, Any]]:
    return [
        {"crop": "soja", "n_kg_ton": 70, "p_kg_ton": 8, "s_kg_ton": 5, "k_kg_ton": 25},
        {"crop": "maiz", "n_kg_ton": 35, "p_kg_ton": 8, "s_kg_ton": 4, "k_kg_ton": 22},
        {"crop": "trigo", "n_kg_ton": 28, "p_kg_ton": 5, "s_kg_ton": 3, "k_kg_ton": 18},
        {"crop": "girasol", "n_kg_ton": 45, "p_kg_ton": 10, "s_kg_ton": 6, "k_kg_ton": 30},
        {"crop": "algodon", "n_kg_ton": 32, "p_kg_ton": 7, "s_kg_ton": 4, "k_kg_ton": 20},
        {"crop": "other", "n_kg_ton": 30, "p_kg_ton": 6, "s_kg_ton": 4, "k_kg_ton": 20},
    ]


def build_seeds() -> list[dict[str, Any]]:
    return [
        {"marca": "Don Mario", "cultivo": "Soja", "variedad": "DM 40R16", "ciclo": "Corto", "score_ia": 94, "badge": "Top match", "resistencia": ["Roya", "Cancro del tallo", "Buena performance en secano"]},
        {"marca": "Don Mario", "cultivo": "Soja", "variedad": "DM 46R18", "ciclo": "Intermedio", "score_ia": 90, "badge": "Estable", "resistencia": ["Roya", "Vuelco", "Tolerancia a estrés"]},
        {"marca": "NK", "cultivo": "Maíz", "variedad": "NK 835 VIPTERA", "ciclo": "Intermedio", "score_ia": 89, "badge": "Alta sanidad", "resistencia": ["Tolerancia a roya", "Buen stand inicial"]},
        {"marca": "Pioneer", "cultivo": "Maíz", "variedad": "P2089VYHR", "ciclo": "Largo", "score_ia": 86, "badge": "Alto potencial", "resistencia": ["Estrés hídrico moderado", "Adaptación a siembra temprana"]},
        {"marca": "Bayer", "cultivo": "Trigo", "variedad": "Baguette 620", "ciclo": "Intermedio", "score_ia": 87, "badge": "Buen balance", "resistencia": ["Royas", "Tizón", "Estabilidad"]},
        {"marca": "Syngenta", "cultivo": "Girasol", "variedad": "Syn3970", "ciclo": "Corto", "score_ia": 84, "badge": "Secano", "resistencia": ["Phomopsis", "Vuelco", "Buen comportamiento en ambientes restrictivos"]},
        {"marca": "GDM", "cultivo": "Algodón", "variedad": "GUAZU 410", "ciclo": "Intermedio", "score_ia": 81, "badge": "Tolerante", "resistencia": ["Estrés térmico", "Sanidad foliar"]},
        {"marca": "ACA", "cultivo": "Trigo", "variedad": "ACA 360", "ciclo": "Corto", "score_ia": 79, "badge": None, "resistencia": ["Royas", "Buena adaptación regional"]},
    ]


def build_lots(rng: random.Random) -> list[dict[str, Any]]:
    base = [
        ("lot-ombu", "El Ombú", "soja", -34.72, -61.45, 182.5, 41.2, 0.71, 57.0, "Pergamino", 2024, 2025),
        ("lot-linda", "La Linda", "maiz", -33.95, -60.90, 245.0, 89.5, 0.82, 63.0, "Marcos Juárez", 2024, 2025),
        ("lot-robles", "Los Robles", "trigo", -36.10, -62.12, 133.0, 32.8, 0.46, 34.5, "9 de Julio", 2024, 2025),
        ("lot-pajonal", "El Pajonal", "girasol", -35.25, -61.88, 98.0, 24.4, 0.61, 49.0, "Rafaela", 2024, 2025),
        ("lot-campo-sur", "Campo Sur", "soja", -34.95, -60.72, 205.0, 39.1, 0.68, 54.0, "Pergamino", 2023, 2024),
        ("lot-la-estela", "La Estela", "maiz", -33.78, -61.20, 278.0, 92.2, 0.85, 66.0, "Villa Mercedes", 2024, 2025),
    ]

    lots: list[dict[str, Any]] = []
    for lot_id, name, crop, lat, lng, area, yield_q, ndvi, humidity, soil_series, c1, c2 in base:
        geom = make_geometry(rng, lat, lng, spread=0.05 if crop != "maiz" else 0.04)
        ndvi_val = round(clamp(ndvi + rng.uniform(-0.03, 0.03), 0.18, 0.93), 2)
        humidity_val = round(clamp(humidity + rng.uniform(-4, 4), 18, 88), 1)
        yield_1 = round(yield_q * rng.uniform(0.94, 1.04), 1)
        yield_2 = round(yield_q * rng.uniform(0.98, 1.08), 1)

        insights = {
            "rinde": {
                "titulo": "Productividad media con variabilidad moderada" if ndvi_val < 0.75 else "Lote de alto potencial",
                "detalle": "El lote muestra zonas homogéneas con algunos ambientes que requieren manejo diferenciado." if ndvi_val < 0.75 else "La curva productiva es muy estable y con muy buena respuesta al manejo.",
                "recomendacion": "Aplicar manejo por ambientes y priorizar nutrición balanceada." if ndvi_val < 0.75 else "Maximizar eficiencia de insumos y logística.",
            },
            "ndvi": {
                "titulo": "Vigor vegetativo sano" if ndvi_val >= 0.68 else "Estrés vegetativo moderado" if ndvi_val >= 0.5 else "Estrés vegetativo visible",
                "detalle": "NDVI consistente con cobertura uniforme." if ndvi_val >= 0.68 else "El verde satelital cayó por debajo del ideal, conviene revisar limitantes.",
                "recomendacion": "Sostener monitoreo satelital semanal." if ndvi_val >= 0.68 else "Activar inspección a campo y revisión de estrés hídrico.",
            },
            "humedad": {
                "titulo": "Humedad disponible estable" if humidity_val >= 50 else "Humedad ajustada",
                "detalle": "Perfil con humedad suficiente para sostener desarrollo." if humidity_val >= 50 else "La ventana de manejo es sensible a déficits.",
                "recomendacion": "Evitar intervenciones que expongan el suelo." if humidity_val >= 50 else "Evitar labores que incrementen estrés hídrico.",
            },
        }

        lots.append(
            {
                "id": lot_id,
                "nombre": name,
                "cultivo": crop,
                "hectareas": area,
                "rinde": yield_1,
                "ndvi": ndvi_val,
                "humedad": humidity_val,
                "geometry": geom,
                "insights": insights,
                "recomendacion": "Mantener monitoreo y preparar corrección nutricional liviana." if ndvi_val >= 0.65 else "Priorizar diagnóstico técnico antes de invertir insumos.",
                "historial": [f"Campaña {c1}/25: {yield_1} qq/ha", f"Campaña {c2}/26: {yield_2} qq/ha"],
                "soil_series": soil_series,
            }
        )
    return lots


def build_weather(rng: random.Random, lots: list[dict[str, Any]], days: int = 90) -> list[dict[str, Any]]:
    start = date.today() - timedelta(days=days - 1)
    rows: list[dict[str, Any]] = []
    for i in range(days):
        d = start + timedelta(days=i)
        season_wave = 8 * (1 + (i % 30) / 30.0)
        for lot in lots[:4]:
            base_tmax = 23 if lot["cultivo"] == "soja" else 26 if lot["cultivo"] == "maiz" else 19
            base_tmin = 12 if lot["cultivo"] != "trigo" else 8
            tmax = round(base_tmax + season_wave + rng.uniform(-3.0, 3.5), 1)
            tmin = round(base_tmin + season_wave * 0.35 + rng.uniform(-2.5, 2.5), 1)
            rainfall = round(max(0.0, rng.gauss(3.2, 4.0)), 1)
            etc = round(max(1.2, rng.uniform(2.0, 7.0)), 1)
            humidity = round(clamp(60 + rng.uniform(-18, 14), 22, 98), 1)
            wind = round(clamp(12 + rng.uniform(-7, 9), 1.0, 35), 1)
            soil_moisture = round(clamp(48 + rainfall - etc * 1.1 + rng.uniform(-7, 7), 8, 100), 1)
            rows.append(
                {
                    "date": iso(d),
                    "lot_id": lot["id"],
                    "location": lot["nombre"],
                    "crop": lot["cultivo"],
                    "tmax": tmax,
                    "tmin": tmin,
                    "rainfall_mm": rainfall,
                    "etc_mm": etc,
                    "humidity_pct": humidity,
                    "wind_kmh": wind,
                    "soil_moisture_pct": soil_moisture,
                }
            )
    return rows


def build_market_quotes() -> list[dict[str, Any]]:
    return [
        {"producto": "Soja Mayo", "precio": "USD 342", "unidad": "/tn", "delta": "+1.8%"},
        {"producto": "Maíz Julio", "precio": "USD 198", "unidad": "/tn", "delta": "-0.7%"},
        {"producto": "Trigo Dic", "precio": "USD 221", "unidad": "/tn", "delta": "+0.4%"},
        {"producto": "Girasol Disponible", "precio": "USD 385", "unidad": "/tn", "delta": "+0.9%"},
    ]


def build_finance_benchmarks() -> list[dict[str, Any]]:
    return [
        {"crop": "soja", "price_usd_ton": 342, "cost_usd_ha": 385, "region": "Zona Núcleo"},
        {"crop": "maiz", "price_usd_ton": 198, "cost_usd_ha": 720, "region": "Zona Núcleo"},
        {"crop": "trigo", "price_usd_ton": 221, "cost_usd_ha": 410, "region": "Zona Núcleo"},
        {"crop": "girasol", "price_usd_ton": 385, "cost_usd_ha": 360, "region": "Zona Núcleo"},
    ]


def build_machines(rng: random.Random) -> list[dict[str, Any]]:
    return [
        {
            "machine_id": "JD-S780-01",
            "name": "John Deere S780",
            "type": "cosechadora",
            "last_service_hours": 1240,
            "current_hours": 1292,
            "service_interval_hours": 250,
            "current_fuel_rate_l_h": 22.5,
            "status": "yellow",
        },
        {
            "machine_id": "JD-6200-TR-02",
            "name": "John Deere 6200",
            "type": "tractor",
            "last_service_hours": 980,
            "current_hours": 1238,
            "service_interval_hours": 250,
            "current_fuel_rate_l_h": 16.2,
            "status": "red",
        },
        {
            "machine_id": "PLA-SET-03",
            "name": "Pla Sembradora 9000",
            "type": "sembradora",
            "last_service_hours": 402,
            "current_hours": 448,
            "service_interval_hours": 200,
            "current_fuel_rate_l_h": 11.1,
            "status": "green",
        },
        {
            "machine_id": "JCB-LOADER-04",
            "name": "JCB 531-70",
            "type": "manipulador",
            "last_service_hours": 610,
            "current_hours": 679,
            "service_interval_hours": 250,
            "current_fuel_rate_l_h": 9.8,
            "status": "green",
        },
    ]


def build_telemetry(rng: random.Random, machines: list[dict[str, Any]], lots: list[dict[str, Any]], points: int = 120) -> list[dict[str, Any]]:
    start = datetime.now() - timedelta(hours=points - 1)
    rows: list[dict[str, Any]] = []
    for i in range(points):
        machine = rng.choice(machines)
        lot = rng.choice(lots)
        engine_on = rng.random() > 0.06
        speed = round(max(0.0, rng.gauss(7.1 if machine["type"] in {"sembradora", "tractor"} else 4.2, 2.3)), 1)
        fuel = round(max(0.0, rng.gauss(machine["current_fuel_rate_l_h"], 3.0)), 1)
        area = round(max(0.0, speed * rng.uniform(0.45, 0.95)), 2)
        overlap = round(clamp(rng.gauss(2.8, 2.0), 0.0, 13.0), 1)
        rows.append(
            {
                "timestamp": (start + timedelta(hours=i)).isoformat(timespec="seconds"),
                "machine_id": machine["machine_id"],
                "lot_id": lot["id"],
                "speed_kmh": speed,
                "fuel_l_h": fuel,
                "engine_on": engine_on,
                "area_covered_ha": area,
                "overlap_pct": overlap,
                "idle_detected": bool(engine_on and speed == 0 and fuel > 0),
                "overspeed_detected": bool(speed > 8.0),
                "event": "idle" if engine_on and speed == 0 and fuel > 0 else "overspeed" if speed > 8.0 else "normal",
            }
        )
    return rows


def build_yield_history(rng: random.Random, lots: list[dict[str, Any]]) -> list[dict[str, Any]]:
    campaigns = ["2022/23", "2023/24", "2024/25", "2025/26"]
    rows: list[dict[str, Any]] = []
    for lot in lots:
        base = lot["rinde"]
        for camp in campaigns:
            climate_factor = rng.uniform(0.86, 1.08)
            soil_factor = rng.uniform(0.92, 1.04)
            yield_tn = round(base / 10.0 * climate_factor * soil_factor, 2)
            potential_tn = round(yield_tn / rng.uniform(0.7, 0.95), 2)
            rows.append(
                {
                    "lot_id": lot["id"],
                    "crop": lot["cultivo"],
                    "campaign": camp,
                    "historical_yield_tn_ha": yield_tn,
                    "potential_yield_tn_ha": potential_tn,
                    "soil_productivity_index": next((s["indice_productividad"] for s in SOIL_SERIES_RAW if s["nombre_serie"] == lot["soil_series"]), 85.0),
                    "weather_factor": round(climate_factor, 2),
                }
            )
    return rows


def build_rag_corpus() -> list[dict[str, Any]]:
    return [
        {
            "id": "rag-001",
            "topic": "malezas",
            "crop": "maiz",
            "title": "Oruga militar en maíz tardío",
            "excerpt": "Antes de aplicar, validar umbral de daño, estadio del cultivo y presencia real en planta.",
            "source_refs": ["INTA", "Aapresid"],
            "keywords": ["oruga militar", "maiz", "umbral", "daño"],
        },
        {
            "id": "rag-002",
            "topic": "sanidad vegetal",
            "crop": "soja",
            "title": "Manchas foliares en soja",
            "excerpt": "Confirmar si se trata de Septoria, Mancha Marrón o Roya y cruzar con clima húmedo reciente.",
            "source_refs": ["INTA", "manual sanitario"],
            "keywords": ["septoria", "mancha marron", "roya", "soja"],
        },
        {
            "id": "rag-003",
            "topic": "nutricion",
            "crop": "maiz",
            "title": "Reposición de nitrógeno",
            "excerpt": "La dosis depende de objetivo de rendimiento, extracción esperada y aporte del suelo.",
            "source_refs": ["guia tecnica", "tabla de extracción"],
            "keywords": ["nitrógeno", "maiz", "fertilización"],
        },
        {
            "id": "rag-004",
            "topic": "siembra",
            "crop": "girasol",
            "title": "Ventana óptima de siembra",
            "excerpt": "La ventana se abre cuando el perfil mantiene humedad y la temperatura acompaña el arranque.",
            "source_refs": ["agronomía regional"],
            "keywords": ["siembra", "humedad", "girasol"],
        },
        {
            "id": "rag-005",
            "topic": "cosecha",
            "crop": "trigo",
            "title": "Dry-down y cosecha comercial",
            "excerpt": "Evitar cosecha húmeda para no pagar secado y penalidades comerciales.",
            "source_refs": ["manual poscosecha"],
            "keywords": ["dry-down", "humedad", "cosecha"],
        },
        {
            "id": "rag-006",
            "topic": "mantenimiento",
            "crop": "other",
            "title": "Service preventivo de maquinaria",
            "excerpt": "El horómetro define la ventana del service y reduce paradas imprevistas.",
            "source_refs": ["manual taller"],
            "keywords": ["service", "horómetro", "mantenimiento"],
        },
        {
            "id": "rag-007",
            "topic": "prescripcion",
            "crop": "soja",
            "title": "Siembra variable por ambiente",
            "excerpt": "Bajar densidad en ambientes restrictivos y subir donde el potencial acompaña.",
            "source_refs": ["manejo por ambientes"],
            "keywords": ["prescripción", "densidad", "ambiente"],
        },
        {
            "id": "rag-008",
            "topic": "carbono",
            "crop": "other",
            "title": "Huella de carbono operativa",
            "excerpt": "Cada litro de gasoil puede traducirse a kg de CO2 por hectárea para reportes de sustentabilidad.",
            "source_refs": ["sustentabilidad"],
            "keywords": ["carbono", "gasoil", "co2"],
        },
    ]


def build_vision_cases() -> list[dict[str, Any]]:
    return [
        {"sample_filename": "hoja_soja_01.jpg", "crop": "soja", "symptom_hint": "manchas marrones", "expected_disease": "Septoria", "confidence": 0.91, "severity": "high", "recommended_action": "fungicida preventivo", "fungicide": "triazol + estrobilurina"},
        {"sample_filename": "hoja_soja_02.png", "crop": "soja", "symptom_hint": "punteado y halo", "expected_disease": "Roya", "confidence": 0.88, "severity": "medium", "recommended_action": "monitoreo y aplicación temprana", "fungicide": "triazol"},
        {"sample_filename": "hoja_maiz_01.jpg", "crop": "maiz", "symptom_hint": "necrosis en borde", "expected_disease": "Estrés foliar", "confidence": 0.69, "severity": "low", "recommended_action": "revisar nutrición y humedad", "fungicide": None},
        {"sample_filename": "hoja_trigo_01.png", "crop": "trigo", "symptom_hint": "lesiones alargadas", "expected_disease": "Mancha foliar", "confidence": 0.84, "severity": "medium", "recommended_action": "confirmar diagnóstico en campo", "fungicide": "triazol"},
    ]


def build_satellite_series(rng: random.Random, lots: list[dict[str, Any]]) -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []
    start = date.today() - timedelta(days=120)
    for lot in lots[:4]:
        base = lot["ndvi"]
        for i in range(0, 120, 7):
            current = start + timedelta(days=i)
            trend = 0.02 * (i / 120.0)
            ndvi = round(clamp(base + trend + rng.uniform(-0.05, 0.05), 0.15, 0.92), 2)
            rows.append(
                {
                    "lot_id": lot["id"],
                    "date": iso(current),
                    "ndvi": ndvi,
                    "trend": "up" if ndvi > base + 0.03 else "down" if ndvi < base - 0.03 else "stable",
                    "alert": "Caída de vigor detectada" if ndvi < 0.4 else "Seguimiento preventivo" if ndvi < 0.65 else "Sin alerta",
                }
            )
    return rows


def build_dashboard_snapshot(lots: list[dict[str, Any]], weather: list[dict[str, Any]]) -> dict[str, Any]:
    avg_ndvi = round(mean(l["ndvi"] for l in lots), 2)
    avg_yield = round(mean(l["rinde"] for l in lots), 1)
    alerts = sum(1 for l in lots if l["ndvi"] < 0.5 or l["humedad"] < 40)
    recent_weather = weather[-4:]

    return {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "kpis": [
            {"label": "Hectáreas monitoreadas", "value": f"{round(sum(l['hectareas'] for l in lots), 1)}", "unit": "ha", "delta": "+4.2%", "positive": True},
            {"label": "Lotes activos", "value": str(len(lots)), "unit": "", "delta": "+2", "positive": True},
            {"label": "NDVI promedio", "value": f"{avg_ndvi:.2f}", "unit": "", "delta": "+0.03", "positive": True},
            {"label": "Rinde medio", "value": f"{avg_yield:.1f}", "unit": "qq/ha", "delta": "+1.1", "positive": True},
            {"label": "Alertas críticas", "value": str(alerts), "unit": "", "delta": "-1", "positive": False},
        ],
        "chart": [
            {"label": "Ene", "realized": 248.0, "projected": 260.0},
            {"label": "Feb", "realized": 252.0, "projected": 268.0},
            {"label": "Mar", "realized": 261.0, "projected": 272.0},
            {"label": "Abr", "realized": 268.0, "projected": 279.0},
            {"label": "May", "realized": 275.0, "projected": 286.0},
            {"label": "Jun", "realized": 281.0, "projected": 294.0},
        ],
        "clima": {
            "ubicacion": "Zona núcleo · Santa Fe",
            "temp": 23.4,
            "condicion": "Parcialmente nublado",
            "humedad": 61.0,
            "viento": 14.0,
            "pronostico": "Ventana estable en 72 h con baja probabilidad de lluvia.",
            "recent_rows": recent_weather,
        },
        "pizarra_rosario": build_market_quotes(),
        "machine_alert": {
            "titulo": "Monitoreo preventivo",
            "subtitle": f"{lots[0]['nombre']} requiere inspección satelital y recorrida puntual.",
            "severity": "medium" if alerts else "low",
            "confidence": 0.78,
            "progress": 42,
            "action": "Abrir análisis técnico",
        },
        "recent_lots": [
            {
                "id": lot["id"],
                "nombre": lot["nombre"],
                "cultivo": lot["cultivo"],
                "hectareas": lot["hectareas"],
                "rinde": lot["rinde"],
                "ndvi": lot["ndvi"],
                "humedad": lot["humedad"],
            }
            for lot in lots
        ],
    }


def render_module(payload: dict[str, Any]) -> str:
    lines: list[str] = [
        "from __future__ import annotations",
        "",
        "from app.core.config import settings",
        "",
        "# Auto-generated by scripts/generate_simulated_data.py",
        "# Do not edit by hand unless you want to lose changes on regeneration.",
        "",
        "SETTINGS = settings",
        "",
    ]

    for key, value in payload.items():
        lines.append(f"{key} = {repr(value)}")
        lines.append("")

    lines.append("__all__ = [")
    lines.append("    'SETTINGS',")
    for key in payload.keys():
        lines.append(f"    '{key}',")
    lines.append("]")
    lines.append("")

    return "\n".join(lines)


def build_payload(seed: int, lots_count: int = 6, weather_days: int = 90, telemetry_points: int = 120) -> dict[str, Any]:
    rng = random.Random(seed)

    dtc_kb = build_dtc_kb()
    soil_series = build_soil_series()
    nutrient_table = build_nutrient_table()
    seeds = build_seeds()
    lots = build_lots(rng)
    weather = build_weather(rng, lots, days=weather_days)
    machines = build_machines(rng)
    telemetry = build_telemetry(rng, machines, lots, points=telemetry_points)
    yield_history = build_yield_history(rng, lots)
    rag_corpus = build_rag_corpus()
    vision_cases = build_vision_cases()
    satellite_series = build_satellite_series(rng, lots)

    payload: dict[str, Any] = {
        "DTC_KB": dtc_kb,
        "SOIL_SERIES_RAW": soil_series,
        "NUTRIENT_TABLE_RAW": nutrient_table,
        "SEEDS_RAW": seeds,
        "LOTS_RAW": lots,
        "WEATHER_DAILY_RAW": weather,
        "MACHINES_RAW": machines,
        "TELEMETRY_RAW": telemetry,
        "YIELD_HISTORY_RAW": yield_history,
        "RAG_CORPUS_RAW": rag_corpus,
        "VISION_CASES_RAW": vision_cases,
        "SATELLITE_TIMESERIES_RAW": satellite_series,
        "MARKET_QUOTES_RAW": build_market_quotes(),
        "FINANCE_BENCHMARKS_RAW": build_finance_benchmarks(),
        "DASHBOARD_SNAPSHOT": build_dashboard_snapshot(lots, weather),
        "CLIMATE_RAW": {
            "ubicacion": "Zona núcleo · Santa Fe",
            "temp": 23.4,
            "condicion": "Parcialmente nublado",
            "humedad": 61.0,
            "viento": 14.0,
            "pronostico": "Ventana estable en 72 h con baja probabilidad de lluvia.",
        },
        "CHART_SERIES": [
            {"label": "Ene", "realized": 248.0, "projected": 260.0},
            {"label": "Feb", "realized": 252.0, "projected": 268.0},
            {"label": "Mar", "realized": 261.0, "projected": 272.0},
            {"label": "Abr", "realized": 268.0, "projected": 279.0},
            {"label": "May", "realized": 275.0, "projected": 286.0},
            {"label": "Jun", "realized": 281.0, "projected": 294.0},
        ],
        "LOT_PASSES_RAW": [
            {
                "lot_id": lot["id"],
                "covered_area_ha": round(lot["hectareas"] * random.Random(seed + idx).uniform(0.88, 0.98), 2),
                "overlap_area_ha": round(lot["hectareas"] * random.Random(seed + idx).uniform(0.01, 0.08), 2),
            }
            for idx, lot in enumerate(lots)
        ],
    }

    return payload


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate realistic simulated datasets for Pampa Pilot backend.")
    parser.add_argument(
        "--output",
        default="app/data/mock_data.py",
        help="Path where the generated Python data module will be written.",
    )
    parser.add_argument("--seed", type=int, default=42, help="Random seed for reproducible datasets.")
    args = parser.parse_args()

    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    payload = build_payload(seed=args.seed)
    content = render_module(payload)
    output_path.write_text(content, encoding="utf-8")

    print(f"Generated simulated backend datasets at: {output_path}")
    print(f"Approx size: {output_path.stat().st_size / 1024:.1f} KB")


if __name__ == "__main__":
    main()