import cv2
import os


def get_image_metadata(image_path: str) -> dict:
    """
    Get metadata of the image at the given path.
    Returns a dictionary containing dimensions, channel count, format, and file size.
    """
    image = cv2.imread(image_path)
    if image is None:
        raise ValueError(f"Image at path {image_path} could not be loaded.")

    height, width = image.shape[:2]
    channels = image.shape[2] if len(image.shape) == 3 else 1
    file_size = os.path.getsize(image_path)
    ext = os.path.splitext(image_path)[1].lower().lstrip(".")

    return {
        "original_size": (int(height), int(width)),
        "channels": int(channels),
        "format": ext or "unknown",
        "file_size": int(file_size),
        "path": image_path,
    }


def load_and_preprocess(image_path: str, max_dim: int = 1024) -> dict:
    """
    Load an image from disk, resize if larger than max_dim (preserving aspect ratio),
    and produce both a BGR uint8 array (for OpenCV/YOLO/segmentation) and grayscale array.
    """
    if not os.path.exists(image_path):
        raise ValueError(f"Image file not found: {image_path}")

    image = cv2.imread(image_path)
    if image is None:
        raise ValueError(f"Image at path {image_path} could not be loaded.")

    orig_h, orig_w = image.shape[:2]
    scale = min(max_dim / max(orig_h, orig_w), 1.0)
    if scale < 1.0:
        new_w = int(orig_w * scale)
        new_h = int(orig_h * scale)
        resized = cv2.resize(image, (new_w, new_h), interpolation=cv2.INTER_AREA)
    else:
        resized = image

    proc_h, proc_w = resized.shape[:2]
    gray_image = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)
    metadata = get_image_metadata(image_path)

    return {
        "array": resized,
        "grayscale": gray_image,
        "original_size": (int(orig_h), int(orig_w)),
        "processed_size": (int(proc_h), int(proc_w)),
        "metadata": metadata,
        "path": image_path,
    }
