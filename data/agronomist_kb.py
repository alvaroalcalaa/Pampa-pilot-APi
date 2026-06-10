from __future__ import annotations

"""
Base de conocimiento agronómico estructurada a partir del documento
"Base de Conocimientos Agro Argentina RAG".

Este módulo está pensado para:
- alimentar reglas determinísticas,
- servir como fuente de recuperación semántica liviana,
- evolucionar luego hacia RAG real con embeddings.

La estructura prioriza:
- sanidad vegetal,
- nutrición,
- edafología,
- fisiología / GDD,
- finanzas,
- maquinaria,
- gestión hídrica.

Las referencias están agrupadas por tema para facilitar recuperación y trazabilidad.
"""

from dataclasses import dataclass
from typing import Any


AGRONOMIST_GENERIC_RULES: list[str] = [
    "Priorizar decisiones basadas en diagnóstico a campo y no solo en síntomas aislados.",
    "Ajustar recomendaciones por estadio fenológico, humedad del perfil y presión sanitaria.",
    "Cuando haya estrés hídrico, reducir la agresividad de umbrales de intervención.",
    "Si el cultivo está en etapa reproductiva, la capacidad de compensación disminuye.",
    "En sanidad, validar incidencia, severidad y susceptibilidad del cultivar antes de recomendar control químico.",
    "En nutrición, diferenciar diagnóstico de suelo, extracción del cultivo y demanda objetivo.",
    "Usar conocimiento local de serie de suelo, relieve y drenaje para corregir potencial de rinde.",
    "Incorporar costo de intervención y retorno económico antes de proponer una práctica.",
    "Cuando la ventana fenológica sea crítica, privilegiar rapidez de monitoreo y oportunidad de aplicación.",
    "En maíz, evitar demoras cuando la plaga entra al cogollo y la eficacia del control disminuye.",
    "En soja, el período R3-R6 requiere máxima atención sanitaria y de agua.",
    "La fertilización debe leerse en contexto de humedad disponible y expectativa de rendimiento.",
    "La información de telemetría y maquinaria debe interpretarse junto con la logística del lote.",
    "La calidad de aplicación importa tanto como la elección del insumo.",
    "Ante duda diagnóstica, recomendar recorrida de campo y muestreo adicional.",
    "Si el cultivo está en estrés severo, sugerir priorizar estabilidad del sistema antes de inversión fuerte.",
    "Usar umbrales adaptados por grupo de madurez y ambiente productivo.",
    "La serie de suelo puede modificar la respuesta esperada del cultivo en más de un 10%.",
    "El balance hídrico debe considerar evapotranspiración, lluvia y agua útil.",
    "La información del compendio es base técnica; debe contrastarse con datos del lote y del año.",
]

AGRONOMIST_SOURCE_REFS: list[str] = [
    "Base de Conocimientos Agro Argentina RAG",
    "INTA",
    "Aapresid",
    "IPNI",
    "Profertil",
    "FAO",
    "BCR",
    "IRAC Argentina",
    "RECSO",
]

