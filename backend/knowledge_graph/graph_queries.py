"""
graph_queries.py
----------------
Read-only query helpers over the NetworkX Knowledge Graph.
Used by /graph/* API endpoints, ResearchAgent, and MCP tools.
"""

import networkx as nx

from backend.knowledge_graph.graph_builder import load_graph


def _serialize_node(node_id: str, attrs: dict) -> dict:
    sources = attrs.get("sources", [])
    return {
        "entity_id": node_id,
        "name": attrs.get("name", node_id),
        "type": attrs.get("type", "unknown"),
        "source_count": len({s.get("document_id") for s in sources if s.get("document_id")}),
        "sources": sources,
    }


def get_all_entities(entity_type: str | None = None, limit: int = 100) -> list[dict]:
    """List entity nodes in the graph, optionally filtered by type."""
    graph = load_graph()
    results: list[dict] = []
    for node_id, attrs in graph.nodes(data=True):
        if entity_type and attrs.get("type") != entity_type:
            continue
        results.append(_serialize_node(node_id, attrs))
        if len(results) >= limit:
            break
    return results


def get_all_relationships(relation: str | None = None, limit: int = 200) -> list[dict]:
    """List directed edges in the graph with source/target labels and provenance."""
    graph = load_graph()
    results: list[dict] = []
    for u, v, data in graph.edges(data=True):
        rel = data.get("relation", "")
        if relation and rel != relation.upper():
            continue
        results.append({
            "source_id": u,
            "source_name": graph.nodes[u].get("name", u),
            "target_id": v,
            "target_name": graph.nodes[v].get("name", v),
            "relation": rel,
            "evidence": data.get("evidence", ""),
            "source_doc_id": data.get("source_doc_id"),
            "filename": data.get("filename"),
            "page": data.get("page"),
        })
        if len(results) >= limit:
            break
    return results


def get_entity_neighborhood(entity_id: str, depth: int = 1) -> dict | None:
    """
    Return the target entity, its connected neighbors up to `depth` hops,
    all connecting edges, and the list of related source documents.
    """
    graph = load_graph()
    if entity_id not in graph:
        return None

    undirected = graph.to_undirected(as_view=True)
    ego = nx.ego_graph(undirected, entity_id, radius=max(1, min(depth, 3)))
    sub_nodes = set(ego.nodes)

    neighbors = [
        _serialize_node(nid, graph.nodes[nid])
        for nid in sub_nodes
        if nid != entity_id
    ]

    edges = [
        {
            "source_id": u,
            "source_name": graph.nodes[u].get("name", u),
            "target_id": v,
            "target_name": graph.nodes[v].get("name", v),
            "relation": data.get("relation", ""),
            "evidence": data.get("evidence", ""),
            "source_doc_id": data.get("source_doc_id"),
            "filename": data.get("filename"),
            "page": data.get("page"),
        }
        for u, v, data in graph.subgraph(sub_nodes).edges(data=True)
    ]

    return {
        "entity": _serialize_node(entity_id, graph.nodes[entity_id]),
        "neighbors": neighbors,
        "edges": edges,
        "related_documents": find_related_documents(entity_id),
    }


def find_related_documents(entity_id: str) -> list[dict]:
    """Return unique documents referencing the given entity."""
    graph = load_graph()
    if entity_id not in graph:
        return []

    seen: dict[str, dict] = {}
    for src in graph.nodes[entity_id].get("sources", []):
        doc_id = src.get("document_id")
        if doc_id and doc_id not in seen:
            seen[doc_id] = {
                "document_id": doc_id,
                "filename": src.get("filename", "unknown"),
            }
    return list(seen.values())


def find_entity_connections(entity_a: str, entity_b: str) -> list[dict]:
    """Find shortest connection path between two entities across reports."""
    graph = load_graph()
    if entity_a not in graph or entity_b not in graph:
        return []

    undirected = graph.to_undirected(as_view=True)
    try:
        path = nx.shortest_path(undirected, source=entity_a, target=entity_b)
    except nx.NetworkXNoPath:
        return []

    return [_serialize_node(nid, graph.nodes[nid]) for nid in path]
