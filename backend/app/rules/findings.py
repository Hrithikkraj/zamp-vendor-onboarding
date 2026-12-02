from dataclasses import dataclass

from ..constants import SEVERITY_BLOCK, SEVERITY_FIX, SEVERITY_REVIEW
from ..constants import STAGE_FAILED, STAGE_FLAGGED, STAGE_PASSED, STAGE_SKIPPED


@dataclass
class Finding:
    code: str
    severity: str
    stage: str
    field: str | None
    message: str
    vendor_action: str | None = None


@dataclass
class CheckResult:
    name: str
    passed: bool
    detail: str


@dataclass
class StageResult:
    stage_key: str
    status: str
    checks: list[CheckResult]
    findings: list[Finding]


def stage_status(findings: list[Finding], skipped: bool = False) -> str:
    if skipped:
        return STAGE_SKIPPED
    if any(finding.severity == SEVERITY_BLOCK for finding in findings):
        return STAGE_FAILED
    if any(finding.severity in (SEVERITY_FIX, SEVERITY_REVIEW) for finding in findings):
        return STAGE_FLAGGED
    return STAGE_PASSED
