import cv2
import os
import yolov8n

def load_model(model_path: str) -> yolov8n.YOLO:
    """
    Load the YOLOv8 model from the specified path.
    Returns the loaded model.
    """
    model = yolov8n.YOLO(model_path)
    return model

def run_detection(image_array: np.ndarray, confidence_threshold: float = 0.4) -> list[dict]:
     
    