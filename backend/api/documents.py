import hashlib
import uuid
import numpy as np
from bson import ObjectId

from fastapi import APIRouter, UploadFile, File, HTTPException

from backend.ingestion.pdf_extractor import extract_text_from_pdf
from backend.ingestion.chunking import chunk_pages
from backend.ingestion.embedding_service import generate_embeddings
from backend.database.vector_store import store_embeddings, delete_embeddings, index, INDEX_PATH
from backend.database.mongodb import save_document, get_document_by_id, get_all_documents, delete_document_by_id, chunks_collection, documents

router = APIRouter()


@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Invalid file type. Only PDF files are allowed.")

    content = await file.read()

    if not content:
        raise HTTPException(status_code=400, detail="File is empty.")
    if len(content) > 50 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File too large. Maximum size is 50 MB.")

    # Duplicate check
    content_hash = hashlib.sha256(content).hexdigest()
    if await documents.find_one({"content_hash": content_hash}):
        raise HTTPException(status_code=409, detail="This document has already been uploaded.")

    import tempfile, os
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".pdf", delete=False) as tmp:
            tmp.write(content)
            temp_path = tmp.name

        pages = extract_text_from_pdf(temp_path)
        chunks = chunk_pages(pages)

        if not chunks:
            raise HTTPException(status_code=422, detail="No readable text found in the PDF.")

        texts = [c["text"] for c in chunks]
        embeddings = generate_embeddings(texts)

        # Generate stable int64 vector IDs
        vector_ids = [abs(uuid.uuid4().int) % (2 ** 63) for _ in chunks]

        store_embeddings(embeddings, vector_ids)

        document_id = await save_document(
            filename=file.filename,
            content_hash=content_hash,
            pages=pages,
            chunks=chunks,
            vector_ids=vector_ids,
        )

        return {
            "message": "Document uploaded and processed successfully.",
            "document_id": str(document_id),
            "pages": len(pages),
            "chunks": len(chunks),
        }

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


@router.get("/")
async def list_documents():
    return await get_all_documents()


@router.get("/documents/{document_id}")
async def get_document_by_id(document_id: str):
    doc = await get_document_by_id(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")
    return doc


@router.delete("/documents/{document_id}")
async def delete_document_by_id(document_id: str):
    doc = await get_document_by_id(document_id)
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")

    # Collect all vector_ids for this document's chunks, then delete from FAISS
    chunk_docs = await chunks_collection.find(
        {"document_id": ObjectId(document_id)}, {"vector_id": 1}
    ).to_list(length=None)
    vector_ids = [c["vector_id"] for c in chunk_docs if "vector_id" in c]

    if vector_ids:
        delete_embeddings(vector_ids)

    await delete_document_by_id(document_id)

    return {"message": "Document and associated chunks deleted successfully."}

