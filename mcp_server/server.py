"""Model Context Protocol server entry point (FastMCP)."""

import os
from mcp.server.fastmcp import FastMCP

from mcp_server.tools.document_tools import register_document_tools
from mcp_server.tools.graph_tools import register_graph_tools
from mcp_server.tools.report_tools import register_report_tools
from mcp_server.tools.vision_tools import register_vision_tools

mcp = FastMCP("military-intelligence-copilot")

register_document_tools(mcp)
register_graph_tools(mcp)
register_vision_tools(mcp)
register_report_tools(mcp)


def main() -> None:
    """Start the MCP server (STDIO by default; configurable via MCP_TRANSPORT)."""
    transport = os.getenv("MCP_TRANSPORT", "stdio")
    mcp.run(transport=transport)


if __name__ == "__main__":
    main()
