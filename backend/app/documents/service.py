from dataclasses import dataclass

from .classify import classify
from .extract import extract_fields
from .llm_fallback import fill_missing
from .ocr import BadImage, MIN_SHARPNESS
from .reader import read_document


@dataclass
class DocResult:
    detected_type: str | None
    fields: dict
    field_sources: dict
    method: str
    confidence: float
    sharpness: float | None
    unreadable: bool
    notes: list[str]
    elapsed_ms: float = 0.0


def process_document(file_bytes: bytes, declared_type: str) -> DocResult:
    import time
    started = time.monotonic()
    try:
        read = read_document(file_bytes)
    except BadImage as error:
        return DocResult(None, {}, {}, "ocr", 0.0, None, True, [str(error)], elapsed_ms=(time.monotonic() - started) * 1000)
    except Exception as error:
        return DocResult(None, {}, {}, "ocr", 0.0, None, True, [type(error).__name__], elapsed_ms=(time.monotonic() - started) * 1000)

    text = "\n".join(read.lines)
    unreadable = (
        len(read.lines) < 3
        or len(text.strip()) < 30
        or (
            read.method == "ocr"
            and (read.avg_confidence < 0.5 or (read.sharpness is not None and read.sharpness < MIN_SHARPNESS))
        )
    )
    if unreadable:
        return DocResult(
            classify(read.lines),
            {},
            {},
            read.method,
            read.avg_confidence,
            read.sharpness,
            True,
            ["Document is unreadable or too unclear"],
            elapsed_ms=(time.monotonic() - started) * 1000,
        )

    detected = classify(read.lines)
    elapsed_ms = (time.monotonic() - started) * 1000
    if detected is None:
        return DocResult(
            None,
            {"detected_doc_type": None},
            {"detected_doc_type": "rules"},
            read.method,
            read.avg_confidence,
            read.sharpness,
            False,
            [],
            elapsed_ms=elapsed_ms,
        )
    fields = extract_fields(read.lines, detected or declared_type)
    sources = {field: "rules" for field in fields}
    filled, notes = fill_missing(text, detected or declared_type, fields)
    for field, value in filled.items():
        if field not in fields:
            fields[field] = value
            sources[field] = "llm"

    return DocResult(
        detected,
        fields,
        sources,
        read.method,
        read.avg_confidence,
        read.sharpness,
        False,
        notes,
        elapsed_ms=elapsed_ms,
    )
