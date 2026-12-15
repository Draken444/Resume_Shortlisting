"""Shared application settings."""
import os
from pathlib import Path

from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

RESUME_THRESHOLD = 35
SUPPORTED_EXTENSIONS = {".pdf", ".docx", ".jpg", ".jpeg", ".png"}
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_CONTEXT_LIMIT = int(os.getenv("OPENAI_CONTEXT_LIMIT", "128000"))
OPENAI_OUTPUT_TOKEN_RESERVE = int(os.getenv("OPENAI_OUTPUT_TOKEN_RESERVE", "8000"))
PDF_OCR_MIN_CHARS = int(os.getenv("PDF_OCR_MIN_CHARS", "40"))
