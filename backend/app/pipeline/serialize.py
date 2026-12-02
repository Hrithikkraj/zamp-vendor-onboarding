from datetime import datetime

from sqlalchemy import select

from ..constants import STAGE_LABELS, RUN_FINISHED, RUN_ERRORED
from ..database import SessionLocal
from ..models import Finding as FindingRow
from ..models import Document, Message, Run, RunStage, VendorSubmission


def _iso(value):
    return value.isoformat() if isinstance(value, datetime) else value


def _duration_ms(run):
    if not run.started_at:
        return 0
    end = run.finished_at or datetime.utcnow()
    return max(0, int((end - run.started_at).total_seconds() * 1000))


def run_to_dict(db, run_id: int) -> dict:
    run = db.get(Run, run_id)
    if run is None:
        return None
    submission = db.get(VendorSubmission, run.submission_id)
    stage_rows = db.scalars(
        select(RunStage).where(RunStage.run_id == run_id).order_by(RunStage.id)
    ).all()

    stages = []
    for row in stage_rows:
        detail = row.detail or {}
        finding_rows = db.scalars(
            select(FindingRow).where(
                FindingRow.run_id == run_id,
                FindingRow.stage_key == row.stage_key,
            )
        ).all()
        stages.append({
            "key": row.stage_key,
            "label": STAGE_LABELS.get(row.stage_key, row.stage_key),
            "status": row.status,
            "started_at": _iso(row.started_at),
            "finished_at": _iso(row.finished_at),
            "checks": detail.get("checks", []),
            "findings": [
                {
                    "code": finding.code,
                    "severity": finding.severity,
                    "field": finding.field,
                    "message": finding.message,
                    "vendor_action": finding.vendor_action,
                }
                for finding in finding_rows
            ],
            "error": detail.get("error"),
        })

    message_rows = db.scalars(
        select(Message).where(Message.run_id == run_id).order_by(Message.id)
    ).all()
    document_rows = db.scalars(
        select(Document).where(Document.submission_id == run.submission_id).order_by(Document.id)
    ).all()
    decision = run.decision
    if decision is None:
        decision = None

    display_status = run.status
    if run.status in (RUN_FINISHED, RUN_ERRORED):
        display_status = run.status

    return {
        "run_id": run.id,
        "attempt": run.attempt,
        "previous_run_id": run.previous_run_id,
        "submission_id": run.submission_id,
        "vendor": {
            "legal_name": submission.legal_name,
            "country": submission.country,
        },
        "status": display_status,
        "started_at": _iso(run.started_at),
        "finished_at": _iso(run.finished_at),
        "duration_ms": _duration_ms(run),
        "stages": stages,
        "decision": decision,
        "comparison": _comparison(db, run),
        "messages": [
            {
                "audience": message.audience,
                "subject": message.subject,
                "body": message.body,
            }
            for message in message_rows
        ],
        "documents": [
            {
                "id": document.id,
                "doc_type": document.doc_type,
                "filename": document.filename,
                "detected_type": document.detected_type,
                "method": document.method,
                "confidence": float(document.confidence) if document.confidence is not None else None,
                "elapsed_ms": float(document.elapsed_ms) if document.elapsed_ms is not None else None,
                "extracted": document.extracted,
                "field_sources": document.field_sources or {},
            }
            for document in document_rows
        ],
    }


def _comparison(db, run):
    if not run.previous_run_id:
        return None
    previous = db.get(Run, run.previous_run_id)
    current_submission = db.get(VendorSubmission, run.submission_id)
    old_submission = db.get(VendorSubmission, previous.submission_id)
    old_findings = db.scalars(select(FindingRow).where(FindingRow.run_id == previous.id)).all()
    new_findings = db.scalars(select(FindingRow).where(FindingRow.run_id == run.id)).all()
    old = {(f.code, f.field): f for f in old_findings}; new = {(f.code, f.field): f for f in new_findings}
    def item(f): return {"code": f.code, "field": f.field, "message": f.message}
    changed = []
    for key in set(old_submission.payload or {}) | set(current_submission.payload or {}):
        before=(old_submission.payload or {}).get(key); after=(current_submission.payload or {}).get(key)
        if before != after and key != "documents":
            if key in {"tax_id", "pan", "account_number", "bank_code"}:
                before = "*" * max(4,len(str(before))-4)+str(before)[-4:] if before else before
                after = "*" * max(4,len(str(after))-4)+str(after)[-4:] if after else after
            changed.append({"field":key,"before":before,"after":after})
    return {"previous_run_id":previous.id,"attempt":run.attempt,"resolved":[item(f) for k,f in old.items() if k not in new],"still_open":[item(f) for k,f in new.items() if k in old],"new":[item(f) for k,f in new.items() if k not in old],"changed_fields":changed,"unchanged_documents":[]}
