from fastapi import APIRouter, HTTPException

from backend.knowledge_graph.graph_builder import clear_graph, ingest_document_to_graph
from backend.knowledge_graph.graph_queries import (
    get_all_entities,
    get_all_relationships,
    get_entity_neighborhood,
)

router = APIRouter()


@router.get("/entities")
async def list_entities(entity_type: str | None = None, limit: int = 100) -> dict:
    """List extracted Knowledge Graph entities, optionally filtered by type."""
    entities = get_all_entities(entity_type=entity_type, limit=limit)
    return {"count": len(entities), "entities": entities}


@router.get("/relationships")
async def list_relationships(relation: str | None = None, limit: int = 200) -> dict:
    """List Knowledge Graph relationships with source document references."""
    relationships = get_all_relationships(relation=relation, limit=limit)
    return {"count": len(relationships), "relationships": relationships}


@router.get("/entity/{entity_id:path}")
async def get_entity(entity_id: str, depth: int = 1) -> dict:
    """Return an entity's details, connected neighbors, edges, and related reports."""
    result = get_entity_neighborhood(entity_id, depth=depth)
    if not result:
        raise HTTPException(status_code=404, detail=f"Entity '{entity_id}' not found.")
    return result


@router.post("/build/{document_id}")
async def build_graph_for_document(document_id: str) -> dict:
    """Extract entities/relationships for an ingested document and update the graph."""
    try:
        return await ingest_document_to_graph(document_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc))


@router.delete("/clear")
async def wipe_graph() -> dict:
    """Delete all nodes and edges from the Knowledge Graph."""
    return clear_graph()
