"""OCR image resumes and scanned pages."""
from io import BytesIO
from PIL import Image
import pytesseract


def extract_image(data: bytes) -> str:
    return pytesseract.image_to_string(Image.open(BytesIO(data))).strip()
