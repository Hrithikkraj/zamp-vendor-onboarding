from dataclasses import dataclass
import re

from .ocr import open_image, read_text, sharpness_score, turned
from .text_layer import extract_text_layer
from .classify import classify
from .extract import extract_fields


@dataclass
class ReadResult:
    lines: list[str]
    method: str
    avg_confidence: float
    sharpness: float | None
    quarter_turns: int


def read_document(file_bytes: bytes) -> ReadResult:
    text_lines = extract_text_layer(file_bytes)
    if len("".join(text_lines)) >= 30:
        return ReadResult(text_lines, "text_layer", 1.0, None, 0)

    pixels = open_image(file_bytes)
    attempts = []
    expected_labels = {
        "tax_certificate": ("GSTIN", "LEGAL NAME", "PERMANENT ACCOUNT NUMBER", "VALID TILL", "REGISTRATION CERTIFICATE"),
        "bank_proof": ("CANCELLED CHEQUE", "IFSC", "A/C NO", "ACCOUNT HOLDER"),
        "incorporation_proof": ("CERTIFICATE OF INCORPORATION", "MINISTRY OF CORPORATE AFFAIRS", "COMPANIES ACT", "COMPANY NAME", "CORPORATE IDENTITY NUMBER"),
    }
    for quarter_turns in (0, 1, 2, 3):
        turned_pixels = turned(pixels, quarter_turns)
        raw = read_text(turned_pixels)
        lines = [text for text, _confidence in raw]
        confidences = [confidence for _text, confidence in raw]
        average = sum(confidences) / len(confidences) if confidences else 0.0
        sharpness = sharpness_score(turned_pixels)
        detected = classify(lines)
        label_count = 0
        if detected:
            text = " ".join(lines).upper()
            compact = re.sub(r"\s+", "", text)
            label_count = sum(
                1 for label in expected_labels.get(detected, ())
                if re.sub(r"\s+", "", label) in compact
            )
        field_count = 0
        if detected:
            field_count = len(extract_fields(lines, detected))
        attempts.append((detected is not None, label_count, field_count, len(lines), average, lines, sharpness, quarter_turns))
        if quarter_turns == 0 and detected is not None:
            required_count = {
                "tax_certificate": 5,
                "bank_proof": 4,
                "incorporation_proof": 5,
            }.get(detected, 2)
            if label_count >= required_count and field_count >= len(extract_fields(lines, detected)):
                break

    best = max(attempts, key=lambda item: (item[0], item[1], item[2], item[3], item[4]))
    detected = best[0]
    if detected:
        first = attempts[0]
        if first[0] and first[1] >= 2 and first[2] >= best[2]:
            best = first
    lines = best[5]
    sharpness = best[6]
    quarter_turns = best[7]
    average = best[4]
    return ReadResult(lines, "ocr", average, sharpness, quarter_turns)
