"""Research agent."""

from backend.knowledge_graph.graph_queries import (
    find_entity_connections,
    get_all_entities,
    get_entity_neighborhood,
)


class ResearchAgent:
    """Queries the Knowledge Graph to find connected entities, reports, and timelines."""

    async def run(self, entities: list[str], query: str) -> dict:
        try:
            all_nodes = get_all_entities(limit=500)
            query_lower = query.lower()
            candidate_terms = {e.lower() for e in entities if e}

            matched_nodes: list[dict] = []
            for node in all_nodes:
                if node.get("type") == "document":
                    continue
                name_lower = node["name"].lower()
                if name_lower in candidate_terms or (
                    len(name_lower) > 2 and name_lower in query_lower
                ):
                    matched_nodes.append(node)

            neighborhoods: list[dict] = []
            related_docs: dict[str, dict] = {}
            relationships: list[dict] = []
            timeline_events: list[dict] = []

            for node in matched_nodes[:10]:
                hood = get_entity_neighborhood(node["entity_id"], depth=1)
                if not hood:
                    continue
                neighborhoods.append(hood)
                for doc in hood.get("related_documents", []):
                    related_docs[doc["document_id"]] = doc
                for edge in hood.get("edges", []):
                    relationships.append(edge)
                    if edge.get("relation") == "OCCURRED_ON":
                        timeline_events.append({
                            "event": edge.get("source_name"),
                            "date": edge.get("target_name"),
                            "filename": edge.get("filename"),
                            "page": edge.get("page"),
                        })

            cross_paths: list[list[dict]] = []
            if len(matched_nodes) >= 2:
                path = find_entity_connections(
                    matched_nodes[0]["entity_id"],
                    matched_nodes[1]["entity_id"],
                )
                if path:
                    cross_paths.append(path)

            return {
                "matched_entities": matched_nodes[:10],
                "relationships": relationships[:50],
                "related_documents": list(related_docs.values()),
                "timeline_events": timeline_events,
                "cross_paths": cross_paths,
                "error": None,
            }
        except Exception as exc:
            return {
                "matched_entities": [],
                "relationships": [],
                "related_documents": [],
                "timeline_events": [],
                "cross_paths": [],
                "error": str(exc),
            }
