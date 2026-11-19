from fastapi import APIRouter, UploadFile, File, HTTPException
import tempfile
import os

from backend.ingestion.pdf_extractor import extract_text_from_pdf
from backend.ingestion.text_cleaner import clean_text
from backend.ingestion.chunking import chunking_text
from backend.ingestion.embedding_service import generate_embeddings
from backend.database.vector_store import store_embeddings

router = APIRouter()

@router.post("/upload")
async def upload_document(file: UploadFile = File(...)):
    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Invalid file type. Only PDF files are allowed.")

    content = await file.read() # read the contents of the uploaded file asynchronously and store it in the content variable. This allows us to process the file's data without blocking the execution of other tasks.

    if not content or len(content) > 2 * 1024 * 1024:  # Check if the file is empty or larger than 2MB
        raise HTTPException(status_code=400, detail="File is empty or too large. Maximum size allowed is 2MB.")

    temp_path = None

    try:
        with tempfile.NamedTemporaryFile(
            suffix=".pdf", delete=False
        ) as temp_file:
            temp_file.write(content)
            temp_path = temp_file.name

            pages = extract_text_from_pdf(temp_path)

            text = "\n".join(
                clean_text(page["text"]) for page in pages
            )

            chunks = chunking_text(text)

            embeddings = generate_embeddings(chunks)

            store_embeddings(embeddings)

            return {
                "message": "Document uploaded and processed successfully.",
                "pages": len(pages),
                "chunks": len(chunks)
            }

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)