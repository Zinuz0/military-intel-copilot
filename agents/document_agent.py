"""Document analysis agent."""

from bson import ObjectId

from backend.database.mongodb import (
    chunks_collection,
    get_chunks_by_ids,
    get_document_by_id,
)
from backend.rag.context_builder import build_context
from backend.rag.generator import generate_answer
from backend.rag.retriever import retrieve_chunks


def _collect_citations_and_entities(chunks: list[dict]) -> tuple[list[dict], list[str]]:
    """Extract unique citations and entity names from MongoDB chunk records."""
    citations: list[dict] = []
    seen_cites: set[tuple] = set()
    entity_names: set[str] = set()

    for chunk in chunks:
        cite_key = (
            chunk.get("filename"),
            chunk.get("page_start"),
            chunk.get("page_end"),
        )
        if cite_key not in seen_cites:
            seen_cites.add(cite_key)
            citations.append({
                "document_id": str(chunk.get("document_id", "")),
                "filename": chunk.get("filename", "unknown"),
                "page_start": chunk.get("page_start"),
                "page_end": chunk.get("page_end"),
            })

        entities = chunk.get("entities") or {}
        for key in ("locations", "organizations", "persons", "dates"):
            for val in entities.get(key, []):
                if val:
                    entity_names.add(val)

    return citations, sorted(entity_names)


class DocumentAgent:
    """Searches uploaded intelligence reports, summarizes findings, and surfaces entities."""

    async def run(
        self,
        query: str,
        document_ids: list[str] | None = None,
        k: int = 5,
        min_score: float = 0.3,
    ) -> dict:
        try:
            search_k = k * 3 if document_ids else k
            results = await retrieve_chunks(query, k=search_k, min_score=min_score)
            if not results:
                return {
                    "summary": "No relevant document chunks matched the query.",
                    "citations": [],
                    "entities": [],
                    "chunks_used": 0,
                    "error": None,
                }

            vector_ids = [item["index"] for item in results]
            chunks = await get_chunks_by_ids(vector_ids)

            if document_ids:
                allowed = set(document_ids)
                chunks = [c for c in chunks if str(c.get("document_id")) in allowed]
                allowed_vids = {c["vector_id"] for c in chunks}
                results = [r for r in results if r["index"] in allowed_vids][:k]
                chunks = chunks[:k]

            if not results or not chunks:
                return {
                    "summary": "No matching chunks found in the specified documents.",
                    "citations": [],
                    "entities": [],
                    "chunks_used": 0,
                    "error": None,
                }

            context = await build_context(results)
            summary = await generate_answer(query, context)
            citations, entities = _collect_citations_and_entities(chunks)

            return {
                "summary": summary,
                "citations": citations,
                "entities": entities,
                "chunks_used": len(chunks),
                "error": None,
            }
        except Exception as exc:
            return {
                "summary": "",
                "citations": [],
                "entities": [],
                "chunks_used": 0,
                "error": str(exc),
            }

    async def summarize_document(self, document_id: str) -> dict:
        """Summarize a specific uploaded document using all of its stored chunks."""
        doc = await get_document_by_id(document_id)
        if not doc:
            return {"error": f"Document '{document_id}' not found."}

        chunks = await chunks_collection.find(
            {"document_id": ObjectId(document_id)}
        ).sort("chunk_index", 1).to_list(length=None)

        if not chunks:
            return {
                "document_id": document_id,
                "filename": doc.get("filename"),
                "summary": "Document has no indexed text chunks.",
                "citations": [],
                "entities": [],
            }

        context_parts = [
            f"Source: {c.get('filename', 'unknown')}\n"
            f"Pages: {c.get('page_start')}–{c.get('page_end')}\n"
            f"Content: {c['text']}"
            for c in chunks[:12]
        ]
        context = "\n\n".join(context_parts)
        summary = await generate_answer(
            f"Provide a concise, factual intelligence summary of {doc.get('filename')}.",
            context,
        )
        citations, entities = _collect_citations_and_entities(chunks)

        return {
            "document_id": document_id,
            "filename": doc.get("filename"),
            "total_pages": doc.get("total_pages"),
            "summary": summary,
            "citations": citations,
            "entities": entities,
        }
