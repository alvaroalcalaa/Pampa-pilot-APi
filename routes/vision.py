from fastapi import APIRouter, File, Form, UploadFile

from app.schemas import VisionClassificationResponse
from app.services.vision_service import classify_image

router = APIRouter(prefix="/vision", tags=["vision"])


@router.post("/classify", response_model=VisionClassificationResponse)
async def classify(
    file: UploadFile = File(...),
    crop: str = Form(default="soja"),
    symptom_hint: str = Form(default=""),
):
    return await classify_image(file=file, crop=crop, symptom_hint=symptom_hint)