AGRONOMIST_KNOWLEDGE: dict[str, dict[str, Any]] = {
    "soja": {
        "source_refs": [
            "INTA Pergamino",
            "Aapresid REM",
            "RECSO",
            "SciELO Argentina",
        ],
        "sanity": [
            {
                "topic": "Complejo de orugas en soja",
                "pests": ["Spodoptera frugiperda", "Helicoverpa gelotopoeon"],
                "phenology_focus": "R3-R6",
                "description": (
                    "En soja, la protección del área foliar y de estructuras reproductivas "
                    "es crítica durante el período de determinación del rendimiento."
                ),
                "thresholds": {
                    "emergencia_a_r2": {
                        "defoliation_pct": "30-35",
                        "larvae_per_meter": 20,
                        "larvae_size_cm": "> 1.5",
                    },
                    "r3_a_r6_gm_iii_v": {
                        "defoliation_pct": "8-10",
                        "larvae_per_meter": 10,
                    },
                    "r3_a_r6_gm_vi_vii": {
                        "defoliation_pct": "15-20",
                        "larvae_per_meter": 20,
                    },
                    "bollworm": {
                        "threshold": "1 larva por metro",
                        "condition": "estrés hídrico o baja densidad de plantas",
                    },
                },
                "recommendations": [
                    "Priorizar monitoreo con paño vertical.",
                    "En estrés hídrico, reducir 20% los umbrales de defoliación.",
                    "Diferenciar defoliación de ataque a brotes y vainas.",
                    "En etapa reproductiva, actuar con mayor cautela ante pérdida de área foliar.",
                ],
                "evidence_notes": [
                    "La capacidad de compensación de la soja disminuye al pasar de vegetativo a reproductivo.",
                    "La arquitectura de planta, el espaciamiento y el grupo de madurez modifican la sensibilidad al daño.",
                ],
            },
            {
                "topic": "Mancha ojo de rana en soja",
                "pathogen": "Cercospora sojina",
                "description": (
                    "Enfermedad policíclica con fuerte dependencia de ambiente, susceptibilidad varietal "
                    "y oportunidad de intervención."
                ),
                "conditions": {
                    "humidity_relative_pct": "> 80",
                    "temperature_c": "20-30",
                    "critical_stage": "floración / R3",
                },
                "thresholds": {
                    "before_r3": "controlar si incidencia > 50% en cultivos con alto potencial",
                    "r3_a_r5": "umbral crítico de 20% de incidencia",
                    "yield_lt_2800": "elevar umbral a 30% de incidencia",
                },
                "recommendations": [
                    "Revisar catálogo RECSO para verificar susceptibilidad varietal.",
                    "Si hay lluvias persistentes en R3, aumentar frecuencia de monitoreo a 48 h.",
                    "Considerar fungicidas mixtos según incidencia y susceptibilidad.",
                    "Las aplicaciones tardías en R5.5 suelen tener retorno marginal.",
                ],
                "evidence_notes": [
                    "La enfermedad progresa desde hojas inferiores hacia estratos superiores.",
                    "La principal herramienta de manejo es la resistencia genética.",
                ],
            },
        ],
        "nutrition": [
            {
                "topic": "Requerimientos nutricionales de soja",
                "n_total_kg_tn": 80,
                "p_total_kg_tn": 7,
                "k_total_kg_tn": 39,
                "n_grain_kg_tn": 48,
                "p_grain_kg_tn": 5.5,
                "k_grain_kg_tn": 20,
                "thresholds": {
                    "phosphorus_bray1_ppm": "10-13",
                },
                "recommendations": [
                    "La FBN puede cubrir hasta 70% de la necesidad de N.",
                    "La inoculación con Bradyrhizobium japonicum suele tener el mejor retorno económico.",
                    "El diagnóstico de P debe basarse en suelo (Bray 1).",
                ],
            }
        ],
        "soil": [
            {
                "topic": "Respuesta de soja a serie de suelo",
                "series": ["Pergamino", "Marcos Juárez"],
                "recommendations": [
                    "Aplicar corrección de potencial de rinde si el lote se ubica sobre Marcos Juárez.",
                    "Usar el índice de productividad y la profundidad de horizonte A como insumos del modelo.",
                ],
            }
        ],
        "water": [
            {
                "topic": "Balance hídrico y estrés",
                "recommendations": [
                    "En estrés hídrico, bajar umbrales sanitarios y reforzar el monitoreo.",
                    "Considerar agua útil del perfil y pronóstico de recarga.",
                ],
            }
        ],
    },
    "maiz": {
        "source_refs": [
            "INTA Manfredi",
            "IRAC Argentina",
            "Pioneer",
            "BCR",
        ],
        "sanity": [
            {
                "topic": "Spodoptera frugiperda en maíz",
                "common_name": "gusano cogollero",
                "description": (
                    "Plaga de gran impacto en maíz tardío o de segunda. El daño relevante "
                    "se concentra en V4-V10, cuando la larva se instala en el cogollo."
                ),
                "davis_scale": {
                    "alert_stage": 3,
                    "critical_stage": 4,
                    "damage_notes": {
                        3: "lesiones circulares pequeñas y algunas alargadas < 1.3 cm",
                        4: "lesiones > 1.3 cm y presencia de excrementos",
                    },
                },
                "thresholds": {
                    "action_threshold": "20% de plantas con daño grado 3 o superior",
                    "yield_loss_estimate_v6": "350-500 kg/ha por cada grado de Davis",
                    "efficacy_l1_l3": "> 90% para clorantraniliprole y spinetoram",
                },
                "recommendations": [
                    "Actuar antes de grado 4 porque la eficacia de insecticidas cae al profundizarse la larva.",
                    "Usar boquillas de cono hueco y caudal no menor a 150 l/ha para llegar al cogollo.",
                    "Advertir y respetar refugio de 10% de maíz no Bt.",
                    "Enfatizar la calidad de aplicación y la oportunidad de control.",
                ],
            }
        ],
        "nutrition": [
            {
                "topic": "Requerimientos nutricionales de maíz",
                "n_total_kg_tn": 22,
                "p_total_kg_tn": 4,
                "k_total_kg_tn": 19,
                "n_grain_kg_tn": 15,
                "p_grain_kg_tn": 3,
                "k_grain_kg_tn": 4,
                "recommendations": [
                    "El N es el nutriente más limitante en gramíneas.",
                    "La respuesta al N depende fuertemente de la disponibilidad hídrica.",
                    "Usar humedad comercial / materia seca para ajustar cálculos.",
                    "Una tonelada de maíz al 14.5% de humedad equivale a 0.873 tn de MS.",
                ],
            }
        ],
        "fisiology": [
            {
                "topic": "GDD y fenología de maíz",
                "base_temperature_c": 10,
                "optimal_range_c": [20, 30],
                "recommendations": [
                    "Calcular grados día calor con estaciones meteorológicas locales.",
                    "Anticipar floración y ventanas de monitoreo en función de GDD.",
                    "Usar la acumulación térmica para planificar plagas y fungicidas.",
                ],
            }
        ],
        "water": [
            {
                "topic": "Sensibilidad hídrica del maíz",
                "k_crop_r1_max": 1.2,
                "critical_stage": "R1",
                "recommendations": [
                    "El período crítico de floración es la etapa de mayor sensibilidad al estrés hídrico.",
                    "Integrar balance hídrico diario con precipitaciones y agua útil del perfil.",
                ],
            }
        ],
    },
    "trigo": {
        "source_refs": [
            "Fertilizar",
            "Profertil",
            "IPNI",
        ],
        "nutrition": [
            {
                "topic": "Requerimientos nutricionales de trigo",
                "n_total_kg_tn": 30,
                "p_total_kg_tn": 5,
                "k_total_kg_tn": 19,
                "n_grain_kg_tn": 22,
                "p_grain_kg_tn": 4,
                "k_grain_kg_tn": 4,
                "recommendations": [
                    "Usar 30 kg de N por tonelada de grano esperada como referencia técnica.",
                    "La respuesta al N depende de la disponibilidad hídrica.",
                ],
            }
        ],
        "water": [
            {
                "topic": "Humedad y respuesta en trigo",
                "recommendations": [
                    "Leer la fertilización nitrogenada siempre con el clima y la oferta hídrica.",
                ],
            }
        ],
    },
    "girasol": {
        "source_refs": [
            "IPNI",
            "Profertil",
        ],
        "nutrition": [
            {
                "topic": "Requerimientos nutricionales de girasol",
                "n_total_kg_tn": 40,
                "p_total_kg_tn": 11,
                "k_total_kg_tn": 29,
                "n_grain_kg_tn": 24,
                "p_grain_kg_tn": 7,
                "k_grain_kg_tn": 6,
            }
        ],
    },
    "soil": {
        "source_refs": [
            "Cartas de Suelos del INTA",
            "Zenodo Pergamino",
            "El suelo como reactor de los procesos de regulación funcional de los agroecosistemas",
        ],
        "series": [
            {
                "topic": "Serie Pergamino",
                "classification": "Argiudol típico",
                "origin": "sedimentos loéssicos franco limosos",
                "ap_horizon": {
                    "depth_cm": "0-25",
                    "description": "bloques subangulares, materia orgánica ~2.91%",
                },
                "bt_horizon": {
                    "depth_cm": "34-75",
                    "description": "acumulación de arcilla, prismas gruesos, posible restricción si se compacta",
                },
                "productivity_index": 85.5,
                "recommendations": [
                    "Usar corrección por limitaciones de infiltración y compactación potencial.",
                ],
            },
            {
                "topic": "Serie Marcos Juárez",
                "classification": "mayor aptitud agrícola relativa",
                "recommendations": [
                    "El potencial de rinde suele superar a Pergamino en 800-1200 kg/ha bajo condiciones similares.",
                    "Aplicar corrección de +10% de potencial relativo frente a Pergamino.",
                ],
            },
        ],
    },
    "finance": {
        "source_refs": [
            "Bolsa de Comercio de Rosario",
            "Argentina.gob.ar",
            "FADEAC",
            "CATAC",
        ],
        "dex": {
            "projection_2024_2025": {
                "soja": 24,
                "maiz": 8.5,
                "trigo": 7.5,
                "girasol": 4.5,
            }
        },
        "concepts": [
            {
                "topic": "Precio FAS teórico",
                "definition": (
                    "Se deriva del FOB menos DEX y costos de exportación."
                ),
            },
            {
                "topic": "Margen bruto",
                "definition": (
                    "Herramienta central para evaluar rentabilidad en contexto argentino."
                ),
            },
            {
                "topic": "Rendimiento de indiferencia",
                "definition": "Rinde que hace cero el margen bruto.",
            },
        ],
        "recommendations": [
            "Usar tarifas de referencia para flete y costos logísticos.",
            "El flete puede representar hasta 25% del valor del grano en zonas alejadas de puerto.",
            "Incluir labores, insumos, cosecha, comercialización e impuestos en el margen.",
        ],
    },
    "machinery": {
        "source_refs": [
            "INTA",
            "ASAGA",
            "Corbar",
            "Stara",
        ],
        "topics": [
            {
                "topic": "Capacidad operativa",
                "definitions": {
                    "capacidad_teorica": "depende del ancho de labor y velocidad de avance",
                    "capacidad_efectiva": "incorpora eficiencia de campo",
                    "efficiency_range": "0.65-0.85",
                },
            },
            {
                "topic": "Combustible y mantenimiento",
                "recommendations": [
                    "Un tractor moderno en siembra directa consume entre 6 y 9 l/ha.",
                    "Cambiar aceite y filtros cada 250-500 horas.",
                    "Usar mantenimiento predictivo con análisis de aceites.",
                ],
            },
            {
                "topic": "Telemetría",
                "recommendations": [
                    "Mantener patinamiento entre 5% y 15%.",
                    "Singulación en maíz superior a 98% para evitar dobles y fallas.",
                ],
            },
            {
                "topic": "Amortización",
                "recommendations": [
                    "Usar vida útil de 10.000 a 15.000 horas para tractores de alta gama como referencia.",
                    "Tomar valor residual cercano al 20% del valor a nuevo.",
                ],
            },
        ],
    },
    "water": {
        "source_refs": [
            "FAO",
            "Pioneer",
            "Redalyc",
        ],
        "topics": [
            {
                "topic": "Penman-Monteith",
                "definition": "Ecuación FAO para calcular evapotranspiración de referencia.",
                "variables": [
                    "radiación neta",
                    "flujo de calor del suelo",
                    "temperatura media a 2 m",
                    "velocidad del viento a 2 m",
                    "déficit de presión de vapor",
                    "pendiente de la curva de presión de vapor",
                    "constante psicrométrica",
                ],
                "recommendations": [
                    "Usar ETo y coeficiente de cultivo Kc para estimar ETc.",
                    "En maíz, Kc puede alcanzar 1.20 en R1.",
                    "Integrar lluvia y agua útil disponible en el perfil.",
                ],
            }
        ],
    },
}


