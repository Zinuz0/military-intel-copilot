"""MCP tools for Knowledge Graph entity and event lookup."""

from mcp.server.fastmcp import FastMCP

from backend.knowledge_graph.graph_queries import (
    get_all_entities,
    get_entity_neighborhood,
)


def register_graph_tools(mcp: FastMCP) -> None:
    """Register Knowledge Graph MCP tools on the FastMCP server."""

    @mcp.tool()
    def find_related_events(entity_name: str, depth: int = 1) -> dict:
        """
        Search the Knowledge Graph for an entity by name and return its
        connected events, relationships, and related source reports.
        """
        if not entity_name.strip():
            return {"error": "entity_name must not be empty.", "matches": []}

        target = entity_name.strip().lower()
        nodes = get_all_entities(limit=500)
        matched = [n for n in nodes if target in n["name"].lower()]

        if not matched:
            return {"entity_name": entity_name, "matches": []}

        neighborhoods = []
        for node in matched[:5]:
            hood = get_entity_neighborhood(node["entity_id"], depth=depth)
            if hood:
                neighborhoods.append(hood)

        return {"entity_name": entity_name, "matches": neighborhoods}
