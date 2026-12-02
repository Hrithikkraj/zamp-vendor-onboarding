import re

from ..constants import TAX_CERTIFICATE
from ..schemas import VendorSubmission
from ..tax_ids import (
    gstin_state_code_ok,
    guess_tax_id_country,
    is_valid_ein,
    is_valid_gb_sort_code,
    is_valid_gb_vat,
    is_valid_gstin,
    is_valid_ifsc,
    is_valid_in_account_number,
    is_valid_pan,
    is_valid_us_routing,
    pan_from_gstin,
)
from .context import RuleContext
from .codes import make_finding
from .findings import CheckResult, StageResult, stage_status
from .helpers import mask_identifier


def run(submission: VendorSubmission, _ctx: RuleContext) -> StageResult:
    """Each check uses a submitted identifier only when that field has a value."""
    findings = []
    checks = []
    country = (submission.country or "").strip().upper()

    if not country and not (submission.tax_id or "").strip() and not (submission.bank_code or "").strip() and not (submission.account_number or "").strip():
        checks.append(CheckResult("format_inputs", True, "Format checks skipped for missing country, tax ID, bank code and account number"))

    if country and country not in ("IN", "US", "GB"):
        findings.append(make_finding(
            "UNSUPPORTED_COUNTRY", "format_check", "country",
            f"Country {submission.country or 'is missing'} is not one of the supported countries.",
        ))
        checks.append(CheckResult("supported_country", False, f"Country {submission.country or '(missing)'} is not supported"))
        country = ""
    elif country:
        checks.append(CheckResult("supported_country", True, f"Country {country} is supported"))

    tax_id = (submission.tax_id or "").strip().upper().replace(" ", "")
    if tax_id and country:
        other_country = guess_tax_id_country(tax_id)
        if other_country and other_country != country:
            findings.append(make_finding(
                "TAX_ID_WRONG_COUNTRY", "format_check", "tax_id",
                f"The tax ID format belongs to {other_country}, not the claimed country {country}.",
                other_country=other_country,
                country=country,
            ))
            checks.append(CheckResult("tax_id_country", False, f"Tax ID belongs to {other_country}, not {country}"))
        elif country == "IN":
            if len(tax_id) == 15:
                if not is_valid_gstin(tax_id):
                    if len(tax_id) == 15:
                        gstin_base_valid = re.fullmatch(r"\d{2}[A-Z]{5}\d{4}[A-Z][0-9A-Z]Z[0-9A-Z]", tax_id)
                        if gstin_base_valid:
                            findings.append(make_finding(
                                "GSTIN_CHECKDIGIT_INVALID", "format_check", "tax_id",
                                f"GSTIN {mask_identifier(tax_id)} has a check-digit typing error.",
                            ))
                        else:
                            findings.append(make_finding(
                                "TAX_ID_FORMAT_INVALID", "format_check", "tax_id",
                                f"The GSTIN {mask_identifier(tax_id)} is not in a valid format.",
                                country=country,
                            ))
                    else:
                        findings.append(make_finding(
                            "TAX_ID_FORMAT_INVALID", "format_check", "tax_id",
                            f"The GSTIN {mask_identifier(tax_id)} is not in a valid format.",
                            country=country,
                        ))
                    checks.append(CheckResult("gstin_format", False, "GSTIN format or check digit is invalid"))
                elif not gstin_state_code_ok(tax_id):
                    findings.append(make_finding(
                        "TAX_ID_FORMAT_INVALID", "format_check", "tax_id",
                        f"GSTIN {mask_identifier(tax_id)} has an invalid state code.",
                        country=country,
                    ))
                    checks.append(CheckResult("gstin_format", False, "GSTIN state code is invalid"))
                else:
                    checks.append(CheckResult("gstin_format", True, f"GSTIN {mask_identifier(tax_id)} is valid"))
            else:
                findings.append(make_finding(
                    "TAX_ID_FORMAT_INVALID", "format_check", "tax_id",
                    f"The tax ID {mask_identifier(tax_id)} is not a valid GSTIN.",
                    country=country,
                ))
                checks.append(CheckResult("tax_id_format", False, "Indian tax ID is not a valid GSTIN"))

            pan = (submission.pan or "").strip().upper()
            if pan:
                if not is_valid_pan(pan):
                    findings.append(make_finding(
                        "PAN_FORMAT_INVALID", "format_check", "pan",
                        "The PAN format is invalid.",
                    ))
                    checks.append(CheckResult("pan_format", False, "PAN format is invalid"))
                elif len(tax_id) == 15 and is_valid_gstin(tax_id):
                    embedded_pan = pan_from_gstin(tax_id)
                    if embedded_pan != pan:
                        findings.append(make_finding(
                            "PAN_GSTIN_MISMATCH", "format_check", "pan",
                            "The PAN in the GSTIN differs from the PAN given in the form.",
                        ))
                        checks.append(CheckResult("pan_gstin", False, "PAN and GSTIN PAN fields differ"))
                    else:
                        checks.append(CheckResult("pan_gstin", True, "PAN and GSTIN PAN fields agree"))
        elif country == "US":
            if is_valid_ein(tax_id):
                checks.append(CheckResult("ein_format", True, "EIN format is valid"))
            else:
                findings.append(make_finding(
                    "TAX_ID_FORMAT_INVALID", "format_check", "tax_id",
                    "The EIN format is invalid.",
                    country=country,
                ))
                checks.append(CheckResult("ein_format", False, "EIN format is invalid"))
        elif country == "GB":
            if is_valid_gb_vat(tax_id):
                checks.append(CheckResult("vat_format", True, "GB VAT format is valid"))
            else:
                findings.append(make_finding(
                    "TAX_ID_FORMAT_INVALID", "format_check", "tax_id",
                    "The GB VAT format is invalid.",
                    country=country,
                ))
                checks.append(CheckResult("vat_format", False, "GB VAT format is invalid"))

    bank_code = (submission.bank_code or "").strip().upper()
    if bank_code and country:
        bank_code_valid = (
            is_valid_ifsc(bank_code) if country == "IN"
            else is_valid_us_routing(bank_code) if country == "US"
            else is_valid_gb_sort_code(bank_code)
        )
        if not bank_code_valid:
            findings.append(make_finding(
                "BANK_CODE_INVALID", "format_check", "bank_code",
                "The bank code is not valid for the claimed country.",
            ))
            checks.append(CheckResult("bank_code_format", False, "Bank code format is invalid"))
        else:
            checks.append(CheckResult("bank_code_format", True, "Bank code format is valid"))

    account_number = (submission.account_number or "").strip()
    if account_number and country:
        account_valid = (
            is_valid_in_account_number(account_number) if country == "IN"
            else bool(re.fullmatch(r"\d{6,18}", account_number))
        )
        if not account_valid:
            findings.append(make_finding(
                "ACCOUNT_NUMBER_INVALID", "format_check", "account_number",
                "The bank account number is not valid for the claimed country.",
            ))
            checks.append(CheckResult("account_number_format", False, "Bank account number format is invalid"))
        else:
            checks.append(CheckResult("account_number_format", True, "Bank account number format is valid"))

    return StageResult("format_check", stage_status(findings), checks, findings)
