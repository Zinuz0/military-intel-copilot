import cv2
import os

def get_image_metadata(image_path: str) -> dict:
    """
    Get metadata of the image at the given path.
    Returns a dictionary containing the image's shape and file size.
    """
    # Load the image
    image = cv2.imread(image_path)
    
    # Check if the image was loaded successfully
    if image is None:
        raise ValueError(f"Image at path {image_path} could not be loaded.")
    
    # Get image shape
    shape = image.shape
    
    # Get file size in bytes
    file_size = os.path.getsize(image_path)
    
    return {
        "shape": shape,
        "file_size": file_size,
        "path": image_path
    } 

def load_and_preprocess(image_path: str) -> dict:
    """
    Load an image from the given path and preprocess it for change detection.
    Returns a dictionary containing the original image and its grayscale version.
    """
    # Load the image
    image = cv2.imread(image_path)
    
    # Check if the image was loaded successfully
    if image is None:
        raise ValueError(f"Image at path {image_path} could not be loaded.")
    
    # Convert to grayscale
    gray_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

    metadata = get_image_metadata(image_path)
    
    #return dict with processed numpy arrays and image metadata
    return {
        "grayscale": gray_image,
        "metadata": metadata,
        "path": image_path
    }

    # Returns shape: { "array": np.ndarray, "original_size": (H, W), "processed_size": (H, W), "path": str }


  