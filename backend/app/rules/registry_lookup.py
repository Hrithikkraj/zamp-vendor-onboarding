from sqlalchemy import select

from ..models import TaxRegistry
from ..schemas import VendorSubmission
from ..tax_ids import gstin_state_code_ok, is_valid_gstin
from .context import RuleContext
from .codes import make_finding
from .findings import CheckResult, StageResult, stage_status
from .helpers import mask_identifier
from .text_match import compare_names


def run(submission: VendorSubmission, ctx: RuleContext) -> StageResult:
    """India uses the mock registry; other countries skip registry lookup."""
    if (submission.country or "").upper() != "IN":
        country = submission.country or "(missing)"
        return StageResult(
            "registry_lookup",
            "skipped",
            [CheckResult("registry_available", True, f"No registry available for {country}; format checks only")],
            [],
        )

    findings = []
    checks = []
    tax_id = (submission.tax_id or "").strip().upper()
    if not tax_id:
        return StageResult("registry_lookup", "skipped", [CheckResult("tax_id_lookup", True, "Tax ID was missing; completeness reported it")], [])

    record = ctx.db.scalar(select(TaxRegistry).where(TaxRegistry.tax_id == tax_id))
    if record is None:
        if is_valid_gstin(tax_id) and gstin_state_code_ok(tax_id):
            findings.append(make_finding(
                "TAX_ID_NOT_IN_REGISTRY", "registry_lookup", "tax_id",
                f"The valid GSTIN {mask_identifier(tax_id)} is not in the mock registry.",
            ))
            checks.append(CheckResult("tax_id_lookup", False, "Valid GSTIN is unknown to the registry"))
        else:
            checks.append(CheckResult("tax_id_lookup", True, "Registry lookup skipped because the GSTIN format or check digit is invalid"))
        return StageResult("registry_lookup", stage_status(findings), checks, findings)

    checks.append(CheckResult("tax_id_lookup", True, f"GSTIN {mask_identifier(tax_id)} was found in the registry"))

    if record.status == "Cancelled":
        findings.append(make_finding(
            "TAX_ID_CANCELLED", "registry_lookup", "tax_id",
            f"The GSTIN {mask_identifier(tax_id)} is cancelled in the registry.",
        ))
        checks.append(CheckResult("tax_status", False, "Tax registration is cancelled"))
    elif record.status == "Suspended":
        findings.append(make_finding(
            "TAX_ID_SUSPENDED", "registry_lookup", "tax_id",
            f"The GSTIN {mask_identifier(tax_id)} is suspended in the registry.",
        ))
        checks.append(CheckResult("tax_status", False, "Tax registration is suspended"))
    else:
        checks.append(CheckResult("tax_status", True, "Tax registration is active"))

    name_match = compare_names(submission.legal_name, record.legal_name)
    if name_match.level == "match":
        checks.append(CheckResult("registry_name", True, "Submitted legal name matches the registry"))
    elif name_match.level == "similar":
        findings.append(make_finding(
            "REGISTRY_NAME_SIMILAR", "registry_lookup", "legal_name",
            "The submitted legal name is similar to, but not identical with, the registry name.",
        ))
        checks.append(CheckResult("registry_name", False, "Submitted legal name is similar to the registry"))
    else:
        findings.append(make_finding(
            "REGISTRY_NAME_MISMATCH", "registry_lookup", "legal_name",
            "The submitted legal name does not match the registry name.",
        ))
        checks.append(CheckResult("registry_name", False, "Submitted legal name mismatches the registry"))

    if record.country != submission.country:
        findings.append(make_finding(
            "REGISTRY_COUNTRY_MISMATCH", "registry_lookup", "country",
            f"The registry country {record.country} differs from the submitted country {submission.country}.",
        ))
        checks.append(CheckResult("registry_country", False, "Registry country differs from submission"))
    else:
        checks.append(CheckResult("registry_country", True, "Registry country matches the submission"))

    return StageResult("registry_lookup", stage_status(findings), checks, findings)
