from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Literal
import json
import os
import re

from openai import OpenAI


ProviderName = Literal["huggingface", "openai"]


@dataclass(frozen=True, slots=True)
class LLMCallResult:
    provider: str
    model: str
    raw_text: str
    patch: dict[str, Any]
    error: str | None = None


def _debug_enabled() -> bool:
    return os.getenv("AGRONOMIST_DEBUG_LLM", "0").strip() == "1"


def _log(message: str) -> None:
    if _debug_enabled():
        print(message)


def _extract_json_object(text: str) -> dict[str, Any]:
    if not text:
        return {}

    cleaned = text.strip()

    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*```$", "", cleaned)

    match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
    if match:
        cleaned = match.group(0)

    return json.loads(cleaned)


def _chat_messages(prompt: str) -> list[dict[str, str]]:
    return [
        {
            "role": "system",
            "content": (
                "Sos un ingeniero agrónomo senior de Argentina. "
                "Respondé SOLO JSON válido con las claves opcionales "
                "'summary', 'notes', 'next_steps', 'scouting_actions'. "
                "No inventes datos nuevos; refiná solo la redacción."
            ),
        },
        {"role": "user", "content": prompt},
    ]


def _call_huggingface(prompt: str) -> LLMCallResult:
    token = os.getenv("HF_TOKEN", "").strip()
    model_name = os.getenv("AGRONOMIST_LLM_MODEL", "").strip()

    if not token or not model_name:
        return LLMCallResult(
            provider="huggingface",
            model=model_name or "",
            raw_text="",
            patch={},
            error="HF_TOKEN o AGRONOMIST_LLM_MODEL no configurados.",
        )

    try:
        client = OpenAI(
            base_url="https://router.huggingface.co/v1",
            api_key=token,
        )

        completion = client.chat.completions.create(
            model=model_name,
            messages=_chat_messages(prompt),
            temperature=float(os.getenv("AGRONOMIST_TEMPERATURE", "0.2")),
            max_tokens=int(os.getenv("AGRONOMIST_MAX_TOKENS", "700")),
        )

        raw_text = (completion.choices[0].message.content or "").strip()
        patch = _extract_json_object(raw_text) if raw_text else {}

        return LLMCallResult(
            provider="huggingface",
            model=model_name,
            raw_text=raw_text,
            patch=patch if isinstance(patch, dict) else {},
            error=None if patch else "Respuesta HF sin JSON utilizable.",
        )
    except Exception as exc:
        return LLMCallResult(
            provider="huggingface",
            model=model_name,
            raw_text="",
            patch={},
            error=str(exc),
        )


def _call_openai(prompt: str) -> LLMCallResult:
    api_key = os.getenv("OPENAI_API_KEY", "").strip()
    model_name = os.getenv("OPENAI_MODEL", "").strip()

    if not api_key or not model_name:
        return LLMCallResult(
            provider="openai",
            model=model_name or "",
            raw_text="",
            patch={},
            error="OPENAI_API_KEY u OPENAI_MODEL no configurados.",
        )

    try:
        client = OpenAI(api_key=api_key)

        completion = client.chat.completions.create(
            model=model_name,
            messages=_chat_messages(prompt),
            temperature=float(os.getenv("AGRONOMIST_TEMPERATURE", "0.2")),
            max_tokens=int(os.getenv("AGRONOMIST_MAX_TOKENS", "700")),
        )

        raw_text = (completion.choices[0].message.content or "").strip()
        patch = _extract_json_object(raw_text) if raw_text else {}

        return LLMCallResult(
            provider="openai",
            model=model_name,
            raw_text=raw_text,
            patch=patch if isinstance(patch, dict) else {},
            error=None if patch else "Respuesta OpenAI sin JSON utilizable.",
        )
    except Exception as exc:
        return LLMCallResult(
            provider="openai",
            model=model_name,
            raw_text="",
            patch={},
            error=str(exc),
        )


def refine_prompt_with_fallback(prompt: str) -> LLMCallResult:
    """
    Orden por defecto:
    1) Hugging Face router
    2) OpenAI
    3) rules fallback (lo resuelve el graph con build_agronomist_response)
    """
    order = [
        item.strip().lower()
        for item in os.getenv("AGRONOMIST_LLM_PROVIDER_ORDER", "huggingface,openai").split(",")
        if item.strip()
    ]

    last_result: LLMCallResult | None = None

    for provider in order:
        if provider in {"huggingface", "hf", "qwen"}:
            result = _call_huggingface(prompt)
        elif provider == "openai":
            result = _call_openai(prompt)
        else:
            continue

        last_result = result

        if result.patch:
            _log(
                f"[LLM OK] provider={result.provider} model={result.model} "
                f"patch_keys={list(result.patch.keys())}"
            )
            return result

        _log(
            f"[LLM FAIL] provider={result.provider} model={result.model} "
            f"error={result.error or 'unknown'}"
        )

    return last_result or LLMCallResult(
        provider="rules",
        model="",
        raw_text="",
        patch={},
        error="Ningún provider configurado o con salida útil.",
    )