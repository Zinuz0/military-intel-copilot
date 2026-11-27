"""
change_detection.py
-------------------
Compares two satellite images of the same scene taken at different times
using pixel differencing, contour extraction, and land-cover segment deltas.
"""

import cv2
import numpy as np


UNCERTAINTY_NOTE = (
    "Visual differences identified by automated pixel differencing may reflect "
    "lighting, cloud cover, seasonal variation, or sensor angle rather than "
    "confirmed real-world infrastructure changes. Human analyst review is required."
)


def align_images(
    image_a: np.ndarray, image_b: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """Ensure image_b matches image_a's (H, W) resolution before differencing."""
    h_a, w_a = image_a.shape[:2]
    h_b, w_b = image_b.shape[:2]
    if (h_a, w_a) != (h_b, w_b):
        image_b = cv2.resize(image_b, (w_a, h_a), interpolation=cv2.INTER_AREA)
    return image_a, image_b


def compute_pixel_diff(
    image_a: np.ndarray,
    image_b: np.ndarray,
    blur_kernel: int = 5,
    threshold: int = 30,
) -> tuple[np.ndarray, np.ndarray]:
    """
    Convert both images to grayscale, blur to suppress sensor noise,
    compute absolute difference, and threshold into a binary change mask.
    Returns (binary_mask, gray_diff).
    """
    gray_a = (
        cv2.cvtColor(image_a, cv2.COLOR_BGR2GRAY)
        if len(image_a.shape) == 3
        else image_a
    )
    gray_b = (
        cv2.cvtColor(image_b, cv2.COLOR_BGR2GRAY)
        if len(image_b.shape) == 3
        else image_b
    )

    k = blur_kernel if blur_kernel % 2 == 1 else blur_kernel + 1
    blur_a = cv2.GaussianBlur(gray_a, (k, k), 0)
    blur_b = cv2.GaussianBlur(gray_b, (k, k), 0)

    gray_diff = cv2.absdiff(blur_a, blur_b)
    _, binary_mask = cv2.threshold(gray_diff, threshold, 255, cv2.THRESH_BINARY)

    # Morphological opening + closing to clean isolated noise pixels
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
    binary_mask = cv2.morphologyEx(binary_mask, cv2.MORPH_OPEN, kernel)
    binary_mask = cv2.morphologyEx(binary_mask, cv2.MORPH_CLOSE, kernel)

    return binary_mask, gray_diff


def extract_change_contours(
    diff_mask: np.ndarray,
    gray_diff: np.ndarray,
    min_area_px: int = 500,
) -> list[dict]:
    """
    Find contours in the binary diff mask and discard small noise regions.
    Returns a list of changed-region dicts sorted by area descending.
    """
    contours, _ = cv2.findContours(
        diff_mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
    )

    regions: list[dict] = []
    for contour in contours:
        area = cv2.contourArea(contour)
        if area < min_area_px:
            continue

        x, y, w, h = cv2.boundingRect(contour)
        roi_diff = gray_diff[y : y + h, x : x + w]
        mean_intensity = float(np.mean(roi_diff) / 255.0) if roi_diff.size else 0.0

        regions.append({
            "bbox": {"x1": int(x), "y1": int(y), "x2": int(x + w), "y2": int(y + h)},
            "area_px": int(area),
            "centroid": {"x": int(x + w // 2), "y": int(y + h // 2)},
            "change_intensity": round(mean_intensity, 4),
        })

    regions.sort(key=lambda r: r["area_px"], reverse=True)
    return regions


def annotate_changes(
    image_b: np.ndarray, changed_regions: list[dict]
) -> np.ndarray:
    """Draw red bounding boxes on image_b highlighting detected change regions."""
    annotated = image_b.copy()
    for idx, region in enumerate(changed_regions, start=1):
        bbox = region["bbox"]
        label = f"Change #{idx} ({region['change_intensity']:.2f})"
        cv2.rectangle(
            annotated,
            (bbox["x1"], bbox["y1"]),
            (bbox["x2"], bbox["y2"]),
            (0, 0, 255),
            2,
        )
        cv2.putText(
            annotated,
            label,
            (bbox["x1"], max(bbox["y1"] - 8, 12)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (0, 0, 255),
            2,
        )
    return annotated


def build_change_report(
    image_a: np.ndarray,
    image_b: np.ndarray,
    changed_regions: list[dict],
    segments_a: list[dict],
    segments_b: list[dict],
) -> dict:
    """
    Assemble the structured change-detection report:
    - changed_regions from contour analysis
    - segment_deltas (per-category area_pct change)
    - overall_change_pct
    - uncertainty_note
    """
    total_pixels = image_a.shape[0] * image_a.shape[1]
    changed_pixels = sum(r["area_px"] for r in changed_regions)
    overall_change_pct = (
        round(min((changed_pixels / total_pixels) * 100, 100.0), 2)
        if total_pixels > 0
        else 0.0
    )

    stats_a = {s["category"]: s["area_pct"] for s in segments_a}
    stats_b = {s["category"]: s["area_pct"] for s in segments_b}
    all_cats = sorted(set(stats_a.keys()) | set(stats_b.keys()))

    segment_deltas = [
        {
            "category": cat,
            "before_pct": stats_a.get(cat, 0.0),
            "after_pct": stats_b.get(cat, 0.0),
            "delta_pct": round(stats_b.get(cat, 0.0) - stats_a.get(cat, 0.0), 2),
        }
        for cat in all_cats
    ]

    return {
        "changed_regions": changed_regions,
        "total_changed_regions": len(changed_regions),
        "overall_change_pct": overall_change_pct,
        "segment_deltas": segment_deltas,
        "uncertainty_note": UNCERTAINTY_NOTE,
    }
