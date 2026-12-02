from sqlalchemy import select

from ..models import ExistingVendor, SanctionsList
from ..schemas import VendorSubmission
from .context import RuleContext
from .codes import make_finding
from .findings import CheckResult, StageResult, stage_status
from .text_match import compare_names
from .thresholds import NAME_MATCH, NAME_SIMILAR, SANCTIONS_MATCH


def run(submission: VendorSubmission, ctx: RuleContext) -> StageResult:
    """Sanctions and duplicate-account checks run even after earlier stages flag issues."""
    findings = []
    checks = []
    if ctx.previous is None:
        checks.append(CheckResult("resubmission_history", True, "First submission: no history to compare"))
    else:
        previous = ctx.previous.payload
        old_account = "".join(ch for ch in str(previous.get("account_number") or "") if ch.isdigit())
        new_account = "".join(ch for ch in str(submission.account_number or "") if ch.isdigit())
        changed = bool(old_account and new_account and old_account != new_account) or (previous.get("bank_code") or "").strip().upper() != (submission.bank_code or "").strip().upper()
        invalid_before = {"ACCOUNT_NUMBER_INVALID", "BANK_CODE_INVALID"} & ctx.previous.finding_codes
        if changed and not invalid_before:
            findings.append(make_finding("BANK_DETAILS_CHANGED", "risk_screen", "account_number", "Bank details were changed after a previous attempt. Verify by calling a known contact before approving."))
            checks.append(CheckResult("bank_details_changed", False, "Bank details changed after a previous attempt; verify by known contact"))
        else:
            checks.append(CheckResult("bank_details_changed", True, "No unexplained bank-detail change"))
        current_fix_codes = {code for code, (severity, _, _) in __import__("app.rules.codes", fromlist=["CODES"]).CODES.items() if severity == "fix"}
        repeated = current_fix_codes & ctx.previous.finding_codes
        if ctx.attempt >= 3 and repeated:
            code = sorted(repeated)[0]
            findings.append(make_finding("RESUBMISSION_STALLED", "risk_screen", None, f"The vendor has not resolved the same issue after {ctx.attempt} attempts. Escalated for manual handling."))
            checks.append(CheckResult("resubmission_stalled", False, f"Fix {code} remains open after {ctx.attempt} attempts"))
        else:
            checks.append(CheckResult("resubmission_stalled", True, "No repeated fix requiring escalation"))

    sanctions = ctx.db.scalars(select(SanctionsList)).all()
    hit_found = False
    possible_found = False
    for sanctions_row in sanctions:
        for candidate_name in [submission.legal_name, submission.trade_name]:
            if not candidate_name:
                continue
            match = compare_names(candidate_name, sanctions_row.name)
            if match.score >= SANCTIONS_MATCH:
                findings.append(make_finding(
                    "SANCTIONS_HIT", "risk_screen", "legal_name",
                    f"The vendor name matches sanctions record {sanctions_row.id}.",
                ))
                hit_found = True
                break
            if NAME_SIMILAR <= match.score < SANCTIONS_MATCH:
                possible_found = True
        if hit_found:
            break
    if hit_found:
        checks.append(CheckResult("sanctions", False, "A sanctions match was found"))
    elif possible_found:
        findings.append(make_finding(
            "SANCTIONS_POSSIBLE", "risk_screen", "legal_name",
            "The vendor name has a possible sanctions match.",
        ))
        checks.append(CheckResult("sanctions", False, "A possible sanctions match was found"))
    else:
        checks.append(CheckResult("sanctions", True, "No sanctions match was found"))

    account_number = (submission.account_number or "").strip()
    bank_code = (submission.bank_code or "").strip().upper()
    if account_number and bank_code:
        shared = ctx.db.scalars(
            select(ExistingVendor).where(
                ExistingVendor.bank_account_number == account_number,
            )
        ).all()
        for existing in shared:
            existing_prefix = existing.bank_code[:4].upper()
            same_bank = existing_prefix == bank_code[:4]
            if same_bank and existing.tax_id != (submission.tax_id or "").strip().upper():
                findings.append(make_finding(
                    "BANK_ACCOUNT_SHARED", "risk_screen", "account_number",
                    f"Bank account number is already used by existing vendor {existing.vendor_id}.",
                ))
                checks.append(CheckResult("shared_bank_account", False, f"Bank account is shared with vendor {existing.vendor_id}"))
                break
        else:
            checks.append(CheckResult("shared_bank_account", True, "Bank account is not shared with a different tax ID"))
    elif account_number or bank_code:
        checks.append(CheckResult("shared_bank_account", True, "Shared bank-account check skipped because account number or bank code is missing"))

    existing_vendors = ctx.db.scalars(select(ExistingVendor)).all()
    duplicate_found = False
    for existing in existing_vendors:
        same_tax_id = bool(submission.tax_id) and existing.tax_id == submission.tax_id.strip().upper()
        same_name = bool(submission.legal_name) and existing.country == (submission.country or "").upper() and compare_names(submission.legal_name, existing.legal_name).score >= NAME_MATCH
        if same_tax_id or same_name:
            findings.append(make_finding(
                "DUPLICATE_VENDOR", "risk_screen", "tax_id",
                f"The submission matches existing vendor {existing.vendor_id}.",
            ))
            checks.append(CheckResult("duplicate_vendor", False, f"Submission matches existing vendor {existing.vendor_id}"))
            duplicate_found = True
            break
    if not duplicate_found:
        checks.append(CheckResult("duplicate_vendor", True, "No duplicate existing vendor was found"))

    return StageResult("risk_screen", stage_status(findings), checks, findings)
