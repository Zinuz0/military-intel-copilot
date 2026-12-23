"""Computer vision agent."""

from backend.computer_vision.vision_pipeline import (
    analyse_image_pair,
    analyse_single_image,
)
from backend.database.mongodb import get_vision_result


class VisionAgent:
    """Invokes the CV pipeline or loads stored analyses and summarizes findings + uncertainty."""

    async def run(
        self,
        image_path_a: str | None = None,
        image_path_b: str | None = None,
        analysis_id: str | None = None,
    ) -> dict:
        try:
            if analysis_id:
                result = await get_vision_result(analysis_id)
                if not result:
                    return {"error": f"Vision analysis '{analysis_id}' not found."}
                result.pop("_id", None)
            elif image_path_a and image_path_b:
                result = await analyse_image_pair(image_path_a, image_path_b)
            elif image_path_a:
                result = await analyse_single_image(image_path_a)
            else:
                return {"skipped": True, "summary": "No imagery input provided."}

            if result.get("type") == "comparison":
                cr = result.get("change_report", {})
                deltas = result.get("object_count_deltas", {})
                summary = (
                    f"Compared image pair ({result['analysis_id']}): "
                    f"{cr.get('total_changed_regions', 0)} changed regions detected "
                    f"({cr.get('overall_change_pct', 0.0)}% area). "
                    f"Object count deltas: {deltas}."
                )
                uncertainty = cr.get("uncertainty_note", "")
            else:
                counts = result.get("object_counts", {})
                summary = (
                    f"Single-image analysis ({result['analysis_id']}): "
                    f"detected objects {counts}."
                )
                uncertainty = (
                    "Automated object detection and HSV segmentation require "
                    "human analyst verification."
                )

            return {
                "analysis_id": result.get("analysis_id"),
                "type": result.get("type"),
                "summary": summary,
                "uncertainty_note": uncertainty,
                "raw_result": result,
                "error": None,
            }
        except Exception as exc:
            return {"error": str(exc), "summary": "", "uncertainty_note": ""}
