from pathlib import Path

from app.documents.classify import classify
from app.documents.extract import extract_fields
from app.documents.reader import read_document
from app.rules.text_match import compare_names


SAMPLES = Path(__file__).resolve().parents[1] / "sample_docs"
EXCLUDED = {
    "doc_unreadable/2_bank_proof.png",
    "doc_not_a_document",
    "doc_wrong_type/1_tax_certificate.pdf",
}


def data_result(relative):
    path = SAMPLES / relative
    read = read_document(path.read_bytes())
    detected = classify(read.lines)
    fields = extract_fields(read.lines, detected or "document")
    return detected, fields


def test_every_sample_document_contract():
    for path in sorted(SAMPLES.rglob("*")):
        if not path.is_file():
            continue
        relative = path.relative_to(SAMPLES).as_posix()
        if relative.startswith("doc_unreadable/2_bank_proof.png") or relative.startswith("doc_not_a_document/") or relative == "doc_wrong_type/1_tax_certificate.pdf":
            continue
        detected, fields = data_result(relative)
        if "_tax_certificate" in path.name:
            assert detected == "tax_certificate"
            assert {"tax_id", "legal_name", "valid_till"} <= set(fields)
            assert "ifsc" not in fields
        elif "_bank_proof" in path.name:
            assert detected == "bank_proof"
            assert {"account_number", "ifsc", "account_holder"} <= set(fields)
        elif "_incorporation_proof" in path.name:
            assert detected == "incorporation_proof"
            assert {"legal_name"} <= set(fields)


def test_scans_match_text_pdf_field_contract():
    for scan_relative in (
        "doc_scan_rotated/1_tax_certificate.png",
        "doc_scan_rotated/2_bank_proof.png",
        "doc_scan_rotated/3_incorporation_proof.png",
    ):
        twin_name = Path(scan_relative).name.replace(".png", ".pdf")
        twin_relative = "doc_pdf_clean/" + twin_name
        _, scan_fields = data_result(scan_relative)
        _, pdf_fields = data_result(twin_relative)
        assert set(scan_fields) == set(pdf_fields)
