import os
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from backend.api.documents import router as documents_router
from backend.api.query import router as query_router
from backend.api.vision import router as vision_router
from backend.api.graph import router as graph_router
from backend.api.reports import router as reports_router

app = FastAPI(title="Military Intelligence Copilot")

cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173").split(",")
app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in cors_origins if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

vision_output_dir = os.getenv("VISION_OUTPUT_DIR", "data/vision_outputs")
os.makedirs(vision_output_dir, exist_ok=True)
app.mount("/vision/outputs", StaticFiles(directory=vision_output_dir), name="vision_outputs")

app.include_router(documents_router, prefix="/documents", tags=["documents"])
app.include_router(query_router, prefix="/query", tags=["query"])
app.include_router(vision_router, prefix="/vision", tags=["vision"])
app.include_router(graph_router, prefix="/graph", tags=["graph"])
app.include_router(reports_router, prefix="/reports", tags=["reports"])
