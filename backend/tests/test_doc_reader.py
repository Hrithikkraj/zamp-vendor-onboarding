import io

from PIL import Image, ImageDraw, ImageFilter
from fpdf import FPDF

from app.documents.reader import read_document
from app.documents.service import process_document


def test_png_uses_ocr_and_finds_text():
    image = Image.new("RGB", (1200, 600), "white")
    draw = ImageDraw.Draw(image)
    draw.text((40, 40), "CANCELLED CHEQUE", fill="black")
    draw.text((40, 100), "IFSC : HDFC0123456", fill="black")
    draw.text((40, 160), "A/C No : 123456789012", fill="black")
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    result = read_document(buffer.getvalue())
    assert result.method == "ocr"
    text = "\n".join(result.lines).upper()
    assert "CHEQUE" in text or "HDFC" in text or "ACCOUNT" in text


def test_text_pdf_uses_text_layer():
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", size=12)
    pdf.cell(text="REGISTRATION CERTIFICATE")
    pdf.ln(10)
    pdf.cell(text="GSTIN : 29ABCDE0001F1Z9")
    pdf.ln(10)
    pdf.cell(text="Legal Name of Business : Asteria Supplies Private Limited")
    data = bytes(pdf.output())
    result = read_document(data)
    assert result.method == "text_layer"
    text = "\n".join(result.lines).upper()
    assert "GSTIN" in text
    assert "ASTERIA" in text


def test_blurred_image_is_unreadable():
    image = Image.new("RGB", (800, 300), "white")
    draw = ImageDraw.Draw(image)
    draw.text((20, 20), "CANCELLED CHEQUE IFSC HDFC0123456", fill="black")
    image = image.filter(ImageFilter.GaussianBlur(radius=18))
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    result = process_document(buffer.getvalue(), "bank_proof")
    assert result.unreadable is True
