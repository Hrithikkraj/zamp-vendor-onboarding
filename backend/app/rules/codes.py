from ..constants import (
    SEVERITY_BLOCK,
    SEVERITY_FIX,
    SEVERITY_INFO,
    SEVERITY_REVIEW,
)

from .findings import Finding

CODES = {
    "MISSING_FIELD": (SEVERITY_FIX, "Missing field", "Please provide {field_label}."),
    "MISSING_DOCUMENT": (SEVERITY_FIX, "Missing document", "Please upload: {document_name}."),
    "INVALID_EMAIL": (SEVERITY_FIX, "Invalid email", "Please give a valid contact email."),
    "UNSUPPORTED_COUNTRY": (SEVERITY_REVIEW, "Unsupported country", None),
    "TAX_ID_FORMAT_INVALID": (SEVERITY_FIX, "Invalid tax ID format", "The tax ID does not look right for {country}. Please re-check it."),
    "TAX_ID_WRONG_COUNTRY": (SEVERITY_FIX, "Tax ID from another country", "The tax ID you gave is a {other_country} format, but your country is {country}. Please send the correct ID."),
    "GSTIN_CHECKDIGIT_INVALID": (SEVERITY_FIX, "GSTIN check digit invalid", "The GSTIN has a typing error. Please re-check it."),
    "PAN_FORMAT_INVALID": (SEVERITY_FIX, "PAN format invalid", "The PAN format is wrong. Please re-check it."),
    "PAN_GSTIN_MISMATCH": (SEVERITY_REVIEW, "PAN and GSTIN differ", None),
    "BANK_CODE_INVALID": (SEVERITY_FIX, "Invalid bank code", "The bank code (IFSC / routing / sort code) is not in a valid format."),
    "ACCOUNT_NUMBER_INVALID": (SEVERITY_FIX, "Invalid account number", "The bank account number is not in a valid format."),
    "TAX_ID_NOT_IN_REGISTRY": (SEVERITY_REVIEW, "Tax ID not registered", None),
    "TAX_ID_CANCELLED": (SEVERITY_BLOCK, "Tax registration cancelled", None),
    "TAX_ID_SUSPENDED": (SEVERITY_REVIEW, "Tax registration suspended", None),
    "REGISTRY_NAME_SIMILAR": (SEVERITY_REVIEW, "Registry name is similar", None),
    "REGISTRY_NAME_MISMATCH": (SEVERITY_REVIEW, "Registry name mismatch", None),
    "REGISTRY_COUNTRY_MISMATCH": (SEVERITY_REVIEW, "Registry country mismatch", None),
    "BANK_NAME_SIMILAR": (SEVERITY_REVIEW, "Bank holder name is similar", None),
    "BANK_NAME_MISMATCH": (SEVERITY_FIX, "Bank holder name mismatch", "The bank account holder name must match your legal name. Please send a cancelled cheque or bank letter in the company's legal name, or explain the difference."),
    "IFSC_UNKNOWN_BANK": (SEVERITY_REVIEW, "Unknown IFSC bank", None),
    "BANK_NAME_VS_IFSC_MISMATCH": (SEVERITY_REVIEW, "Bank name differs from IFSC", None),
    "DOC_WRONG_TYPE": (SEVERITY_FIX, "Document type mismatch", "The file uploaded as {declared} looks like a {detected}. Please upload the correct document."),
    "DOC_NAME_MISMATCH": (SEVERITY_REVIEW, "Document name mismatch", None),
    "DOC_TAX_ID_MISMATCH": (SEVERITY_FIX, "Document tax ID mismatch", "The tax ID on your document differs from the one in the form. Please make them match."),
    "DOC_EXPIRED": (SEVERITY_FIX, "Document expired", "The {document_name} is expired or older than {n} days. Please upload a current one."),
    "ADDRESS_MISMATCH": (SEVERITY_REVIEW, "Address mismatch", None),
    "SANCTIONS_HIT": (SEVERITY_BLOCK, "Sanctions match", None),
    "SANCTIONS_POSSIBLE": (SEVERITY_REVIEW, "Possible sanctions match", None),
    "BANK_ACCOUNT_SHARED": (SEVERITY_REVIEW, "Shared bank account", None),
    "DUPLICATE_VENDOR": (SEVERITY_REVIEW, "Duplicate vendor", None),
    "DOC_UNREADABLE": (SEVERITY_FIX, "Document unreadable", "We could not read your {document_name}. Please upload a clearer scan or photo."),
    "BANK_PROOF_ACCOUNT_MISMATCH": (SEVERITY_FIX, "Bank proof account mismatch", "The account number on your bank proof differs from the one in the form. Please make them match."),
    "BANK_PROOF_IFSC_MISMATCH": (SEVERITY_FIX, "Bank proof IFSC mismatch", "The bank code on your bank proof differs from the one in the form. Please make them match."),
    "BANK_PROOF_HOLDER_MISMATCH": (SEVERITY_FIX, "Bank proof holder mismatch", "The account holder name on your bank proof differs from the one in the form. Please make them match."),
    "DOC_TYPE_UNRECOGNISED": (SEVERITY_FIX, "Document type unrecognised", "We could not recognise your {document_name}. Please upload the correct document."),
    "BANK_DETAILS_CHANGED": (SEVERITY_REVIEW, "Bank details changed", None),
    "RESUBMISSION_STALLED": (SEVERITY_REVIEW, "Repeated unresolved issue", None),
}


def make_finding(code: str, stage: str, field: str | None, message: str, **context) -> "Finding":
    if code not in CODES:
        raise KeyError(f"Unknown finding code: {code}")
    severity, _title, action_template = CODES[code]
    vendor_action = action_template.format(**context) if action_template else None
    return Finding(
        code=code,
        severity=severity,
        stage=stage,
        field=field,
        message=message,
        vendor_action=vendor_action,
    )
