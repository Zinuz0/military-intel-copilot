import os
import tempfile
from fastapi import APIRouter, UploadFile, File, HTTPException

from backend.computer_vision.vision_pipeline import (
    analyse_single_image,
    analyse_image_pair,
)
from backend.database.mongodb import get_vision_result, list_vision_results

router = APIRouter()

ALLOWED_EXTENSIONS = (".jpg", ".jpeg", ".png", ".tif", ".tiff")
MAX_IMAGE_BYTES = 20 * 1024 * 1024  # 20 MB


async def _validate_and_save_temp(upload: UploadFile) -> str:
    if not upload.filename or not upload.filename.lower().endswith(ALLOWED_EXTENSIONS):
        raise HTTPException(
            status_code=400,
            detail=f"Invalid image type. Allowed: {', '.join(ALLOWED_EXTENSIONS)}",
        )

    content = await upload.read()
    if not content:
        raise HTTPException(status_code=400, detail="Uploaded image is empty.")
    if len(content) > MAX_IMAGE_BYTES:
        raise HTTPException(
            status_code=400,
            detail="Image too large. Maximum size allowed is 20 MB.",
        )

    ext = os.path.splitext(upload.filename)[1].lower()
    with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tmp:
        tmp.write(content)
        return tmp.name


@router.post("/upload")
async def upload_image(file: UploadFile = File(...)) -> dict:
    """Upload a single satellite image for object detection and segmentation."""
    temp_path = None
    try:
        temp_path = await _validate_and_save_temp(file)
        return await analyse_single_image(temp_path)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)


@router.post("/compare")
async def compare_images(
    before: UploadFile = File(...),
    after: UploadFile = File(...),
) -> dict:
    """Compare two satellite images (before and after) to detect changes."""
    temp_a = None
    temp_b = None
    try:
        temp_a = await _validate_and_save_temp(before)
        temp_b = await _validate_and_save_temp(after)
        return await analyse_image_pair(temp_a, temp_b)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    finally:
        for path in (temp_a, temp_b):
            if path and os.path.exists(path):
                os.remove(path)


@router.get("/results")
async def get_all_results(limit: int = 20) -> list[dict]:
    """List recent vision analysis results."""
    return await list_vision_results(limit=limit)


@router.get("/results/{analysis_id}")
async def get_result(analysis_id: str) -> dict:
    """Retrieve a stored vision analysis result by analysis_id."""
    result = await get_vision_result(analysis_id)
    if not result:
        raise HTTPException(status_code=404, detail="Analysis result not found.")
    result.pop("_id", None)
    return result
