from dataclasses import dataclass, field

from ..rules.decision import Decision
from ..rules.findings import Finding
from ..schemas import VendorSubmission
from .messages import DraftMessage


@dataclass
class RunState:
    submission: VendorSubmission
    all_findings: list[Finding] = field(default_factory=list)
    decision: Decision | None = None
    messages: list[DraftMessage] = field(default_factory=list)
    comparison: dict | None = None
