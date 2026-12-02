from datetime import timedelta
import re

from sqlalchemy import select

from ..constants import (
    BANK_PROOF,
    TAX_CERTIFICATE,
    DOC_LABELS,
    INCORPORATION_PROOF,
)
from ..models import BankDirectory, TaxRegistry
from ..schemas import VendorSubmission
from .context import RuleContext
from .codes import make_finding
from .findings import CheckResult, StageResult, stage_status
from .helpers import mask_identifier, parse_date, same_address
from .text_match import compare_names
from .thresholds import DOC_MAX_AGE_DAYS


def _name_level_against(first: str | None, alternatives: list[str | None]):
    levels = []
    scores = []
    for alternative in alternatives:
        if alternative:
            match = compare_names(first, alternative)
            levels.append(match.level)
            scores.append(match.score)
    if "match" in levels:
        return "match", max(scores)
    if "similar" in levels:
        return "similar", max(scores)
    return "mismatch", max(scores, default=0.0)


def run(submission: VendorSubmission, ctx: RuleContext) -> StageResult:
    """Cross-check bank details and extracted document fields without crashing on missing input."""
    findings = []
    checks = []
    comparable_inputs = (
        bool(submission.bank_account_holder or submission.legal_name or submission.trade_name)
        or bool(submission.documents)
        or bool(submission.bank_code)
    )
    if not comparable_inputs:
        checks.append(CheckResult("cross_check_inputs", True, "Cross-check skipped for missing company, bank and document inputs"))

    if submission.bank_account_holder:
        name_level, _score = _name_level_against(
            submission.bank_account_holder,
            [submission.legal_name, submission.trade_name],
        )
        if name_level == "match":
            checks.append(CheckResult("bank_holder_name", True, f"Bank account holder name matches the legal name (score {_score:.2f})"))
        elif name_level == "similar":
            findings.append(make_finding(
                "BANK_NAME_SIMILAR", "cross_check", "bank_account_holder",
                "The bank account holder name is similar to the legal name.",
            ))
            checks.append(CheckResult("bank_holder_name", False, "Bank account holder name is similar to legal name"))
        else:
            findings.append(make_finding(
                "BANK_NAME_MISMATCH", "cross_check", "bank_account_holder",
                "The bank account holder name does not match the legal name.",
            ))
            checks.append(CheckResult("bank_holder_name", False, "Bank account holder name mismatches legal name"))

    if (submission.country or "").upper() == "IN" and submission.bank_code:
        prefix = submission.bank_code[:4].upper()
        directory_rows = ctx.db.scalars(select(BankDirectory)).all()
        directory = next(
            (row for row in directory_rows if row.bank_code_prefix.upper().startswith(prefix)),
            None,
        )
        if directory is None:
            findings.append(make_finding(
                "IFSC_UNKNOWN_BANK", "cross_check", "bank_code",
                "The IFSC prefix is not in the mock bank directory.",
            ))
            checks.append(CheckResult("ifsc_directory", False, "IFSC prefix is unknown"))
        else:
            checks.append(CheckResult("ifsc_directory", True, f"IFSC prefix belongs to {directory.bank_name}"))
            if submission.bank_name:
                bank_match = compare_names(submission.bank_name, directory.bank_name)
                if bank_match.level == "match":
                    checks.append(CheckResult("bank_name_ifsc", True, "Submitted bank name matches the IFSC directory"))
                else:
                    findings.append(make_finding(
                        "BANK_NAME_VS_IFSC_MISMATCH", "cross_check", "bank_name",
                        "The submitted bank name differs from the name associated with the IFSC prefix.",
                    ))
                    checks.append(CheckResult("bank_name_ifsc", False, "Submitted bank name differs from IFSC directory"))

    registry_address = None
    if (submission.country or "").upper() == "IN" and submission.tax_id:
        record = ctx.db.scalar(select(TaxRegistry).where(TaxRegistry.tax_id == submission.tax_id.strip().upper()))
        if record:
            registry_address = record.address

    document_names = {
        TAX_CERTIFICATE: DOC_LABELS[TAX_CERTIFICATE],
        BANK_PROOF: DOC_LABELS[BANK_PROOF],
        INCORPORATION_PROOF: DOC_LABELS[INCORPORATION_PROOF],
    }

    for document in submission.documents:
        extracted = document.extracted or {}
        if not isinstance(extracted, dict):
            continue

        if document.doc_type == BANK_PROOF:
            proof_account = re.sub(r"\D", "", str(extracted.get("account_number") or ""))
            form_account = re.sub(r"\D", "", submission.account_number or "")
            if proof_account and form_account and proof_account != form_account:
                findings.append(make_finding(
                    "BANK_PROOF_ACCOUNT_MISMATCH", "cross_check", "account_number",
                    "The account number on the bank proof differs from the form.",
                ))
                checks.append(CheckResult("bank_proof_account", False, "Bank proof account number differs"))
            elif proof_account and form_account:
                masked_proof = mask_identifier(proof_account)
                checks.append(CheckResult("bank_proof_account", True, f"Bank proof account number matches the form ({masked_proof})"))
            proof_ifsc = str(extracted.get("ifsc") or "").strip().upper()
            form_ifsc = (submission.bank_code or "").strip().upper()
            if proof_ifsc and form_ifsc and proof_ifsc != form_ifsc:
                findings.append(make_finding(
                    "BANK_PROOF_IFSC_MISMATCH", "cross_check", "bank_code",
                    "The bank code on the bank proof differs from the form.",
                ))
                checks.append(CheckResult("bank_proof_ifsc", False, "Bank proof IFSC differs"))
            elif proof_ifsc and form_ifsc:
                checks.append(CheckResult("bank_proof_ifsc", True, f"Bank proof IFSC matches the form ({proof_ifsc[:4]}••••••)"))
            proof_holder = extracted.get("account_holder")
            if proof_holder and submission.bank_account_holder:
                holder_match = compare_names(str(proof_holder), submission.bank_account_holder)
                if holder_match.level == "mismatch":
                    findings.append(make_finding(
                        "BANK_PROOF_HOLDER_MISMATCH", "cross_check", "bank_account_holder",
                        "The account holder name on the bank proof differs from the form.",
                    ))
                    checks.append(CheckResult("bank_proof_holder", False, "Bank proof holder differs"))
                elif holder_match.level == "match":
                    checks.append(CheckResult("bank_proof_holder", True, f"Bank proof account holder matches the form (score {holder_match.score:.2f})"))

        detected = extracted.get("detected_doc_type")
        if detected and document.doc_type and detected != document.doc_type:
            findings.append(make_finding(
                "DOC_WRONG_TYPE", "cross_check", "documents",
                f"The file declared as {document.doc_type} looks like {detected}.",
                declared=document.doc_type,
                detected=detected,
            ))
            checks.append(CheckResult("document_type", False, f"Document looks like {detected}, not {document.doc_type}"))
        else:
            checks.append(CheckResult("document_type", True, "Document type agrees with the declaration"))

        extracted_name = extracted.get("legal_name")
        if extracted_name:
            name_match = compare_names(submission.legal_name, str(extracted_name))
            if name_match.level == "mismatch":
                findings.append(make_finding(
                    "DOC_NAME_MISMATCH", "cross_check", "documents",
                    "The legal name extracted from a document differs from the submitted legal name.",
                ))
                checks.append(CheckResult("document_name", False, "Document legal name mismatches submission"))
            else:
                checks.append(CheckResult("document_name", True, "Document legal name agrees with submission"))

        extracted_tax_id = extracted.get("tax_id")
        if extracted_tax_id and submission.tax_id:
            left = re_normalize_id(extracted_tax_id)
            right = re_normalize_id(submission.tax_id)
            if left != right:
                masked_form = mask_identifier(submission.tax_id)
                masked_doc = mask_identifier(str(extracted_tax_id))
                findings.append(make_finding(
                    "DOC_TAX_ID_MISMATCH", "cross_check", "tax_id",
                    f"Document tax ID {masked_doc} differs from form tax ID {masked_form}.",
                ))
                checks.append(CheckResult("document_tax_id", False, "Document tax ID differs from form tax ID"))
            else:
                checks.append(CheckResult("document_tax_id", True, "Document tax ID agrees with form tax ID"))

        valid_till = parse_date(extracted.get("valid_till"))
        if valid_till and valid_till < ctx.today:
            name = document_names.get(document.doc_type, "document")
            findings.append(make_finding(
                "DOC_EXPIRED", "cross_check", "documents",
                f"The {name} expired on {valid_till.isoformat()}.",
                document_name=name,
                n=DOC_MAX_AGE_DAYS,
            ))
            checks.append(CheckResult("document_validity", False, f"{name} is expired"))

        if document.doc_type == BANK_PROOF:
            document_date = parse_date(extracted.get("document_date"))
            if document_date and ctx.today - document_date > timedelta(days=DOC_MAX_AGE_DAYS):
                name = document_names[BANK_PROOF]
                findings.append(make_finding(
                    "DOC_EXPIRED", "cross_check", "documents",
                    f"The {name} is older than {DOC_MAX_AGE_DAYS} days.",
                    document_name=name,
                    n=DOC_MAX_AGE_DAYS,
                ))
                checks.append(CheckResult("bank_document_age", False, f"Bank proof is older than {DOC_MAX_AGE_DAYS} days"))

        extracted_address = extracted.get("address")
        if extracted_address and registry_address:
            if not same_address(str(extracted_address), registry_address):
                findings.append(make_finding(
                    "ADDRESS_MISMATCH", "cross_check", "registered_address",
                    "The document address differs from the address in the tax registry.",
                ))
                checks.append(CheckResult("document_address", False, "Document address differs from registry"))
            else:
                checks.append(CheckResult("document_address", True, "Document address agrees with registry"))

    return StageResult("cross_check", stage_status(findings), checks, findings)


def re_normalize_id(value: object) -> str:
    return str(value).upper().replace(" ", "").replace("-", "")
