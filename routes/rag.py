from fastapi import APIRouter

from app.schemas import RAGQueryRequest, RAGQueryResponse
from app.services.rag_service import answer_query

router = APIRouter(prefix="/rag", tags=["rag"])


@router.post("/query", response_model=RAGQueryResponse)
def query(req: RAGQueryRequest):
    return answer_query(req)