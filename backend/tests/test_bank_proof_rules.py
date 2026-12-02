from app.schemas import DocumentIn, VendorSubmission
from app.rules.engine import evaluate


def bank_vendor(db):
    return VendorSubmission(
        legal_name="Asteria Supplies Private Limited",
        country="IN",
        entity_type="company",
        registered_address="101 Market Road",
        contact_name="Demo",
        contact_email="demo@example.com",
        tax_id="29ABCDE0001F1Z9",
        tax_id_type="GSTIN",
        pan="ABCDE1234F",
        bank_account_holder="Asteria Supplies Private Limited",
        bank_name="Demo HDFC Bank",
        account_number="123456789012",
        bank_code="HDFC0123456",
    )


def test_account_mismatch(db):
    vendor = bank_vendor(db)
    vendor.documents = [DocumentIn(doc_type="bank_proof", extracted={"account_number": "999999999999"})]
    result = evaluate(vendor, db)
    assert "BANK_PROOF_ACCOUNT_MISMATCH" in [finding.code for finding in result.findings]


def test_ifsc_mismatch(db):
    vendor = bank_vendor(db)
    vendor.documents = [DocumentIn(doc_type="bank_proof", extracted={"ifsc": "SBIN0123456"})]
    result = evaluate(vendor, db)
    assert "BANK_PROOF_IFSC_MISMATCH" in [finding.code for finding in result.findings]


def test_holder_mismatch(db):
    vendor = bank_vendor(db)
    vendor.documents = [DocumentIn(doc_type="bank_proof", extracted={"account_holder": "Completely Different Company"})]
    result = evaluate(vendor, db)
    assert "BANK_PROOF_HOLDER_MISMATCH" in [finding.code for finding in result.findings]


def test_matching_proof(db):
    vendor = bank_vendor(db)
    vendor.documents = [DocumentIn(doc_type="bank_proof", extracted={
        "account_number": "123456789012",
        "ifsc": "HDFC0123456",
        "account_holder": "Asteria Supplies Private Limited",
    })]
    result = evaluate(vendor, db)
    codes = [finding.code for finding in result.findings]
    assert "BANK_PROOF_ACCOUNT_MISMATCH" not in codes
    assert "BANK_PROOF_IFSC_MISMATCH" not in codes
    assert "BANK_PROOF_HOLDER_MISMATCH" not in codes
