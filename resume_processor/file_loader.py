"""Load resumes and retain stable IDs and original file references."""
from pathlib import Path
from uuid import uuid4

from config.settings import SUPPORTED_EXTENSIONS


def _record(name, data, path=None):
    suffix = Path(name).suffix.lower()
    record = {
        "candidate_id": str(uuid4()),
        "file_name": Path(name).name,
        "file_path": str(path) if path is not None else None,
        "file_type": suffix,
        "extracted_text": "",
        "extraction_status": "pending",
        "extraction_error": None,
        "file_bytes": data,
    }
    if suffix not in SUPPORTED_EXTENSIONS:
        record["extraction_status"] = "error"
        record["extraction_error"] = f"Unsupported file type: {suffix or 'unknown'}"
    return record


def load_resume_files(files):
    """Build candidate records from Streamlit uploaded file-like objects."""
    return [_record(getattr(file, "name", "resume"),
                    file.getvalue() if hasattr(file, "getvalue") else file.read())
            for file in files]


def load_resume_paths(paths):
    """Build candidate records from local files or directories, recursively."""
    records = []
    for item in paths:
        path = Path(item)
        found = sorted(path.rglob("*") if path.is_dir() else [path])
        for file_path in found:
            if file_path.is_file():
                try:
                    records.append(_record(file_path.name, file_path.read_bytes(), file_path))
                except OSError as exc:
                    record = _record(file_path.name, b"", file_path)
                    record["extraction_status"] = "error"
                    record["extraction_error"] = f"Cannot read file: {exc}"
                    records.append(record)
    return records
