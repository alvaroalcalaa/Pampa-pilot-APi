from __future__ import annotations

import json
import os
import re
from functools import lru_cache
from typing import Any

import numpy as np
from huggingface_hub import InferenceClient


@lru_cache(maxsize=1)
def hf_client() -> InferenceClient:
    token = os.getenv("HF_TOKEN", "").strip()
    if not token:
        raise RuntimeError("HF_TOKEN missing")
    return InferenceClient(token=token)


def embed_text(text: str) -> np.ndarray:
    model = os.getenv("HF_EMBEDDING_MODEL", "").strip()
    if not model:
        raise RuntimeError("HF_EMBEDDING_MODEL missing")

    vec = hf_client().feature_extraction(
        text,
        model=model,
        normalize=True,
    )
    return np.asarray(vec, dtype="float32").reshape(-1)


def _extract_json(text: str) -> dict[str, Any]:
    if not text:
        return {}

    cleaned = text.strip()

    cleaned = re.sub(
        r"<think>.*?</think>",
        "",
        cleaned,
        flags=re.DOTALL | re.IGNORECASE,
    ).strip()

    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*```$", "", cleaned)

    candidates = re.findall(r"\{.*?\}", cleaned, flags=re.DOTALL)
    if candidates:
        for candidate in reversed(candidates):
            try:
                parsed = json.loads(candidate)
                if isinstance(parsed, dict):
                    return parsed
            except Exception:
                continue

    try:
        parsed = json.loads(cleaned)
        if isinstance(parsed, dict):
            return parsed
    except Exception:
        pass

    return {}


def hf_chat_json(
    messages: list[dict[str, str]],
    *,
    model: str | None = None,
    temperature: float | None = None,
    max_tokens: int | None = None,
) -> dict[str, Any]:
    if os.getenv("AGRONOMIST_ENABLE_LLM", "0").strip() != "1":
        print("[LLM] ❌ Desactivado")
        return {}

    model_name = (model or os.getenv("HF_LLM_MODEL", "")).strip()
    if not model_name:
        raise RuntimeError("HF_LLM_MODEL missing")

    print("[LLM] 🚀 Calling HF model:", model_name)

    try:
        result = hf_client().chat_completion(
            model=model_name,
            messages=messages,
            temperature=float(
                temperature
                if temperature is not None
                else os.getenv("AGRONOMIST_TEMPERATURE", "0.2")
            ),
            max_tokens=int(
                max_tokens
                if max_tokens is not None
                else os.getenv("AGRONOMIST_MAX_TOKENS", "512")
            ),
        )

        content = result.choices[0].message.content or ""
        print("[LLM] 📥 RAW OUTPUT:\n", content[:1500])

        parsed = _extract_json(content)

        if parsed:
            print("[LLM] ✅ JSON PARSED OK")
        else:
            print("[LLM] ⚠️ No JSON usable")

        return parsed

    except Exception as e:
        print("[LLM] ❌ ERROR:", str(e))
        return {}


def llm_refine_json(messages: list[dict[str, str]]) -> dict[str, Any]:
    return hf_chat_json(messages)