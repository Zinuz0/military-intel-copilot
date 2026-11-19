from fastapi import FastAPI
from backend.api.documents import router

app = FastAPI(title="Military Intelligence Copilot")

app.include_router(
    router,
    prefix="/documents", 
    tags=["documents"]
)