from backend.database.mongodb import get_chunks_by_ids


async def build_context(results: list[dict]) -> str:
    vector_ids = [item["index"] for item in results]
    chunks = await get_chunks_by_ids(vector_ids)

    # Sort chunks to match the FAISS ranking order
    id_to_chunk = {c["vector_id"]: c for c in chunks}
    ordered = [id_to_chunk[vid] for vid in vector_ids if vid in id_to_chunk]

    context = ""
    for chunk in ordered:
        context += (
            f"Source: {chunk.get('filename', 'unknown')}\n"
            f"Pages: {chunk.get('page_start')}–{chunk.get('page_end')}\n"
            f"Content: {chunk['text']}\n\n"
        )

    return context.strip()