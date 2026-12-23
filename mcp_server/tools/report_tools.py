"""MCP tools for multi-agent intelligence brief generation."""

from mcp.server.fastmcp import FastMCP

from agents.orchestrator import run_intelligence_workflow


def register_report_tools(mcp: FastMCP) -> None:
    """Register intelligence brief generation MCP tools on the FastMCP server."""

    @mcp.tool()
    async def generate_intelligence_brief(
        query: str,
        document_ids: list[str] | None = None,
        vision_analysis_id: str | None = None,
    ) -> dict:
        """
        Orchestrate Document, Vision, Research, and Report agents via LangGraph
        to produce an evidence-backed intelligence brief flagged for human review.
        """
        if not query.strip():
            return {"error": "query must not be empty."}

        return await run_intelligence_workflow(
            query=query,
            document_ids=document_ids,
            vision_analysis_id=vision_analysis_id,
        )
