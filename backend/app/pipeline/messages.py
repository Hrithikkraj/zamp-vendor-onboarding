from dataclasses import dataclass

from ..constants import APPROVED, PENDING, REJECTED, PENDING_VENDOR, PENDING_INTERNAL
from ..constants import AUDIENCE_VENDOR, AUDIENCE_INTERNAL
from ..constants import SEVERITY_BLOCK


@dataclass
class DraftMessage:
    audience: str
    subject: str
    body: str


def build_messages(state):
    """Generic rejection and fraud-risk messages prevent revealing individual controls to a possible bad actor."""
    if state.decision.status == APPROVED:
        return [DraftMessage(
            AUDIENCE_VENDOR,
            "Your vendor onboarding is approved",
            "We have completed the onboarding checks and approved your vendor submission.",
        )]

    if state.decision.status == PENDING and state.decision.pending_on == PENDING_VENDOR:
        actions = "\n".join(
            f"{index}. {action}"
            for index, action in enumerate(state.decision.vendor_actions, start=1)
        )
        previous = getattr(state, "comparison", None)
        body = (f"Thank you for your update. {len(previous.get('resolved', []))} of {len(previous.get('resolved', [])) + len(previous.get('still_open', [])) + len(previous.get('new', []))} items are resolved.\n\n" if previous else "") + "Please address the following items:\n" + actions
        body += "\n\nWe will re-check your submission as soon as you reply."
        return [DraftMessage(AUDIENCE_VENDOR, "Action needed for vendor onboarding", body)]

    if state.decision.status == PENDING and state.decision.pending_on == PENDING_INTERNAL:
        review_findings = [
            finding for finding in state.all_findings
            if finding.severity != SEVERITY_BLOCK
        ]
        lines = "\n".join(f"- {finding.code}: {finding.message}" for finding in review_findings)
        if not lines:
            lines = "- The submission needs an internal review."
        return [
            DraftMessage(
                AUDIENCE_VENDOR,
                "Your vendor submission is under review",
                "Your submission is under review. We will contact you with the next steps.",
            ),
            DraftMessage(
                AUDIENCE_INTERNAL,
                "Internal review needed",
                "Please review this vendor submission:\n" + lines,
            ),
        ]

    lines = "\n".join(f"- {finding.message}" for finding in state.all_findings)
    internal_body = "Please review this rejected submission:\n" + (lines or "- No specific review findings were recorded.")
    return [
        DraftMessage(
            AUDIENCE_VENDOR,
            "Vendor onboarding result",
            "We are unable to proceed with onboarding at this time.",
        ),
        DraftMessage(
            AUDIENCE_INTERNAL,
            "Rejected vendor submission",
            internal_body,
        ),
    ]
