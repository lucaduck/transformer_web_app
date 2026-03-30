"""
Image processing and OCR utilities.
Extracts text from uploaded images using pytesseract.
"""

from PIL import Image
import io
import logging
from typing import Dict, Optional
import time

logger = logging.getLogger(__name__)

try:
    import pytesseract
    TESSERACT_AVAILABLE = True
except ImportError:
    TESSERACT_AVAILABLE = False
    logger.warning("pytesseract not available. Install with: pip install pytesseract")


def extract_text_from_image(image_file) -> Dict[str, str]:
    """
    Extract text from image using OCR (Tesseract).

    Args:
        image_file: Uploaded image file (bytes or PIL Image)

    Returns:
        Dict with extracted text and metadata
    """
    start_time = time.time()

    try:
        # Convert to PIL Image if needed
        if isinstance(image_file, bytes):
            image = Image.open(io.BytesIO(image_file))
        else:
            image = image_file

        if not TESSERACT_AVAILABLE:
            # Fallback: use dummy extraction (for testing without tesseract)
            logger.warning("pytesseract not available. Returning placeholder.")
            return {
                "text": "[Image upload successful. Install pytesseract for OCR.]",
                "confidence": 0.0,
                "language": "eng",
                "time_seconds": round(time.time() - start_time, 2),
                "status": "warning",
                "message": "Tesseract not installed. Use: sudo apt-get install tesseract-ocr"
            }

        # Extract text using Tesseract
        extracted_text = pytesseract.image_to_string(image, lang='eng')

        # Get confidence (if available)
        try:
            ocr_data = pytesseract.image_to_data(image, output_type='dict')
            confidences = [int(c) for c in ocr_data['confidence'] if c != '-1']
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0
        except:
            avg_confidence = 0

        elapsed = time.time() - start_time

        return {
            "text": extracted_text.strip(),
            "confidence": round(avg_confidence, 2),
            "language": "eng",
            "time_seconds": round(elapsed, 2),
            "status": "success"
        }

    except Exception as e:
        logger.error(f"OCR error: {str(e)}")
        return {
            "text": "",
            "error": str(e),
            "status": "error"
        }


def validate_image(image_file) -> Dict[str, str]:
    """
    Validate uploaded image.

    Args:
        image_file: Uploaded image file

    Returns:
        Dict with validation result
    """
    try:
        # Try to open image
        if isinstance(image_file, bytes):
            image = Image.open(io.BytesIO(image_file))
        else:
            image = image_file

        # Get image info
        return {
            "format": image.format,
            "size": image.size,
            "mode": image.mode,
            "status": "valid"
        }

    except Exception as e:
        logger.error(f"Image validation error: {str(e)}")
        return {
            "status": "invalid",
            "error": str(e)
        }


def resize_image(image_file, max_width: int = 1024) -> Image.Image:
    """
    Resize image if too large.

    Args:
        image_file: PIL Image
        max_width: Maximum width

    Returns:
        Resized PIL Image
    """
    if isinstance(image_file, bytes):
        image = Image.open(io.BytesIO(image_file))
    else:
        image = image_file

    if image.width > max_width:
        ratio = max_width / image.width
        new_height = int(image.height * ratio)
        image = image.resize((max_width, new_height), Image.Resampling.LANCZOS)
        logger.info(f"Resized image to {max_width}x{new_height}")

    return image
