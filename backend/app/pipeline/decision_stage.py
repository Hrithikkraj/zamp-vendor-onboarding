from ..constants import APPROVED, PENDING, REJECTED
from ..rules.decision import decide
from ..rules.findings import CheckResult, StageResult
from ..constants import SEVERITY_BLOCK, SEVERITY_FIX, SEVERITY_REVIEW, SEVERITY_INFO


def decision(state, _ctx):
    state.decision = decide(state.all_findings)
    counts = {
        SEVERITY_BLOCK: sum(f.severity == SEVERITY_BLOCK for f in state.all_findings),
        SEVERITY_FIX: sum(f.severity == SEVERITY_FIX for f in state.all_findings),
        SEVERITY_REVIEW: sum(f.severity == SEVERITY_REVIEW for f in state.all_findings),
        SEVERITY_INFO: sum(f.severity == SEVERITY_INFO for f in state.all_findings),
    }
    checks = [
        CheckResult(
            f"{severity}_count",
            True,
            f"{count} {severity} finding{'s' if count != 1 else ''}",
        )
        for severity, count in counts.items()
    ]
    checks.append(CheckResult(
        "decision_rule",
        True,
        "Rejected on any block; otherwise pending on fixes or reviews; otherwise approved",
    ))
    checks.append(CheckResult("headline", True, state.decision.headline))

    if state.decision.status == REJECTED:
        status = "failed"
    elif state.decision.status == PENDING:
        status = "flagged"
    else:
        status = "passed"
    return StageResult("decision", status, checks, [])
