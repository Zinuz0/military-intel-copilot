"""
segmentation.py
---------------
Applies HSV colour-range segmentation to classify satellite image pixels
into land-cover categories: vegetation, water, urban, bare_ground, and unknown.
"""

import cv2
import numpy as np

CATEGORY_IDS: dict[str, int] = {
    "unknown": 0,
    "vegetation": 1,
    "water": 2,
    "urban": 3,
    "bare_ground": 4,
}

# HSV ranges (OpenCV scale: H in [0, 179], S in [0, 255], V in [0, 255])
COLOR_RANGES: dict[str, tuple[tuple[int, int, int], tuple[int, int, int]]] = {
    "vegetation": ((35, 40, 40), (85, 255, 255)),
    "water": ((90, 50, 50), (130, 255, 255)),
    "urban": ((0, 0, 50), (180, 50, 255)),
    "bare_ground": ((10, 50, 50), (30, 255, 255)),
}

# BGR colours for visualization overlay
CATEGORY_COLORS: dict[str, tuple[int, int, int]] = {
    "vegetation": (0, 255, 0),      # Green
    "water": (255, 0, 0),           # Blue
    "urban": (128, 128, 128),       # Gray
    "bare_ground": (0, 200, 255),   # Yellow/Tan
    "unknown": (0, 0, 0),           # Black
}


def _ensure_uint8_bgr(image_array: np.ndarray) -> np.ndarray:
    """Convert normalized float images to uint8 BGR if needed."""
    if image_array.dtype != np.uint8:
        return (np.clip(image_array, 0.0, 1.0) * 255).astype(np.uint8)
    return image_array


def segment_image(image_array: np.ndarray) -> dict:
    """
    Apply colour-range segmentation to classify image regions into categories:
    vegetation, water, urban, bare_ground, and unknown.
    Returns label mask, per-category binary masks, region statistics, and annotated image.
    """
    image_uint8 = _ensure_uint8_bgr(image_array)
    image_hsv = cv2.cvtColor(image_uint8, cv2.COLOR_BGR2HSV)

    height, width = image_uint8.shape[:2]
    segment_mask = np.zeros((height, width), dtype=np.uint8)
    masks: dict[str, np.ndarray] = {}

    for category, (lower, upper) in COLOR_RANGES.items():
        raw_mask = cv2.inRange(
            image_hsv,
            np.array(lower, dtype=np.uint8),
            np.array(upper, dtype=np.uint8),
        )
        # Assign only unassigned pixels so categories remain mutually exclusive
        unassigned = segment_mask == CATEGORY_IDS["unknown"]
        category_mask = np.where((raw_mask > 0) & unassigned, 255, 0).astype(np.uint8)
        segment_mask[category_mask > 0] = CATEGORY_IDS[category]
        masks[category] = category_mask

    masks["unknown"] = np.where(
        segment_mask == CATEGORY_IDS["unknown"], 255, 0
    ).astype(np.uint8)

    categories = list(CATEGORY_IDS.keys())
    region_stats = compute_region_statistics(segment_mask, categories)
    annotated = annotate_segments(image_uint8, segment_mask)

    return {
        "segment_mask": segment_mask,
        "masks": masks,
        "region_stats": region_stats,
        "annotated_array": annotated,
    }


def compute_region_statistics(
    segment_mask: np.ndarray, categories: list[str]
) -> list[dict]:
    """
    For each category, compute pixel count, percentage of total image area,
    and overall bounding box of the category region.
    Returns: [ { category, pixel_count, area_pct, bbox }, ... ]
    """
    total_pixels = segment_mask.size
    if total_pixels == 0:
        return []

    statistics = []
    for category in categories:
        cat_id = CATEGORY_IDS.get(category)
        if cat_id is None:
            continue

        category_mask = (segment_mask == cat_id).astype(np.uint8)
        pixel_count = cv2.countNonZero(category_mask)
        area_pct = round((pixel_count / total_pixels) * 100, 2)

        if pixel_count > 0:
            x, y, w, h = cv2.boundingRect(category_mask)
            bbox = {"x1": int(x), "y1": int(y), "x2": int(x + w), "y2": int(y + h)}
        else:
            bbox = None

        statistics.append({
            "category": category,
            "pixel_count": int(pixel_count),
            "area_pct": area_pct,
            "bbox": bbox,
        })

    return statistics


def annotate_segments(
    image_array: np.ndarray, segment_mask: np.ndarray, alpha: float = 0.4
) -> np.ndarray:
    """
    Overlay a semi-transparent colour-coded segment mask on the image.
    Returns the annotated BGR uint8 image array.
    """
    base = _ensure_uint8_bgr(image_array).copy()
    overlay = base.copy()

    for category, color in CATEGORY_COLORS.items():
        if category == "unknown":
            continue
        cat_id = CATEGORY_IDS[category]
        overlay[segment_mask == cat_id] = color

    return cv2.addWeighted(overlay, alpha, base, 1 - alpha, 0)
