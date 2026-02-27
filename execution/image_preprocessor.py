"""
Image Preprocessor for OCR Optimization
Optimizes images for Gemini Vision: enhances clarity while minimizing file size.
"""

import cv2
import numpy as np
from PIL import Image
import os


def optimize_for_ocr(image_path: str, output_path: str = None, max_dimension: int = 1536) -> str:
    """
    Minimal preprocessing for optimal OCR/Vision model performance.
    
    Applies ONLY:
    1. Smart resize if image exceeds max_dimension (maintains clarity at reduced token cost)
    
    NO grayscale conversion - preserves original color data for better contrast and symbol differentiation.
    
    Args:
        image_path: Path to the input image
        output_path: Path for the output image (optional, defaults to same location with _optimized suffix)
        max_dimension: Maximum dimension for the longest side (default 1536px)
    
    Returns:
        Path to the optimized image
    """
    
    # Generate output path if not provided
    if output_path is None:
        base, ext = os.path.splitext(image_path)
        output_path = f"{base}_optimized.jpg"
    
    # Load image in color
    img = cv2.imread(image_path)
    if img is None:
        raise ValueError(f"Could not load image: {image_path}")
    
    # Smart resize ONLY if exceeds max_dimension - maintain aspect ratio
    height, width = img.shape[:2]
    if max(height, width) > max_dimension:
        scale = max_dimension / max(height, width)
        new_width = int(width * scale)
        new_height = int(height * scale)
        # Use INTER_AREA for downscaling (best quality)
        resized = cv2.resize(img, (new_width, new_height), interpolation=cv2.INTER_AREA)
        print(f"  Resized from {width}x{height} to {new_width}x{new_height}")
    else:
        resized = img
        print(f"  No resize needed (already {width}x{height})")
    
    # Save with high quality (95) to preserve details
    cv2.imwrite(output_path, resized, [cv2.IMWRITE_JPEG_QUALITY, 95])
    
    # Report size reduction
    original_size = os.path.getsize(image_path)
    optimized_size = os.path.getsize(output_path)
    reduction = (1 - optimized_size / original_size) * 100
    
    print(f"Image optimized: {os.path.basename(image_path)}")
    print(f"  Original: {original_size / 1024:.1f} KB")
    print(f"  Optimized: {optimized_size / 1024:.1f} KB")
    print(f"  Reduction: {reduction:.1f}%")
    print(f"  Final dimensions: {resized.shape[1]}x{resized.shape[0]}")
    
    return output_path



def optimize_in_place(image_path: str, max_dimension: int = 1536) -> str:
    """
    Optimizes an image and overwrites the original.
    Use for temporary files that don't need to be preserved.
    
    Args:
        image_path: Path to the image
        max_dimension: Maximum dimension for longest side
        
    Returns:
        Path to the optimized image (same as input)
    """
    # Create temp path
    base, ext = os.path.splitext(image_path)
    temp_path = f"{base}_temp_opt.jpg"
    
    # Optimize
    optimize_for_ocr(image_path, temp_path, max_dimension)
    
    # Replace original
    os.replace(temp_path, image_path)
    
    return image_path


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python image_preprocessor.py <image_path> [output_path]")
        print("Example: python image_preprocessor.py chart.jpg chart_optimized.jpg")
        sys.exit(1)
    
    input_path = sys.argv[1]
    output_path = sys.argv[2] if len(sys.argv) > 2 else None
    
    result = optimize_for_ocr(input_path, output_path)
    print(f"\nSaved to: {result}")
