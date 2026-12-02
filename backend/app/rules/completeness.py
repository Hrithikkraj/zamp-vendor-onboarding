import re

from ..constants import (
    TAX_CERTIFICATE,
    BANK_PROOF,
    INCORPORATION_PROOF,
)
from ..schemas import VendorSubmission
from .context import RuleContext
from .codes import make_finding
from .findings import CheckResult, StageResult, stage_status


FIELD_LABELS = {
    "legal_name": "legal name",
    "country": "country",
    "entity_type": "entity type",
    "registered_address": "registered address",
    "contact_name": "contact name",
    "contact_email": "contact email",
    "tax_id": "tax ID",
    "bank_account_holder": "bank account holder",
    "account_number": "bank account number",
    "bank_code": "bank code",
    "pan": "PAN",
}

DOCUMENT_NAMES = {
    TAX_CERTIFICATE: "tax registration certificate",
    BANK_PROOF: "cancelled cheque or bank letter",
    INCORPORATION_PROOF: "company incorporation or business registration proof",
}


def run(submission: VendorSubmission, _ctx: RuleContext) -> StageResult:
    """Every rule records a check and missing inputs are handled only here."""
    findings = []
    checks = []
    required_fields = [
        "legal_name", "country", "entity_type", "registered_address", "contact_name",
        "contact_email", "tax_id", "bank_account_holder", "account_number", "bank_code",
    ]
    if (submission.country or "").upper() == "IN":
        required_fields.append("pan")

    for field_name in required_fields:
        value = getattr(submission, field_name, None)
        if not value or not str(value).strip():
            findings.append(make_finding(
                "MISSING_FIELD",
                "completeness",
                field_name,
                f"The required {FIELD_LABELS[field_name]} is missing.",
                field_label=FIELD_LABELS[field_name],
            ))
            checks.append(CheckResult(field_name, False, f"{FIELD_LABELS[field_name]} is missing"))
        else:
            checks.append(CheckResult(field_name, True, f"{FIELD_LABELS[field_name]} is provided"))

    email = submission.contact_email
    if email and not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", str(email).strip()):
        findings.append(make_finding(
            "INVALID_EMAIL", "completeness", "contact_email",
            "The contact email is not in a valid format.",
        ))
        checks.append(CheckResult("contact_email_format", False, "The contact email format is invalid"))
    elif email:
        checks.append(CheckResult("contact_email_format", True, "The contact email format is valid"))

    present_documents = {
        document.doc_type
        for document in submission.documents
        if document.doc_type
    }
    required_documents = [TAX_CERTIFICATE, BANK_PROOF]
    if (submission.entity_type or "").lower() != "proprietorship":
        required_documents.append(INCORPORATION_PROOF)

    for doc_type in required_documents:
        if doc_type not in present_documents:
            findings.append(make_finding(
                "MISSING_DOCUMENT",
                "completeness",
                "documents",
                f"The required {DOCUMENT_NAMES[doc_type]} is missing.",
                document_name=DOCUMENT_NAMES[doc_type],
            ))
            checks.append(CheckResult(doc_type, False, f"{DOCUMENT_NAMES[doc_type]} is missing"))
        else:
            checks.append(CheckResult(doc_type, True, f"{DOCUMENT_NAMES[doc_type]} is provided"))

    return StageResult("completeness", stage_status(findings), checks, findings)
