"""
object_detection.py
-------------------
Runs YOLO object/infrastructure detection on preprocessed image arrays
and provides asset counting (Order of Battle / logistics summary).
"""

import os
from collections import Counter
from functools import lru_cache

import cv2
import numpy as np
from ultralytics import YOLO


@lru_cache(maxsize=1)
def load_model(model_path: str | None = None) -> YOLO:
    """
    Load and cache the YOLO model once.
    Defaults to YOLO_MODEL_PATH env var or 'yolov8n.pt'.
    """
    resolved = model_path or os.getenv("YOLO_MODEL_PATH", "yolov8n.pt")
    return YOLO(resolved)


def run_detection(
    image_array: np.ndarray, confidence_threshold: float = 0.4
) -> list[dict]:
    """
    Run YOLO inference on a BGR uint8 image array.
    Returns a list of detections above confidence_threshold.
    """
    model = load_model()
    results = model.predict(image_array, verbose=False)

    detections: list[dict] = []
    for result in results:
        names = result.names
        if result.boxes is None:
            continue
        for box in result.boxes:
            conf = float(box.conf[0])
            if conf < confidence_threshold:
                continue
            x1, y1, x2, y2 = [int(v) for v in box.xyxy[0].tolist()]
            cls_id = int(box.cls[0])
            label = names.get(cls_id, str(cls_id))
            area_px = max(0, x2 - x1) * max(0, y2 - y1)
            detections.append({
                "label": label,
                "confidence": round(conf, 4),
                "bbox": {"x1": x1, "y1": y1, "x2": x2, "y2": y2},
                "area_px": int(area_px),
            })

    return detections


def count_detections(detections: list[dict]) -> dict[str, int]:
    """Count detected objects grouped by class label."""
    return dict(Counter(d["label"] for d in detections))


def annotate_image(
    image_array: np.ndarray, detections: list[dict]
) -> np.ndarray:
    """
    Draw bounding boxes and class labels onto a copy of the image array.
    Returns the annotated BGR uint8 image array.
    """
    annotated = image_array.copy()
    for det in detections:
        bbox = det["bbox"]
        label = f"{det['label']}: {det['confidence']:.2f}"
        cv2.rectangle(
            annotated,
            (bbox["x1"], bbox["y1"]),
            (bbox["x2"], bbox["y2"]),
            (0, 255, 0),
            2,
        )
        cv2.putText(
            annotated,
            label,
            (bbox["x1"], max(bbox["y1"] - 8, 12)),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (0, 255, 0),
            2,
        )
    return annotated
