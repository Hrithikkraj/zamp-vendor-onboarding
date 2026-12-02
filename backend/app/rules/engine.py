from dataclasses import dataclass
from datetime import date

from sqlalchemy.orm import Session

from ..schemas import VendorSubmission
from .completeness import run as run_completeness
from .context import RuleContext
from .cross_check import run as run_cross_check
from .decision import Decision, decide
from .findings import Finding, StageResult
from .format_check import run as run_format_check
from .registry_lookup import run as run_registry_lookup
from .risk_screen import run as run_risk_screen


RULE_STAGES = [
    ("completeness", run_completeness),
    ("format_check", run_format_check),
    ("registry_lookup", run_registry_lookup),
    ("cross_check", run_cross_check),
    ("risk_screen", run_risk_screen),
]


@dataclass
class EvaluationResult:
    stages: list[StageResult]
    findings: list[Finding]
    decision: Decision


def evaluate(submission: VendorSubmission, db: Session, today: date | None = None) -> EvaluationResult:
    ctx = RuleContext(db=db, today=today)
    stages = []
    findings = []
    for stage_key, run_stage in RULE_STAGES:
        result = run_stage(submission, ctx)
        if result.stage_key != stage_key:
            raise RuntimeError("Stage result key does not match the stage runner")
        stages.append(result)
        findings.extend(result.findings)
    return EvaluationResult(stages=stages, findings=findings, decision=decide(findings))
