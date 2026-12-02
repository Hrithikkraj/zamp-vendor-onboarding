import io
import shutil
from datetime import date
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageFilter
from fpdf import FPDF

from app.database import Base, SessionLocal, engine
from app.demo_vendors import happy_vendor
from app.documents.classify import classify
from app.documents.extract import extract_fields
from app.documents.reader import read_document
from app.seed import seed_if_empty


OUTPUT = Path(__file__).resolve().parent.parent / "sample_docs"


def font(size=28):
    candidates = [
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibri.ttf",
    ]
    for candidate in candidates:
        path = Path(candidate)
        if path.exists():
            return ImageFont.truetype(str(path), size=size)
    return ImageFont.load_default(size=size)


def tax_lines(vendor, valid_till="31/12/2028", name=None):
    return [
        "GOVERNMENT OF INDIA",
        "REGISTRATION CERTIFICATE",
        "GOODS AND SERVICES TAX",
        f"GSTIN : {vendor.tax_id}",
        f"Legal Name of Business : {name or vendor.legal_name}",
        f"Address of Principal Place of Business : {vendor.registered_address}",
        "Permanent Account Number : " + str(vendor.pan),
        "Date of Issue : 15/01/2024",
        f"Valid Till : {valid_till}",
    ]


def bank_lines(vendor, account=None, holder=None):
    return [
        "CANCELLED CHEQUE",
        "Bank : Demo HDFC Bank",
        "Branch : Demo City",
        f"IFSC : {vendor.bank_code}",
        f"A/C No : {account or vendor.account_number}",
        f"Account Holder : {holder or vendor.bank_account_holder}",
    ]


def incorporation_lines(vendor):
    return [
        "CERTIFICATE OF INCORPORATION",
        "MINISTRY OF CORPORATE AFFAIRS",
        "COMPANIES ACT",
        "Corporate Identity Number : U12345MH2026PTC000001",
        f"Company Name : {vendor.legal_name}",
        f"Registered Office : {vendor.registered_address}",
        "Date of Issue : 15/01/2024",
    ]


def pdf_bytes(lines):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_auto_page_break(False)
    pdf.set_font("Helvetica", size=12)
    for line in lines:
        pdf.cell(text=line)
        pdf.ln(8)
    return bytes(pdf.output())


def scanned_png(lines, rotation=0, blur=False):
    image = Image.new("RGB", (1600, 900), "white")
    draw = ImageDraw.Draw(image)
    use_font = font(28)
    y = 50
    for line in lines:
        draw.text((50, y), line, fill="black", font=use_font)
        y += 72
    if rotation:
        image = image.rotate(rotation, expand=True, fillcolor="white")
    if blur:
        image = image.filter(ImageFilter.GaussianBlur(radius=9))
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


def write(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def calibrate(path, data):
    read = read_document(data)
    text = "\n".join(read.lines)
    detected = classify(read.lines)
    fields = extract_fields(read.lines, detected or "document")
    return {
        "file": path.name,
        "method": read.method,
        "confidence": round(read.avg_confidence, 2),
        "sharpness": None if read.sharpness is None else round(read.sharpness, 2),
        "detected": detected,
        "fields": ",".join(sorted(fields)),
    }


def main():
    Base.metadata.create_all(engine)
    seed_if_empty()
    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)

    with SessionLocal() as db:
        vendor = happy_vendor(db, date(2026, 12, 1))

    print("file | method | confidence | sharpness | detected | fields")
    scenarios = {}

    scenarios["doc_pdf_clean"] = [
        ("tax_certificate", pdf_bytes(tax_lines(vendor))),
        ("bank_proof", pdf_bytes(bank_lines(vendor))),
        ("incorporation_proof", pdf_bytes(incorporation_lines(vendor))),
    ]
    scenarios["doc_scan_rotated"] = [
        ("tax_certificate", scanned_png(tax_lines(vendor))),
        ("bank_proof", scanned_png(bank_lines(vendor), rotation=90)),
        ("incorporation_proof", scanned_png(incorporation_lines(vendor))),
    ]
    scenarios["doc_wrong_type"] = [
        ("tax_certificate", pdf_bytes(bank_lines(vendor))),
        ("bank_proof", pdf_bytes(bank_lines(vendor))),
        ("incorporation_proof", pdf_bytes(incorporation_lines(vendor))),
    ]
    scenarios["doc_cheque_account_differs"] = [
        ("tax_certificate", pdf_bytes(tax_lines(vendor))),
        ("bank_proof", pdf_bytes(bank_lines(vendor, account="999999999999"))),
        ("incorporation_proof", pdf_bytes(incorporation_lines(vendor))),
    ]
    scenarios["doc_expired_cert"] = [
        ("tax_certificate", pdf_bytes(tax_lines(vendor, valid_till="31/12/2020"))),
        ("bank_proof", pdf_bytes(bank_lines(vendor))),
        ("incorporation_proof", pdf_bytes(incorporation_lines(vendor))),
    ]
    scenarios["doc_unreadable"] = [
        ("tax_certificate", pdf_bytes(tax_lines(vendor))),
        ("bank_proof", scanned_png(bank_lines(vendor), blur=True)),
        ("incorporation_proof", pdf_bytes(incorporation_lines(vendor))),
    ]
    scenarios["doc_other_company"] = [
        ("tax_certificate", pdf_bytes(tax_lines(vendor, name="Completely Different Company"))),
        ("bank_proof", pdf_bytes(bank_lines(vendor))),
        ("incorporation_proof", pdf_bytes(incorporation_lines(vendor))),
    ]
    scenarios["doc_not_a_document"] = [
        ("incorporation_proof", pdf_bytes([
            "ELECTRICITY BILL",
            "Consumer No : DEMO-123456",
            "Units Consumed : 850",
            "Amount Due : 1250",
        ])),
    ]

    for scenario_key, docs in scenarios.items():
        for index, (doc_type, data) in enumerate(docs, start=1):
            extension = "png" if data.startswith(b"\x89PNG") else "pdf"
            path = OUTPUT / scenario_key / f"{index}_{doc_type}.{extension}"
            write(path, data)
            row = calibrate(path, data)
            print(f"{scenario_key}/{row['file']} | {row['method']} | {row['confidence']} | {row['sharpness']} | {row['detected']} | {row['fields']}")


if __name__ == "__main__":
    main()
