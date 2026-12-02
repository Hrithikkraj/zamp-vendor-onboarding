from datetime import date

from sqlalchemy import select

from .constants import BANK_PROOF, INCORPORATION_PROOF, TAX_CERTIFICATE
from .models import ExistingVendor, SanctionsList, TaxRegistry
from .schemas import DocumentIn, VendorSubmission
from .tax_ids import gstin_check_character, pan_from_gstin


SCENARIO_REGISTRY = [
    {"key": "happy", "title": "Happy vendor", "description": "An established, fully consistent Indian vendor should be approved.", "expected_status": "approved", "name": "happy vendor"},
    {"key": "bank-holder-suffix-pass", "title": "Bank name suffix pass", "description": "A bank holder name with Pvt Ltd versus Private Limited should match.", "expected_status": "approved", "name": "bank holder suffix pass"},
    {"key": "bank-mismatch", "title": "Bank holder mismatch", "description": "A clearly different bank account holder should need vendor correction.", "expected_status": "pending", "name": "bank holder mismatch"},
    {"key": "empty-submission", "title": "Empty submission", "description": "Missing fields and documents should produce a vendor-fix pending result.", "expected_status": "pending", "name": "empty submission"},
    {"key": "wrong-country-ein", "title": "Wrong-country tax ID", "description": "An EIN-style tax ID on an Indian submission should be identified as wrong country.", "expected_status": "pending", "name": "wrong country EIN"},
    {"key": "broken-gstin", "title": "Broken GSTIN checksum", "description": "A GSTIN with a bad check digit should need correction.", "expected_status": "pending", "name": "broken GSTIN checksum"},
    {"key": "cancelled-gstin", "title": "Cancelled GSTIN", "description": "A cancelled tax registration should reject the vendor.", "expected_status": "rejected", "name": "cancelled GSTIN"},
    {"key": "suspended-gstin", "title": "Suspended GSTIN", "description": "A suspended tax registration should go to internal review.", "expected_status": "pending", "name": "suspended GSTIN"},
    {"key": "unknown-gstin", "title": "Unknown GSTIN", "description": "A valid but unregistered GSTIN should go to internal review.", "expected_status": "pending", "name": "unknown valid GSTIN"},
    {"key": "sanctions-hit", "title": "Sanctions hit", "description": "A legal name matching the sanctions list should reject the submission.", "expected_status": "rejected", "name": "sanctions hit"},
    {"key": "shared-bank", "title": "Shared bank account", "description": "A bank account reused across tax IDs should go to internal review.", "expected_status": "pending", "name": "shared bank account"},
    {"key": "expired-bank-proof", "title": "Expired bank proof", "description": "An old bank letter or cheque proof should need a new document.", "expected_status": "pending", "name": "expired bank proof"},
    {"key": "proprietorship", "title": "Proprietorship", "description": "A proprietorship should not require incorporation proof.", "expected_status": "approved", "name": "proprietorship"},
    {"key": "us-vendor", "title": "US vendor", "description": "A US vendor with valid EIN and routing number should use format-only checks.", "expected_status": "approved", "name": "US vendor"},
    {"key": "cancelled-plus-missing", "title": "Cancelled plus missing field", "description": "A blocking tax issue and missing input should both remain visible.", "expected_status": "rejected", "name": "cancelled plus missing field"},
    {"key": "document-tax-mismatch", "title": "Document tax mismatch", "description": "A tax ID on the certificate that differs from the form should need vendor correction.", "expected_status": "pending", "name": "document tax ID mismatch"},
]

SCENARIO_REGISTRY.extend([
    {"key": "doc_pdf_clean", "title": "Clean text PDFs", "description": "Three clear text-layer PDFs should be approved.", "expected_status": "approved", "name": "doc_pdf_clean", "uses_files": True},
    {"key": "doc_scan_rotated", "title": "Rotated scanned documents", "description": "Three scanned images, including a rotated image, should show OCR recovery.", "expected_status": "approved", "name": "doc_scan_rotated", "uses_files": True},
    {"key": "doc_wrong_type", "title": "Wrong document type", "description": "A cheque uploaded as a tax certificate should need vendor correction.", "expected_status": "pending", "name": "doc_wrong_type", "uses_files": True},
    {"key": "doc_cheque_account_differs", "title": "Cheque account differs", "description": "A cheque with a different account number should need vendor correction.", "expected_status": "pending", "name": "doc_cheque_account_differs", "uses_files": True},
    {"key": "doc_expired_cert", "title": "Expired tax certificate", "description": "A tax certificate past its valid date should need vendor correction.", "expected_status": "pending", "name": "doc_expired_cert", "uses_files": True},
    {"key": "doc_unreadable", "title": "Unreadable bank proof", "description": "A heavily blurred bank proof should need a clearer upload.", "expected_status": "pending", "name": "doc_unreadable", "uses_files": True},
    {"key": "doc_other_company", "title": "Different company on certificate", "description": "A tax certificate with a different company name should need internal review.", "expected_status": "pending", "name": "doc_other_company", "uses_files": True},
    {"key": "doc_not_a_document", "title": "Unrecognised document", "description": "A readable electricity bill uploaded in place of incorporation proof should need vendor correction.", "expected_status": "pending", "name": "doc_not_a_document", "uses_files": True},
])

