from motor.motor_asyncio import AsyncIOMotorClient
from bson import ObjectId
import os
from dotenv import load_dotenv
from datetime import datetime, timezone
from backend.database.schemas import ExtractedEntities
from backend.ingestion.metadata import extract_document_metadata, extract_chunk_entities

load_dotenv()

client = AsyncIOMotorClient(os.getenv("MONGODB_URI", "mongodb://localhost:27017"))

db = client["military_intelligence"]

documents = db["documents"]
chunks_collection = db["chunks"]
vision_results = db["vision_results"]
reports_collection = db["reports"]


async def save_document(
    filename: str,
    content_hash: str,
    pages: list,
    chunks: list[dict],
    vector_ids: list[int],
) -> ObjectId:

    doc_metadata: ExtractedEntities = extract_document_metadata(pages)

    document = {
        "filename": filename,
        "content_hash": content_hash,
        "total_pages": len(pages),
        "total_chunks": len(chunks),
        "status": "processed",
        "metadata": doc_metadata.model_dump(),
        "created_at": datetime.now(timezone.utc),
    }
    result = await documents.insert_one(document)
    document_id = result.inserted_id

    # Chunk records: NER per chunk for Knowledge Graph use later
    chunk_records = []
    for i, (chunk, vector_id) in enumerate(zip(chunks, vector_ids)):
        chunk_entities: ExtractedEntities = extract_chunk_entities(chunk["text"])
        chunk_records.append({
            "chunk_id": f"{document_id}_{i}",
            "vector_id": vector_id,
            "document_id": document_id,
            "filename": filename,
            "page_start": chunk.get("page"),
            "page_end": chunk.get("page"),
            "chunk_index": chunk.get("chunk_index", i),
            "text": chunk["text"],
            "entities": chunk_entities.model_dump(),
            "embedding_model": "all-MiniLM-L6-v2",
            "created_at": datetime.now(timezone.utc),
        })

    if chunk_records:
        await chunks_collection.insert_many(chunk_records)

    return document_id


async def get_all_documents() -> list:
    cursor = documents.find({}, {"content_hash": 0})
    docs = await cursor.to_list(length=None)
    for d in docs:
        d["_id"] = str(d["_id"])
    return docs


async def get_document_by_id(document_id: str) -> dict | None:
    try:
        doc = await documents.find_one({"_id": ObjectId(document_id)})
        if doc:
            doc["_id"] = str(doc["_id"])
        return doc
    except Exception:
        return None


async def delete_document_by_id(document_id: str) -> None:
    oid = ObjectId(document_id)
    await chunks_collection.delete_many({"document_id": oid})
    await documents.delete_one({"_id": oid})


async def get_chunks_by_ids(vector_ids: list[int]) -> list:
    return await chunks_collection.find({"vector_id": {"$in": vector_ids}}).to_list(length=None)


async def save_vision_result(result: dict) -> str:
    await vision_results.insert_one(dict(result))
    return result["analysis_id"]


async def get_vision_result(analysis_id: str) -> dict | None:
    return await vision_results.find_one({"analysis_id": analysis_id})


async def list_vision_results(limit: int = 20) -> list:
    return (
        await vision_results.find({}, {"_id": 0})
        .sort("created_at", -1)
        .limit(limit)
        .to_list(length=None)
    )


async def save_report(report: dict) -> str:
    await reports_collection.insert_one(dict(report))
    return report["report_id"]


async def get_report(report_id: str) -> dict | None:
    return await reports_collection.find_one({"report_id": report_id})


async def list_reports(limit: int = 20) -> list:
    return (
        await reports_collection.find({}, {"_id": 0})
        .sort("created_at", -1)
        .limit(limit)
        .to_list(length=None)
    )


async def approve_report(report_id: str, reviewer_notes: str = "") -> dict | None:
    await reports_collection.update_one(
        {"report_id": report_id},
        {
            "$set": {
                "status": "approved",
                "reviewer_notes": reviewer_notes,
                "approved_at": datetime.now(timezone.utc).isoformat(),
            }
        },
    )
    return await get_report(report_id)