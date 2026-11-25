from pymongo import AsyncMongoClient
from pymongo import MongoClient
from bson import ObjectId
import os
from dotenv import load_dotenv

load_dotenv()

client = AsyncMongoClient(os.getenv("MONGODB_URI"))

db = client["military_intelligence"] 

documents = db["documents"]
chunks_collection = db["chunks"]

async def save_document(filename, pages, chunks):
    document =  {
        "filename": filename,
        "total_pages": len(pages),
        "status": "processed",
    }

    result = await documents.insert_one(document)
    document_id = result.inserted_id

    chunk_records = []

    for i, chunk in enumerate(chunks):
        chunk_records.append({
            "document_id": document_id,
            "chunk_index": i,
            "text": chunk,
        })

    if chunk_records:
        await chunks_collection.insert_many(chunk_records)
        
    return document_id


async def get_chunks_by_indices(indices):
    cursor = await chunks_collection.find({"vector_id": {"$in": indices}}).to_list(length=None)
    return cursor