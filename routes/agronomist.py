from __future__ import annotations

from fastapi import APIRouter

from app.schemas import AgronomistAnalyzeRequest, AgronomistAnalyzeResponse
from app.services.agronomist_service import analyze_agronomist
from app.schemas import AgronomistChatRequest, AgronomistChatResponse
from app.services.agronomist_chat_service import chat_agronomist

router = APIRouter(prefix="/agronomist", tags=["agronomist"])


@router.post("/analyze", response_model=AgronomistAnalyzeResponse)
def agronomist_analyze(payload: AgronomistAnalyzeRequest) -> AgronomistAnalyzeResponse:
    return analyze_agronomist(payload)

@router.post("/chat", response_model=AgronomistChatResponse)
def agronomist_chat(payload: AgronomistChatRequest) -> AgronomistChatResponse:
    return chat_agronomist(payload)
