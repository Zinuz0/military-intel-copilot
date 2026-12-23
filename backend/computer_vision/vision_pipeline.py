"""
vision_pipeline.py
------------------
Orchestrates single-image analysis and two-image comparison flows,
saves annotated output images, and persists results to MongoDB.
"""

import asyncio
import os
import uuid
from datetime import datetime, timezone

import cv2
import numpy as np

from backend.computer_vision.image_processor import load_and_preprocess
from backend.computer_vision.object_detection import (
    run_detection,
    count_detections,
    annotate_image,
)
from backend.computer_vision.segmentation import segment_image
from backend.computer_vision.change_detection import (
    align_images,
    compute_pixel_diff,
    extract_change_contours,
    annotate_changes,
    build_change_report,
)
from backend.database.mongodb import save_vision_result

OUTPUT_DIR = os.getenv("VISION_OUTPUT_DIR", "data/vision_outputs")


def save_annotated_image(
    image_array: np.ndarray, analysis_id: str, suffix: str
) -> str:
    """Save an annotated BGR image array to disk and return its path."""
    os.makedirs(OUTPUT_DIR, exist_ok=True)
    path = os.path.join(OUTPUT_DIR, f"{analysis_id}_{suffix}.png")
    cv2.imwrite(path, image_array)
    return path


def _run_single_sync(image_path: str, analysis_id: str) -> dict:
    preprocessed = load_and_preprocess(image_path)
    image_array = preprocessed["array"]

    detections = run_detection(image_array)
    object_counts = count_detections(detections)
    annotated_det = annotate_image(image_array, detections)

    seg_result = segment_image(image_array)

    det_path = save_annotated_image(annotated_det, analysis_id, "detections")
    seg_path = save_annotated_image(
        seg_result["annotated_array"], analysis_id, "segments"
    )

    return {
        "analysis_id": analysis_id,
        "type": "single",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "image_metadata": preprocessed["metadata"],
        "processed_size": preprocessed["processed_size"],
        "detections": detections,
        "object_counts": object_counts,
        "segments": seg_result["region_stats"],
        "annotated_paths": {
            "detections": det_path,
            "segments": seg_path,
        },
    }


def _run_pair_sync(
    image_path_a: str, image_path_b: str, analysis_id: str
) -> dict:
    prep_a = load_and_preprocess(image_path_a)
    prep_b = load_and_preprocess(image_path_b)

    img_a, img_b = align_images(prep_a["array"], prep_b["array"])

    det_a = run_detection(img_a)
    det_b = run_detection(img_b)
    counts_a = count_detections(det_a)
    counts_b = count_detections(det_b)

    all_labels = sorted(set(counts_a.keys()) | set(counts_b.keys()))
    count_deltas = {
        label: counts_b.get(label, 0) - counts_a.get(label, 0)
        for label in all_labels
    }

    seg_a = segment_image(img_a)
    seg_b = segment_image(img_b)

    diff_mask, gray_diff = compute_pixel_diff(img_a, img_b)
    changed_regions = extract_change_contours(diff_mask, gray_diff)
    annotated_diff = annotate_changes(img_b, changed_regions)

    diff_path = save_annotated_image(annotated_diff, analysis_id, "diff")
    before_det_path = save_annotated_image(
        annotate_image(img_a, det_a), analysis_id, "before_detections"
    )
    after_det_path = save_annotated_image(
        annotate_image(img_b, det_b), analysis_id, "after_detections"
    )

    change_report = build_change_report(
        img_a,
        img_b,
        changed_regions,
        seg_a["region_stats"],
        seg_b["region_stats"],
    )

    return {
        "analysis_id": analysis_id,
        "type": "comparison",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "before": {
            "metadata": prep_a["metadata"],
            "detections": det_a,
            "object_counts": counts_a,
            "segments": seg_a["region_stats"],
        },
        "after": {
            "metadata": prep_b["metadata"],
            "detections": det_b,
            "object_counts": counts_b,
            "segments": seg_b["region_stats"],
        },
        "object_count_deltas": count_deltas,
        "change_report": change_report,
        "annotated_paths": {
            "diff": diff_path,
            "before_detections": before_det_path,
            "after_detections": after_det_path,
        },
    }


async def analyse_single_image(image_path: str) -> dict:
    """Run single-image CV analysis in a worker thread and persist to MongoDB."""
    analysis_id = str(uuid.uuid4())
    result = await asyncio.to_thread(_run_single_sync, image_path, analysis_id)
    await save_vision_result(result)
    return result


async def analyse_image_pair(image_path_a: str, image_path_b: str) -> dict:
    """Run two-image change-detection pipeline in a worker thread and persist."""
    analysis_id = str(uuid.uuid4())
    result = await asyncio.to_thread(
        _run_pair_sync, image_path_a, image_path_b, analysis_id
    )
    await save_vision_result(result)
    return result
