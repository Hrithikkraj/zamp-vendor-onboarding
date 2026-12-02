import uuid
from pathlib import Path

MAX_FILE_BYTES = 10 * 1024 * 1024


def detect_magic(data: bytes) -> str | None:
    if data.startswith(b"%PDF"):
        return "pdf"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if data.startswith(b"\xff\xd8\xff"):
        return "jpg"
    return None


def save_bytes(submission_id: int, original_filename: str, data: bytes) -> str:
    if len(data) > MAX_FILE_BYTES:
        raise ValueError("A file is larger than 10 MB")
    kind = detect_magic(data)
    if kind is None:
        raise ValueError("Unsupported file; upload a PNG, JPEG or PDF")
    extension = {"pdf": "pdf", "png": "png", "jpg": "jpg"}[kind]
    directory = (Path(__file__).resolve().parent.parent / "uploads" / str(submission_id)).resolve()
    directory.mkdir(parents=True, exist_ok=True)
    stored = directory / f"{uuid.uuid4().hex}.{extension}"
    stored.write_bytes(data)
    return str(stored)