FILE_SCENARIO_DOC_TYPES = {
    "doc_pdf_clean": [TAX_CERTIFICATE, BANK_PROOF, INCORPORATION_PROOF],
    "doc_scan_rotated": [TAX_CERTIFICATE, BANK_PROOF, INCORPORATION_PROOF],
    "doc_wrong_type": [TAX_CERTIFICATE, BANK_PROOF, INCORPORATION_PROOF],
    "doc_cheque_account_differs": [TAX_CERTIFICATE, BANK_PROOF, INCORPORATION_PROOF],
    "doc_expired_cert": [TAX_CERTIFICATE, BANK_PROOF, INCORPORATION_PROOF],
    "doc_unreadable": [TAX_CERTIFICATE, BANK_PROOF, INCORPORATION_PROOF],
    "doc_other_company": [TAX_CERTIFICATE, BANK_PROOF, INCORPORATION_PROOF],
    "doc_not_a_document": [INCORPORATION_PROOF],
}


def documents_for(vendor: VendorSubmission, tax_id: str | None = None) -> list[DocumentIn]:
    extracted_tax_id = tax_id or vendor.tax_id
    return [
        DocumentIn(
            doc_type=TAX_CERTIFICATE,
            filename="tax-certificate.pdf",
            extracted={
                "detected_doc_type": TAX_CERTIFICATE,
                "legal_name": vendor.legal_name,
                "tax_id": extracted_tax_id,
                "address": vendor.registered_address,
            },
        ),
        DocumentIn(
            doc_type=BANK_PROOF,
            filename="bank-proof.pdf",
            extracted={
                "detected_doc_type": BANK_PROOF,
                "legal_name": vendor.legal_name,
                "document_date": "2026-10-01",
            },
        ),
        DocumentIn(
            doc_type=INCORPORATION_PROOF,
            filename="incorporation.pdf",
            extracted={
                "detected_doc_type": INCORPORATION_PROOF,
                "legal_name": vendor.legal_name,
            },
        ),
    ]


def happy_vendor(db, today: date | None = None) -> VendorSubmission:
    existing_tax_ids = set(db.scalars(select(ExistingVendor.tax_id)).all())
    active_rows = db.scalars(
        select(TaxRegistry).where(TaxRegistry.status == "Active").order_by(TaxRegistry.tax_id)
    ).all()
    active = next(
        (row for row in active_rows if row.tax_id not in existing_tax_ids),
        None,
    )
    if active is None:
        raise RuntimeError("No active Indian tax registry row")

    prefix = "HDFC0123456"

    vendor = VendorSubmission(
        legal_name=active.legal_name,
        trade_name=active.legal_name,
        country="IN",
        entity_type="company",
        registered_address=active.address,
        contact_name="Demo Contact",
        contact_email="demo.contact@example.com",
        tax_id=active.tax_id,
        tax_id_type="GSTIN",
        pan=pan_from_gstin(active.tax_id),
        bank_account_holder=active.legal_name,
        bank_name="Demo HDFC Bank",
        account_number="123456789012",
        bank_code=prefix,
        documents=[],
    )
    vendor.documents = documents_for(vendor)
    return vendor


def valid_unknown_gstin(db) -> str:
    first_14 = "29ABCDE9999F1Z"
    gstin = first_14 + gstin_check_character(first_14)
    assert db.scalar(select(TaxRegistry).where(TaxRegistry.tax_id == gstin)) is None
    return gstin


