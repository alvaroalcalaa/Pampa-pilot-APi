from fastapi import APIRouter

from app.schemas import PrescriptionGenerateRequest, PrescriptionGenerateResponse
from app.services.prescription_service import generate_prescription

router = APIRouter(prefix="/prescription", tags=["prescription"])


@router.post("/generate", response_model=PrescriptionGenerateResponse)
def generate(req: PrescriptionGenerateRequest):
    return generate_prescription(req)