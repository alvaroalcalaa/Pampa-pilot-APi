from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache
from typing import Any

import numpy as np

from app.data.agronomist_kb import AGRONOMIST_CHUNKS
from app.schemas import AgronomistAnalyzeRequest
from app.services.hf_runtime import embed_text


@dataclass(frozen=True, slots=True)
class RetrievedChunk:
    chunk_id: str
    title: str
    text: str
    tags: tuple[str, ...]
    source_refs: tuple[str, ...]
    score: float


def _cosine_similarity_matrix(matrix: np.ndarray, query: np.ndarray) -> np.ndarray:
    matrix = matrix.astype("float32")
    query = query.astype("float32")

    matrix_norm = np.linalg.norm(matrix, axis=1, keepdims=True) + 1e-9
    query_norm = np.linalg.norm(query) + 1e-9

    normalized_matrix = matrix / matrix_norm
    normalized_query = query / query_norm

    return normalized_matrix @ normalized_query


def _build_query(payload: AgronomistAnalyzeRequest) -> str:
    return (
        f"cultivo: {payload.crop}\n"
        f"ubicación: {payload.location}\n"
        f"fenología: {payload.phenology_stage}\n"
        f"humedad suelo: {payload.soil_moisture_pct}\n"
        f"lluvia 7d: {payload.rainfall_last_7d_mm}\n"
        f"temperatura: {payload.temp_c}\n"
        f"n: {payload.soil_n_ppm}\n"
        f"p: {payload.soil_p_ppm}\n"
        f"k: {payload.soil_k_ppm}\n"
        f"malezas: {payload.weed_pressure}\n"
        f"enfermedad: {payload.disease_pressure}\n"
    )


@lru_cache(maxsize=1)
def _index() -> tuple[np.ndarray, list[dict[str, Any]]]:
    texts = [item["text"] for item in AGRONOMIST_CHUNKS]
    embeddings = np.vstack([embed_text(text) for text in texts]).astype("float32")
    return embeddings, AGRONOMIST_CHUNKS


def retrieve_relevant_chunks(
    payload: AgronomistAnalyzeRequest,
    top_k: int = 4,
    min_score: float = 0.20,
) -> list[RetrievedChunk]:
    query = _build_query(payload)
    query_vec = embed_text(query)

    embeddings, chunks = _index()
    scores = _cosine_similarity_matrix(embeddings, query_vec)

    ranked_idx = np.argsort(scores)[::-1][:top_k]
    results: list[RetrievedChunk] = []

    for idx in ranked_idx:
        score = float(scores[idx])
        if score < min_score:
            continue

        item = chunks[idx]
        results.append(
            RetrievedChunk(
                chunk_id=item["chunk_id"],
                title=item["title"],
                text=item["text"],
                tags=tuple(item.get("tags", [])),
                source_refs=tuple(item.get("source_refs", [])),
                score=round(score, 4),
            )
        )

    return results