def build_scenario(db, name: str, today: date) -> VendorSubmission:
    from copy import deepcopy

    def copy_vendor() -> VendorSubmission:
        return deepcopy(happy_vendor(db, today))

    if name == "happy vendor":
        return copy_vendor()

    if name == "bank holder suffix pass":
        vendor = copy_vendor()
        vendor.bank_account_holder = f"{vendor.legal_name} Pvt Ltd"
        return vendor

    if name == "bank holder mismatch":
        vendor = copy_vendor()
        vendor.bank_account_holder = "Completely Different Business"
        return vendor

    if name == "empty submission":
        return VendorSubmission()

    if name == "wrong country EIN":
        vendor = copy_vendor()
        vendor.country = "IN"
        vendor.tax_id = "12-3456789"
        vendor.tax_id_type = "GSTIN"
        vendor.pan = "ABCDE1234F"
        vendor.documents = documents_for(vendor)
        return vendor

    if name == "broken GSTIN checksum":
        vendor = copy_vendor()
        vendor.tax_id = vendor.tax_id[:-1] + ("A" if vendor.tax_id[-1] != "A" else "B")
        vendor.documents = documents_for(vendor)
        return vendor

    if name == "cancelled GSTIN":
        vendor = copy_vendor()
        record = db.scalar(select(TaxRegistry).where(TaxRegistry.status == "Cancelled").limit(1))
        vendor.tax_id = record.tax_id
        vendor.tax_id_type = "GSTIN"
        vendor.pan = pan_from_gstin(record.tax_id)
        vendor.legal_name = record.legal_name
        vendor.trade_name = record.legal_name
        vendor.registered_address = record.address
        vendor.bank_account_holder = record.legal_name
        vendor.documents = documents_for(vendor)
        return vendor

    if name == "suspended GSTIN":
        vendor = copy_vendor()
        record = db.scalar(select(TaxRegistry).where(TaxRegistry.status == "Suspended").limit(1))
        vendor.tax_id = record.tax_id
        vendor.tax_id_type = "GSTIN"
        vendor.pan = pan_from_gstin(record.tax_id)
        vendor.legal_name = record.legal_name
        vendor.trade_name = record.legal_name
        vendor.registered_address = record.address
        vendor.bank_account_holder = record.legal_name
        vendor.documents = documents_for(vendor)
        return vendor

    if name == "unknown valid GSTIN":
        vendor = copy_vendor()
        vendor.tax_id = valid_unknown_gstin(db)
        vendor.pan = pan_from_gstin(vendor.tax_id)
        vendor.documents = documents_for(vendor)
        return vendor

    if name == "sanctions hit":
        vendor = copy_vendor()
        sanctions = db.scalar(select(SanctionsList).where(SanctionsList.id == 1))
        vendor.legal_name = sanctions.name
        vendor.trade_name = sanctions.name
        vendor.bank_account_holder = sanctions.name
        vendor.tax_id = valid_unknown_gstin(db)
        vendor.pan = pan_from_gstin(vendor.tax_id)
        vendor.documents = documents_for(vendor)
        return vendor

    if name == "shared bank account":
        vendor = copy_vendor()
        shared = db.scalars(
            select(ExistingVendor).where(ExistingVendor.bank_account_number == "0000001234567891").limit(1)
        ).first()
        vendor.account_number = "0000001234567891"
        vendor.bank_code = shared.bank_code[:4] + "0123456"
        vendor.bank_name = "Demo " + ("ICICI" if shared.bank_code.startswith("ICIC") else "State") + " Bank"
        return vendor

    if name == "expired bank proof":
        vendor = copy_vendor()
        for document in vendor.documents:
            if document.doc_type == BANK_PROOF:
                document.extracted["document_date"] = "2026-08-01"
        return vendor

    if name == "proprietorship":
        vendor = copy_vendor()
        vendor.entity_type = "proprietorship"
        vendor.documents = [document for document in vendor.documents if document.doc_type != INCORPORATION_PROOF]
        return vendor

    if name == "US vendor":
        vendor = copy_vendor()
        vendor.country = "US"
        vendor.entity_type = "company"
        vendor.tax_id_type = "EIN"
        vendor.tax_id = "12-3456789"
        vendor.pan = None
        vendor.bank_code = "111000025"
        vendor.account_number = "123456789"
        vendor.bank_name = None
        vendor.documents = [
            DocumentIn(doc_type=TAX_CERTIFICATE, filename="ein.pdf", extracted={
                "detected_doc_type": TAX_CERTIFICATE,
                "legal_name": vendor.legal_name,
                "tax_id": vendor.tax_id,
            }),
            DocumentIn(doc_type=BANK_PROOF, filename="bank-letter.pdf", extracted={
                "detected_doc_type": BANK_PROOF,
                "legal_name": vendor.legal_name,
                "document_date": "2026-10-01",
            }),
            DocumentIn(doc_type=INCORPORATION_PROOF, filename="certificate.pdf", extracted={
                "detected_doc_type": INCORPORATION_PROOF,
                "legal_name": vendor.legal_name,
            }),
        ]
        return vendor

    if name == "cancelled plus missing field":
        vendor = copy_vendor()
        record = db.scalar(select(TaxRegistry).where(TaxRegistry.status == "Cancelled").limit(1))
        vendor.tax_id = record.tax_id
        vendor.pan = pan_from_gstin(record.tax_id)
        vendor.legal_name = record.legal_name
        vendor.trade_name = record.legal_name
        vendor.registered_address = record.address
        vendor.bank_account_holder = record.legal_name
        vendor.registered_address = None
        vendor.documents = documents_for(vendor)
        return vendor

    if name == "document tax ID mismatch":
        vendor = copy_vendor()
        for document in vendor.documents:
            if document.doc_type == TAX_CERTIFICATE:
                document.extracted["tax_id"] = "29ABCDE9999F1Z"
        return vendor

    raise KeyError(name)
