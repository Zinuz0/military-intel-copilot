from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from backend.rag.retriever import retrieve_chunks
from backend.rag.context_builder import build_context
from backend.rag.generator import generate_answer

router = APIRouter()


class QueryRequest(BaseModel):
    question: str
    k: int = 5
    min_score: float = 0.3


class QueryResponse(BaseModel):
    question: str
    answer: str


@router.post("/ask", response_model=QueryResponse)
async def ask(request: QueryRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question must not be empty.")

    results = await retrieve_chunks(request.question, k=request.k, min_score=request.min_score)

    if not results:
        return QueryResponse(
            question=request.question,
            answer="No relevant documents were found for your question.",
        )

    context = await build_context(results)
    answer = await generate_answer(request.question, context)

    return QueryResponse(question=request.question, answer=answer)
