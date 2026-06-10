from __future__ import annotations

from fastapi import UploadFile

from app.schemas import VisionClassificationResponse


async def classify_image(
    file: UploadFile,
    crop: str = "soja",
    symptom_hint: str = "",
) -> VisionClassificationResponse:
    text = f"{file.filename or ''} {file.content_type or ''} {crop} {symptom_hint}".lower()

    if "septoria" in text or "mancha" in text:
        return VisionClassificationResponse(
            disease="Septoria",
            label="Enfermedad foliar",
            confidence=0.91,
            severity="high",
            recommended_action="Aplicar fungicida preventivo y monitorear expansión del foco.",
            fungicide="Triazol + estrobilurina",
            source_refs=["vision-fallback-rule", "agronomy-guideline"],
        )

    if "roya" in text or "rust" in text:
        return VisionClassificationResponse(
            disease="Roya",
            label="Enfermedad foliar",
            confidence=0.88,
            severity="medium",
            recommended_action="Reforzar monitoreo y evaluar intervención temprana.",
            fungicide="Triazol",
            source_refs=["vision-fallback-rule"],
        )

    return VisionClassificationResponse(
        disease="Sin diagnóstico concluyente",
        label="Sin señal clara",
        confidence=0.52,
        severity="low",
        recommended_action="Revisar más imágenes y completar contexto agronómico.",
        fungicide=None,
        source_refs=["vision-fallback-rule"],
    )