from dataclasses import dataclass

from ..constants import APPROVED, PENDING, REJECTED, PENDING_VENDOR, PENDING_INTERNAL
from ..constants import SEVERITY_BLOCK, SEVERITY_FIX, SEVERITY_REVIEW, SEVERITY_INFO
from .findings import Finding


@dataclass
class Decision:
    status: str
    pending_on: str | None
    headline: str
    reasons: list[str]
    vendor_actions: list[str]


def decide(findings: list[Finding]) -> Decision:
    escalation = any(f.code in {"BANK_DETAILS_CHANGED", "RESUBMISSION_STALLED"} for f in findings)
    if any(finding.severity == SEVERITY_BLOCK for finding in findings):
        status = REJECTED
        pending_on = None
        headline = "Rejected: a blocking risk or registration issue was found."
    else:
        fix_or_review = [finding for finding in findings if finding.severity in (SEVERITY_FIX, SEVERITY_REVIEW)]
        if fix_or_review:
            status = PENDING
            has_fix = any(finding.severity == SEVERITY_FIX for finding in findings)
            pending_on = PENDING_INTERNAL if escalation else (PENDING_VENDOR if has_fix else PENDING_INTERNAL)
            headline = "Pending: some details need attention before approval."
        else:
            status = APPROVED
            pending_on = None
            headline = "Approved: all onboarding checks passed."

    severity_order = {
        SEVERITY_BLOCK: 0,
        SEVERITY_FIX: 1,
        SEVERITY_REVIEW: 2,
        SEVERITY_INFO: 3,
    }
    sorted_findings = sorted(
        findings,
        key=lambda finding: (severity_order.get(finding.severity, 99), finding.stage, finding.code),
    )
    reasons = [finding.message for finding in sorted_findings]

    actions = []
    for finding in sorted_findings:
        if finding.severity == SEVERITY_FIX and finding.vendor_action:
            if finding.vendor_action not in actions:
                actions.append(finding.vendor_action)

    return Decision(
        status=status,
        pending_on=pending_on,
        headline=headline,
        reasons=reasons,
        vendor_actions=actions,
    )
