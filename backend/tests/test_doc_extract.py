from app.documents.extract import clean_gstin, extract_fields


def test_gst_fields():
    gstin = "29ABCDE0001F1Z9"
    fields = extract_fields([
        "GOVERNMENT OF INDIA",
        "REGISTRATION CERTIFICATE",
        "GSTIN : " + gstin,
        "Legal Name of Business : Asteria Supplies Pvt Ltd",
        "Address of Principal Place of Business : 101 Market Road",
        "Demo District",
        "Permanent Account Number : ABCDE1234F",
    ], "tax_certificate")
    assert fields["tax_id"] == gstin
    assert fields["legal_name"] == "Asteria Supplies Pvt Ltd"
    assert fields["address"] == "101 Market Road Demo District"
    assert fields["pan"] == "ABCDE1234F"


def test_cheque_fields():
    fields = extract_fields([
        "CANCELLED CHEQUE",
        "IFSC : HDFC0123456",
        "A/C No : 1234-5678-9012",
        "Account Holder : Asteria Supplies Private Limited",
    ], "bank_proof")
    assert fields["ifsc"] == "HDFC0123456"
    assert fields["account_number"] == "123456789012"
    assert fields["account_holder"] == "Asteria Supplies Private Limited"


def test_incorporation_fields():
    fields = extract_fields([
        "CERTIFICATE OF INCORPORATION",
        "Company Name : Prairie Lantern Works",
        "Registered Office : 205 Demo Road",
        "Corporate Identity Number : U12345MH2026PTC000001",
    ], "incorporation_proof")
    assert fields["legal_name"] == "Prairie Lantern Works"
    assert fields["address"] == "205 Demo Road"


def test_ocr_gstin_confusion_repaired():
    first_14 = "09ABCDE0001F1Z"
    gstin = first_14 + __import__("app.tax_ids", fromlist=["gstin_check_character"]).gstin_check_character(first_14)
    confusable = "O" + gstin[1:]
    repaired = clean_gstin(confusable)
    assert repaired == gstin


def test_missing_fields_absent():
    assert "tax_id" not in extract_fields(["GST certificate", "No identifier here"], "tax_certificate")
