import os
import time
from datetime import datetime

from sqlalchemy import select

from ..constants import (
    RUN_QUEUED, RUN_RUNNING, RUN_FINISHED, RUN_ERRORED,
    STATUS_PROCESSING, PENDING, PENDING_INTERNAL, STAGE_PENDING,
)
from ..database import SessionLocal
from ..models import Document, Finding as FindingRow
from ..models import Message, Run, RunStage, VendorSubmission
from ..rules.context import RuleContext, PreviousAttempt
from ..schemas import VendorSubmission as SubmissionSchema
from .state import RunState
from .stages import PIPELINE

STAGE_DELAY_SECONDS = float(os.getenv("STAGE_DELAY_SECONDS", "0.7"))


def create_run(db, raw: SubmissionSchema, previous_run_id=None):
    payload = raw.model_dump()
    for document in payload.get("documents", []):
        document["stored_path"] = None
    submission = VendorSubmission(
        legal_name=raw.legal_name,
        country=(raw.country or "").upper() or None,
        payload=payload,
        raw_payload=payload,
        status=STATUS_PROCESSING,
        pending_on=None,
        summary=None,
    )
    db.add(submission)
    db.flush()

    for document in raw.documents:
        db.add(Document(
            submission_id=submission.id,
            doc_type=document.doc_type or "document",
            filename=document.filename or "document",
            stored_path=None,
            extracted=document.extracted,
            field_sources=document.field_sources or {
                key: "rules" for key in (document.extracted or {})
                if key != "detected_doc_type"
            },
        ))

    previous = db.get(Run, previous_run_id) if previous_run_id else None
    run = Run(
        submission_id=submission.id,
        status=RUN_QUEUED,
        previous_run_id=previous_run_id,
        decision=None,
        error=None,
        attempt=(previous.attempt + 1) if previous else 1,
    )
    db.add(run)
    db.flush()

    for stage_key, _stage_function in PIPELINE:
        db.add(RunStage(
            run_id=run.id,
            stage_key=stage_key,
            status=STAGE_PENDING,
            detail={},
        ))
    db.commit()
    db.refresh(run)
    return run


def mark_stale_runs_errored(db):
    stale = db.scalars(
        select(Run).where(Run.status.in_((RUN_QUEUED, RUN_RUNNING)))
    ).all()
    for run in stale:
        run.status = RUN_ERRORED
        run.error = "StaleRun"
        run.finished_at = datetime.utcnow()
        submission = db.get(VendorSubmission, run.submission_id)
        if submission:
            submission.status = PENDING
            submission.pending_on = PENDING_INTERNAL
            submission.summary = "Processing error: needs manual review"
    db.commit()


