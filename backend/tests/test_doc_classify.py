from app.documents.classify import classify


def test_tax_certificate():
    assert classify([
        "GOVERNMENT OF INDIA",
        "REGISTRATION CERTIFICATE",
        "GOODS AND SERVICES TAX",
        "GSTIN : 29ABCDE0001F1Z9",
    ]) == "tax_certificate"


def test_bank_proof():
    assert classify(["CANCELLED CHEQUE", "IFSC : HDFC0123456", "A/C NO : 123456789"]) == "bank_proof"


def test_incorporation():
    assert classify(["CERTIFICATE OF INCORPORATION", "MINISTRY OF CORPORATE AFFAIRS", "COMPANIES ACT"]) == "incorporation_proof"


def test_permanent_account_number_trap():
    assert classify([
        "REGISTRATION CERTIFICATE",
        "GSTIN : 29ABCDE0001F1Z9",
        "PERMANENT ACCOUNT NUMBER",
    ]) == "tax_certificate"


def test_ambiguous_and_one_hit():
    assert classify(["GSTIN", "CANCELLED", "ADDRESS"]) is None
    assert classify(["GSTIN"]) is None
