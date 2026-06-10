from __future__ import annotations

from app.agents.agronomist_graph import AgronomistRuntimeError, run_agronomist_graph
from app.schemas import AgronomistAnalyzeRequest, AgronomistAnalyzeResponse
from app.services.agronomist_rules import build_agronomist_response


def analyze_agronomist(payload: AgronomistAnalyzeRequest) -> AgronomistAnalyzeResponse:
    try:
        return run_agronomist_graph(payload)
    except AgronomistRuntimeError:
        # Fallback seguro para despliegues donde LangGraph aún no está instalado.
        return build_agronomist_response(payload)
    except Exception:
        # Si el grafo falla por cualquier razón operativa, mantenemos el contrato actual.
        return build_agronomist_response(payload)