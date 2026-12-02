import io
import threading

import cv2
import numpy as np
import pypdfium2
from PIL import Image, ImageOps, UnidentifiedImageError
from rapidocr_onnxruntime import RapidOCR

MAX_FILE_BYTES = 10 * 1024 * 1024
MAX_PIXELS = 50_000_000
LONGEST_SIDE = 1600
PDF_RENDER_SCALE = 2
MIN_SHARPNESS = 60

_engine = None
_engine_lock = threading.Lock()


class BadImage(Exception):
    pass


def get_engine() -> RapidOCR:
    global _engine
    if _engine is None:
        _engine = RapidOCR()
    return _engine


def warm_up():
    get_engine()


def first_pdf_page(file_bytes: bytes) -> Image.Image:
    try:
        document = pypdfium2.PdfDocument(file_bytes)
        try:
            return document[0].render(scale=PDF_RENDER_SCALE).to_pil()
        finally:
            document.close()
    except (pypdfium2.PdfiumError, IndexError) as error:
        raise BadImage("This PDF could not be opened.") from error


def shrink_if_large(image: Image.Image) -> Image.Image:
    longest = max(image.size)
    if longest <= LONGEST_SIDE:
        return image
    ratio = LONGEST_SIDE / longest
    return image.resize((round(image.width * ratio), round(image.height * ratio)), Image.Resampling.LANCZOS)


def open_image(file_bytes: bytes) -> np.ndarray:
    if len(file_bytes) > MAX_FILE_BYTES:
        raise BadImage("This file is larger than 10 MB.")
    if file_bytes.startswith(b"%PDF"):
        return np.array(shrink_if_large(first_pdf_page(file_bytes).convert("RGB")))
    try:
        image = Image.open(io.BytesIO(file_bytes))
        if image.format not in {"PNG", "JPEG", "WEBP"}:
            raise BadImage("Upload a PNG, JPEG or PDF.")
        if image.width * image.height > MAX_PIXELS:
            raise BadImage("This image is too large.")
        upright = ImageOps.exif_transpose(image)
        return np.array(shrink_if_large(upright.convert("RGB")))
    except (UnidentifiedImageError, OSError, Image.DecompressionBombError) as error:
        raise BadImage("This file could not be opened.") from error


def turned(pixels: np.ndarray, quarter_turns: int) -> np.ndarray:
    return np.ascontiguousarray(np.rot90(pixels, quarter_turns))


def sharpness_score(pixels: np.ndarray) -> float:
    return float(cv2.Laplacian(cv2.cvtColor(pixels, cv2.COLOR_RGB2GRAY), cv2.CV_64F).var())


def read_text(pixels: np.ndarray) -> list[tuple[str, float]]:
    with _engine_lock:
        result, _timings = get_engine()(pixels[:, :, ::-1])
    return [(text, float(confidence)) for _box, text, confidence in (result or [])]
