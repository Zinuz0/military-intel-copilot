from fastapi import FastAPI
from backend.api.documents import router as documents_router
from backend.api.query import router as query_router
from backend.api.vision import router as vision_router

app = FastAPI(title="Military Intelligence Copilot")

app.include_router(documents_router, prefix="/documents", tags=["documents"])
app.include_router(query_router, prefix="/query", tags=["query"])
app.include_router(vision_router, prefix="/vision", tags=["vision"])
