from __future__ import annotations

from typing import Any


PEOPLE_LEGAL_TOPICS: list[dict[str, Any]] = [
    {
        "topic": "Contratación de personal",
        "keywords": ["contrato", "contratación", "alta", "empleado", "puesto", "onboarding"],
        "summary": "Pautas operativas para altas, onboarding y documentación básica de personal.",
        "guidance": [
            "Definir puesto, alcance y responsabilidades antes de contratar.",
            "Verificar documentación y circuito interno de aprobación.",
            "Usar plantillas internas y revisión humana para documentación sensible.",
        ],
    },
    {
        "topic": "Vacaciones y licencias",
        "keywords": ["vacaciones", "licencia", "ausencia", "permiso", "descanso"],
        "summary": "Gestión de vacaciones, licencias y ausencias del equipo.",
        "guidance": [
            "Validar disponibilidad operativa del equipo antes de aprobar ausencias.",
            "Registrar fechas y responsables de cobertura.",
            "Confirmar siempre la política interna vigente.",
        ],
    },
    {
        "topic": "Confidencialidad y datos",
        "keywords": ["confidencialidad", "nda", "datos", "privacidad", "acceso", "cláusula"],
        "summary": "Uso prudente de información interna, datos de clientes y cláusulas de confidencialidad.",
        "guidance": [
            "No compartir información sensible en canales no autorizados.",
            "Revisar contratos y anexos antes de firmar.",
            "Escalar a revisión legal formal en casos sensibles.",
        ],
    },
    {
        "topic": "Desvinculación y baja",
        "keywords": ["despido", "baja", "terminación", "rescis", "desvinculación", "egreso"],
        "summary": "Checklist operativo para bajas y desvinculaciones.",
        "guidance": [
            "Documentar motivo y autorizaciones internas.",
            "Coordinar devolución de activos y accesos.",
            "Evitar respuestas categóricas: el caso debe revisarse por contexto y normativa aplicable.",
        ],
    },
    {
        "topic": "Políticas internas",
        "keywords": ["política", "procedimiento", "manual", "reglamento", "norma interna"],
        "summary": "Consulta rápida de políticas internas y procedimientos.",
        "guidance": [
            "Priorizar la política interna vigente sobre criterios informales.",
            "Si no hay política clara, pedir aclaración o escalar.",
        ],
    },
]


def search_people_legal_knowledge(message: str) -> list[dict[str, Any]]:
    text = message.lower()
    hits: list[dict[str, Any]] = []

    for item in PEOPLE_LEGAL_TOPICS:
        if any(keyword in text for keyword in item["keywords"]):
            hits.append(item)

    return hits