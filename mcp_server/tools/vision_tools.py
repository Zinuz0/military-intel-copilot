"""MCP tools for satellite imagery computer vision analysis."""

import os
from mcp.server.fastmcp import FastMCP

from backend.computer_vision.vision_pipeline import (
    analyse_image_pair,
    analyse_single_image,
)


def register_vision_tools(mcp: FastMCP) -> None:
    """Register satellite imagery CV MCP tools on the FastMCP server."""

    @mcp.tool()
    async def analyze_satellite_images(
        image_path_a: str, image_path_b: str | None = None
    ) -> dict:
        """
        Analyze a single satellite image (object detection + land-cover segmentation)
        or compare two satellite image dates for infrastructure/land-cover changes.
        """
        if not os.path.exists(image_path_a):
            return {"error": f"Image not found: {image_path_a}"}

        if image_path_b:
            if not os.path.exists(image_path_b):
                return {"error": f"Second image not found: {image_path_b}"}
            return await analyse_image_pair(image_path_a, image_path_b)

        return await analyse_single_image(image_path_a)
