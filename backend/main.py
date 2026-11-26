from fastapi import FastAPI
from backend.api.documents import router as documents_router
from backend.api.query import router as query_router

app = FastAPI(title="Military Intelligence Copilot")

app.include_router(documents_router, prefix="/documents", tags=["documents"])
app.include_router(query_router, prefix="/query", tags=["query"])
