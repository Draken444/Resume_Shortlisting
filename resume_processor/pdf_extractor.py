"""Extract text from PDFs, using OCR for scanned pages."""
from io import BytesIO

import fitz
from PIL import Image
import pytesseract

from config.settings import PDF_OCR_MIN_CHARS


def extract_pdf(data: bytes) -> str:
    """Read pages in order; OCR pages without a usable text layer."""
    page_texts = []
    with fitz.open(stream=data, filetype="pdf") as document:
        for page in document:
            text = page.get_text("text").strip()
            if len(text) < PDF_OCR_MIN_CHARS:
                pixmap = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
                image = Image.open(BytesIO(pixmap.tobytes("png")))
                try:
                    text = pytesseract.image_to_string(image).strip()
                except pytesseract.pytesseract.TesseractNotFoundError as exc:
                    raise RuntimeError(
                        "This PDF appears scanned, but the Tesseract executable is not installed."
                    ) from exc
            page_texts.append(text)
    return "\n\n".join(page_texts).strip()
