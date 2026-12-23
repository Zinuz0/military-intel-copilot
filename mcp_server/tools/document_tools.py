"""MCP tools for document search, summarization, and entity extraction."""

from mcp.server.fastmcp import FastMCP

from agents.document_agent import DocumentAgent
from backend.database.mongodb import get_chunks_by_ids
from backend.ingestion.metadata import extract_entities_from_text
from backend.rag.retriever import retrieve_chunks

_doc_agent = DocumentAgent()


def register_document_tools(mcp: FastMCP) -> None:
    """Register document-related MCP tools on the FastMCP server."""

    @mcp.tool()
    async def search_reports(
        query: str, k: int = 5, min_score: float = 0.3
    ) -> dict:
        """
        Semantically search uploaded intelligence reports and return matching
        chunks with similarity scores and source page citations.
        """
        if not query.strip():
            return {"error": "Query must not be empty.", "results": []}

        hits = await retrieve_chunks(query, k=k, min_score=min_score)
        if not hits:
            return {"query": query, "count": 0, "results": []}

        chunks = await get_chunks_by_ids([h["index"] for h in hits])
        score_map = {h["index"]: h["similarity"] for h in hits}

        results = [
            {
                "filename": c.get("filename"),
                "page_start": c.get("page_start"),
                "page_end": c.get("page_end"),
                "similarity": round(score_map.get(c["vector_id"], 0.0), 4),
                "text": c.get("text", ""),
            }
            for c in chunks
        ]
        results.sort(key=lambda r: r["similarity"], reverse=True)
        return {"query": query, "count": len(results), "results": results}

    @mcp.tool()
    async def summarize_report(document_id: str) -> dict:
        """
        Generate a grounded intelligence summary for a specific uploaded
        document by its MongoDB document_id.
        """
        if not document_id.strip():
            return {"error": "document_id must not be empty."}
        return await _doc_agent.summarize_document(document_id)

    @mcp.tool()
    def extract_entities(text: str) -> dict:
        """
        Extract dates, locations, coordinates, organizations, and persons
        from a raw text excerpt using spaCy NER and regex patterns.
        """
        if not text.strip():
            return {"error": "text must not be empty."}
        return extract_entities_from_text(text).model_dump()
