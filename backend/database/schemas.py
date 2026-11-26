from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from bson import ObjectId


class ExtractedEntities(BaseModel):
    dates: list[str] = []
    locations: list[str] = []
    organizations: list[str] = []
    persons: list[str] = []


class DocumentRecord(BaseModel):
    filename: str
    content_hash: str
    total_pages: int
    total_chunks: int
    status: str = "processed"
    metadata: ExtractedEntities = Field(default_factory=ExtractedEntities)
    created_at: datetime


class ChunkRecord(BaseModel):
    chunk_id: str
    vector_id: int
    document_id: str
    filename: str
    page_start: int
    page_end: int
    chunk_index: int
    text: str
    entities: ExtractedEntities = Field(default_factory=ExtractedEntities)
    embedding_model: str = "all-MiniLM-L6-v2"
    created_at: datetime