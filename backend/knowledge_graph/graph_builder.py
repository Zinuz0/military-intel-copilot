"""
graph_builder.py
----------------
Manages the in-memory NetworkX MultiDiGraph and persists it to disk as JSON.
Provides ingestion from MongoDB documents/chunks and clean removal on delete.
"""

import json
import os
from bson import ObjectId
import networkx as nx

from backend.database.mongodb import chunks_collection, get_document_by_id
from backend.knowledge_graph.entity_extractor import (
    deduplicate_entities,
    extract_graph_entities,
)
from backend.knowledge_graph.relationship_extractor import (
    build_document_mention_edges,
    extract_semantic_relationships,
)

GRAPH_PATH = os.getenv("KNOWLEDGE_GRAPH_PATH", "data/knowledge_graph.json")

_graph: nx.MultiDiGraph | None = None


def load_graph(path: str | None = None) -> nx.MultiDiGraph:
    """Load the persisted NetworkX graph from disk, or initialize a new one."""
    global _graph
    if _graph is not None and path is None:
        return _graph

    resolved = path or GRAPH_PATH
    if os.path.exists(resolved):
        with open(resolved, "r", encoding="utf-8") as f:
            data = json.load(f)
        graph = nx.node_link_graph(data, directed=True, multigraph=True)
    else:
        graph = nx.MultiDiGraph()

    if path is None:
        _graph = graph
    return graph


def save_graph(graph: nx.MultiDiGraph | None = None, path: str | None = None) -> None:
    """Persist the NetworkX graph to disk in node-link JSON format."""
    target = graph or load_graph()
    resolved = path or GRAPH_PATH
    parent = os.path.dirname(resolved)
    if parent:
        os.makedirs(parent, exist_ok=True)

    data = nx.node_link_data(target)
    with open(resolved, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, default=str)


def _upsert_entity_node(graph: nx.MultiDiGraph, entity: dict) -> bool:
    """Insert or merge an entity node; returns True if newly created."""
    eid = entity["entity_id"]
    if eid not in graph:
        graph.add_node(
            eid,
            name=entity["name"],
            type=entity["type"],
            sources=list(entity.get("sources", [])),
        )
        return True

    existing_sources = graph.nodes[eid].setdefault("sources", [])
    for src in entity.get("sources", []):
        if src not in existing_sources:
            existing_sources.append(src)
    return False


def _add_edge_if_new(graph: nx.MultiDiGraph, edge: dict) -> bool:
    """Add a directed edge if an identical (source, target, relation, doc_id) doesn't exist."""
    src = edge["source_id"]
    tgt = edge["target_id"]
    rel = edge["relation"]
    doc_id = edge["source_doc_id"]

    if graph.has_edge(src, tgt):
        for _, data in graph[src][tgt].items():
            if data.get("relation") == rel and data.get("source_doc_id") == doc_id:
                return False

    graph.add_edge(
        src,
        tgt,
        relation=rel,
        evidence=edge.get("evidence", ""),
        source_doc_id=doc_id,
        filename=edge.get("filename", ""),
        page=edge.get("page"),
    )
    return True


async def ingest_document_to_graph(document_id: str) -> dict:
    """
    Fetch an ingested document and its chunks from MongoDB, extract entities
    and relationships, update the NetworkX graph, and persist to disk.
    """
    doc = await get_document_by_id(document_id)
    if not doc:
        raise ValueError(f"Document '{document_id}' not found in MongoDB.")

    filename = doc["filename"]
    chunks = await chunks_collection.find(
        {"document_id": ObjectId(document_id)}
    ).to_list(length=None)

    graph = load_graph()
    nodes_added = 0
    edges_added = 0

    doc_node_id = f"doc:{document_id}"
    if doc_node_id not in graph:
        graph.add_node(
            doc_node_id,
            name=filename,
            type="document",
            document_id=document_id,
            total_pages=doc.get("total_pages"),
            sources=[{"document_id": document_id, "filename": filename, "page": None}],
        )
        nodes_added += 1

    all_doc_entities: list[dict] = []
    all_edges: list[dict] = []

    for chunk in chunks:
        page = chunk.get("page_start")
        text = chunk.get("text", "")
        chunk_entities = await extract_graph_entities(text, document_id, filename, page)
        all_doc_entities.extend(chunk_entities)

        mention_edges = build_document_mention_edges(
            document_id, filename, chunk_entities, page
        )
        semantic_edges = await extract_semantic_relationships(
            text, chunk_entities, document_id, filename, page
        )
        all_edges.extend(mention_edges)
        all_edges.extend(semantic_edges)

    for entity in deduplicate_entities(all_doc_entities):
        if _upsert_entity_node(graph, entity):
            nodes_added += 1

    for edge in all_edges:
        if edge["source_id"] in graph and edge["target_id"] in graph:
            if _add_edge_if_new(graph, edge):
                edges_added += 1

    save_graph(graph)

    return {
        "document_id": document_id,
        "filename": filename,
        "nodes_added": nodes_added,
        "edges_added": edges_added,
        "total_nodes": graph.number_of_nodes(),
        "total_edges": graph.number_of_edges(),
    }


def remove_document_from_graph(document_id: str) -> dict:
    """
    Remove a document node, its edges, and prune any orphan entity nodes.
    """
    graph = load_graph()
    edges_to_remove = [
        (u, v, k)
        for u, v, k, data in graph.edges(keys=True, data=True)
        if data.get("source_doc_id") == document_id
    ]
    for u, v, k in edges_to_remove:
        graph.remove_edge(u, v, key=k)

    doc_node_id = f"doc:{document_id}"
    if doc_node_id in graph:
        graph.remove_node(doc_node_id)

    for node_id in list(graph.nodes):
        sources = graph.nodes[node_id].get("sources", [])
        graph.nodes[node_id]["sources"] = [
            s for s in sources if s.get("document_id") != document_id
        ]
        if graph.degree(node_id) == 0:
            graph.remove_node(node_id)

    save_graph(graph)
    return {
        "document_id": document_id,
        "edges_removed": len(edges_to_remove),
        "total_nodes": graph.number_of_nodes(),
        "total_edges": graph.number_of_edges(),
    }


def clear_graph() -> dict:
    """Clear all nodes and edges from memory and disk."""
    global _graph
    _graph = nx.MultiDiGraph()
    if os.path.exists(GRAPH_PATH):
        os.remove(GRAPH_PATH)
    return {"message": "Knowledge graph cleared.", "total_nodes": 0, "total_edges": 0}
