"""Security and untrusted-input validation for COSMOS Studio."""

from pathlib import Path
import re

ALLOWED_EXTENSIONS = {".csv", ".json", ".parquet", ".npy"}
MAX_UPLOAD_BYTES = 25 * 1024 * 1024  # 25 MB


def sanitize_filename(filename: str) -> str:
    base = Path(filename).name
    cleaned = re.sub(r"[^A-Za-z0-9._-]", "_", base)
    return cleaned or "dataset.csv"


def validate_upload(filename: str, content_bytes: bytes) -> str:
    ext = Path(filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError(f"Unsupported file extension '{ext}'. Allowed: {sorted(ALLOWED_EXTENSIONS)}")
    if len(content_bytes) == 0:
        raise ValueError("Uploaded file is empty")
    if len(content_bytes) > MAX_UPLOAD_BYTES:
        raise ValueError(f"Uploaded file exceeds {MAX_UPLOAD_BYTES // (1024 * 1024)} MB limit")
    return sanitize_filename(filename)
