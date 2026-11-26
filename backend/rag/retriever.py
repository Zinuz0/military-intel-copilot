import asyncio
import numpy as np
from backend.ingestion.embedding_service import model
from backend.database.vector_store import index

async def retrieve_chunks(query: str, k: int = 5, min_score: float = 0.3):
    # 1. Offload embedding generation to a thread so it doesn't block
    query_embedding = await asyncio.to_thread(
        model.encode,
        [query],
        normalize_embeddings=True
    )
    

    query_embedding = np.asarray(query_embedding, dtype="float32")

    # 2. Await the FAISS search in a background thread
    distances, indices = await asyncio.to_thread(
        index.search, 
        query_embedding, 
        k
    )

    # 3. Iterate over the first query's results (distances[0], indices[0])
    # IndexFlatIP with normalized vectors returns cosine similarity in [-1, 1].
    # min_score filters out low-relevance chunks.
    return [
        {
            "index": int(idx),
            "similarity": float(score)
        }
        for score, idx in zip(distances[0], indices[0])
        if idx != -1 and float(score) >= min_score
    ]