def _flatten_entries(node: Any) -> list[dict[str, Any]]:
    """Flatten nested dict/list content into a list of topic entries."""
    results: list[dict[str, Any]] = []

    def walk(value: Any, path: str) -> None:
        if isinstance(value, dict):
            if "topic" in value:
                item = dict(value)
                item.setdefault("_path", path)
                results.append(item)
            for key, sub_value in value.items():
                if key == "topic":
                    continue
                walk(sub_value, f"{path}.{key}" if path else key)
        elif isinstance(value, list):
            for idx, item in enumerate(value):
                walk(item, f"{path}[{idx}]")

    walk(node, "")
    return results


AGRONOMIST_TOPIC_INDEX: dict[str, list[dict[str, Any]]] = {
    crop: _flatten_entries(section)
    for crop, section in AGRONOMIST_KNOWLEDGE.items()
}


@dataclass(frozen=True, slots=True)
class KnowledgeHit:
    crop: str
    topic: str
    path: str
    payload: dict[str, Any]


def search_knowledge(crop: str, keywords: list[str] | None = None) -> list[KnowledgeHit]:
    """Simple keyword search over the structured knowledge base.

    This is intentionally lightweight. It avoids vector storage for now and is
    suitable as a deterministic bridge before real RAG is introduced.
    """
    crop_key = crop.lower().strip()
    keywords = [k.lower().strip() for k in (keywords or []) if k and k.strip()]
    entries = AGRONOMIST_TOPIC_INDEX.get(crop_key, [])

    hits: list[KnowledgeHit] = []
    for entry in entries:
        haystack_parts: list[str] = []
        for value in entry.values():
            if isinstance(value, str):
                haystack_parts.append(value.lower())
            elif isinstance(value, (int, float)):
                haystack_parts.append(str(value))
            elif isinstance(value, list):
                haystack_parts.extend([str(v).lower() for v in value])
            elif isinstance(value, dict):
                haystack_parts.extend([str(v).lower() for v in value.values()])
        haystack = " ".join(haystack_parts)

        if not keywords:
            hits.append(
                KnowledgeHit(
                    crop=crop_key,
                    topic=str(entry.get("topic", "")),
                    path=str(entry.get("_path", "")),
                    payload=entry,
                )
            )
            continue

        if all(keyword in haystack for keyword in keywords):
            hits.append(
                KnowledgeHit(
                    crop=crop_key,
                    topic=str(entry.get("topic", "")),
                    path=str(entry.get("_path", "")),
                    payload=entry,
                )
            )
    return hits


__all__ = [
    "AGRONOMIST_GENERIC_RULES",
    "AGRONOMIST_KNOWLEDGE",
    "AGRONOMIST_SOURCE_REFS",
    "AGRONOMIST_TOPIC_INDEX",
    "KnowledgeHit",
    "search_knowledge",
]