def execute_run(run_id: int):
    db = SessionLocal()
    try:
        run = db.get(Run, run_id)
        if run is None:
            return
        submission_row = db.get(VendorSubmission, run.submission_id)
        raw_payload = submission_row.raw_payload or submission_row.payload or {}
        raw = SubmissionSchema.model_validate(raw_payload)
        if not raw.documents:
            document_rows = db.scalars(
                select(Document).where(Document.submission_id == submission_row.id).order_by(Document.id)
            ).all()
            raw.documents = [
                __import__("app.schemas", fromlist=["DocumentIn"]).DocumentIn(
                    doc_type=row.doc_type,
                    filename=row.filename,
                    extracted=row.extracted,
                    stored_path=row.stored_path,
                )
                for row in document_rows
            ]

        run.status = RUN_RUNNING
        run.error = None
        run.started_at = datetime.utcnow()
        db.commit()

        previous = None
        previous_run = None
        if run.previous_run_id:
            previous_run = db.get(Run, run.previous_run_id)
            previous_submission = db.get(VendorSubmission, previous_run.submission_id)
            codes = set(db.scalars(select(FindingRow.code).where(FindingRow.run_id == previous_run.id)).all())
            previous = PreviousAttempt(previous_run.id, previous_run.attempt, previous_submission.payload or {}, codes)
        ctx = RuleContext(db=db, submission_id=submission_row.id, previous=previous, attempt=run.attempt)
        state = RunState(submission=raw)
        if previous_run:
            state.comparison = {"previous_run_id": previous_run.id, "attempt": run.attempt, "resolved": [], "still_open": [], "new": [], "changed_fields": [], "unchanged_documents": []}
            old_payload = previous.payload or {}
            for key, value in raw.model_dump(exclude={"documents"}).items():
                before = old_payload.get(key)
                if before != value:
                    state.comparison["changed_fields"].append({"field": key, "before": before, "after": value})
        pipeline_rows = db.scalars(
            select(RunStage).where(RunStage.run_id == run_id).order_by(RunStage.id)
        ).all()

        for index, (stage_key, stage_function) in enumerate(PIPELINE):
            stage_row = next(row for row in pipeline_rows if row.stage_key == stage_key)
            stage_row.status = "running"
            stage_row.started_at = datetime.utcnow()
            stage_row.detail = {}
            db.commit()

            delay = float(os.getenv("STAGE_DELAY_SECONDS", str(STAGE_DELAY_SECONDS)))
            if delay > 0:
                time.sleep(delay)

            try:
                result = stage_function(state, ctx)
            except Exception as error:
                error_type = type(error).__name__
                stage_row.status = "failed"
                stage_row.finished_at = datetime.utcnow()
                stage_row.detail = {"error": error_type}
                run.status = RUN_ERRORED
                run.error = error_type
                run.finished_at = datetime.utcnow()

                for remaining in pipeline_rows[index + 1:]:
                    remaining.status = "skipped"
                    remaining.started_at = remaining.started_at or datetime.utcnow()
                    remaining.finished_at = datetime.utcnow()
                    remaining.detail = {}

                submission_row.status = PENDING
                submission_row.pending_on = PENDING_INTERNAL
                submission_row.summary = "Processing error: needs manual review"
                db.commit()
                return

            stage_row.status = result.status
            stage_row.finished_at = datetime.utcnow()
            stage_row.detail = {
                "checks": [
                    {"name": check.name, "passed": check.passed, "detail": check.detail}
                    for check in result.checks
                ],
            }
            for finding in result.findings:
                db.add(FindingRow(
                    run_id=run_id,
                    stage_key=stage_key,
                    code=finding.code,
                    severity=finding.severity,
                    field=finding.field,
                    message=finding.message,
                    vendor_action=finding.vendor_action,
                ))
            for finding in state.all_findings:
                if stage_key in ("completeness", "format_check", "registry_lookup", "cross_check", "risk_screen"):
                    continue
            db.commit()

        decision = state.decision
        run.decision = {
            "status": decision.status,
            "pending_on": decision.pending_on,
            "headline": decision.headline,
            "reasons": decision.reasons,
            "vendor_actions": decision.vendor_actions,
        }
        submission_row.status = decision.status
        submission_row.pending_on = decision.pending_on
        submission_row.summary = decision.headline
        submission_row.legal_name = state.submission.legal_name or submission_row.legal_name
        submission_row.country = state.submission.country or submission_row.country

        for message in state.messages:
            db.add(Message(
                submission_id=submission_row.id,
                run_id=run_id,
                subject=message.subject,
                body=message.body,
                audience=message.audience,
            ))
        if previous_run:
            old_findings = db.scalars(select(FindingRow).where(FindingRow.run_id == previous_run.id)).all()
            new_findings = db.scalars(select(FindingRow).where(FindingRow.run_id == run.id)).all()
            old_map = {(f.code, f.field): f for f in old_findings}
            new_map = {(f.code, f.field): f for f in new_findings}
            for key in old_map.keys() - new_map.keys():
                f = old_map[key]; state.comparison["resolved"].append({"code": f.code, "field": f.field, "message": f.message})
            for key in old_map.keys() & new_map.keys():
                f = new_map[key]; state.comparison["still_open"].append({"code": f.code, "field": f.field, "message": f.message})
            for key in new_map.keys() - old_map.keys():
                f = new_map[key]; state.comparison["new"].append({"code": f.code, "field": f.field, "message": f.message})
            for item in state.comparison["changed_fields"]:
                if item["field"] in {"tax_id", "pan", "account_number", "bank_code"}:
                    for side in ("before", "after"):
                        value = str(item[side] or "")
                        item[side] = "*" * max(4, len(value) - 4) + value[-4:] if value else value

        run.status = RUN_FINISHED
        run.finished_at = datetime.utcnow()
        db.commit()
    finally:
        db.close()
