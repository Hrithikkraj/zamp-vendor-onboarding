import json
from pathlib import Path

from fastapi import UploadFile, Request
from fastapi.responses import FileResponse

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse, JSONResponse, FileResponse
from fastapi.encoders import jsonable_encoder
from sqlalchemy import func, select

from .constants import (
    APPROVED, PENDING, REJECTED, STATUS_PROCESSING, STAGE_LABELS,
    PENDING_VENDOR, PENDING_INTERNAL, RUN_FINISHED, RUN_ERRORED,
)
from .rules.codes import CODES
from .database import get_db
from .models import Document, Finding, Run, RunStage, VendorSubmission
from .pipeline.uploads import save_bytes, detect_magic
from .pipeline.events import iter_run_events
from .pipeline.runner import create_run, execute_run
from .pipeline.serialize import run_to_dict, _duration_ms
from .schemas import VendorSubmission as SubmissionSchema

router = APIRouter(prefix="/api", tags=["runs"])


@router.post("/submissions/upload", status_code=202)
async def submit_upload(
    request: Request,
    background_tasks: BackgroundTasks,
    db=Depends(get_db),
):
    form = await request.form()
    payload_value = form.get("payload", "{}")
    doc_types = form.getlist("doc_types")
    files = form.getlist("files")
    if not isinstance(files, list):
        files = [files]

    if isinstance(payload_value, UploadFile):
        payload_value.file.seek(0)
        payload_text = payload_value.file.read().decode("utf-8").strip()
    elif isinstance(payload_value, str):
        payload_text = payload_value.strip()
    else:
        payload_text = "{}"
    if len(files) > 6:
        raise HTTPException(status_code=400, detail="A maximum of 6 files is allowed")
    if len(files) != len(doc_types):
        raise HTTPException(status_code=400, detail="The number of files and doc_types must match")
    try:
        raw_dict = json.loads(payload_text)
        if not isinstance(raw_dict, dict):
            raise ValueError
        submission_schema = SubmissionSchema.model_validate(raw_dict)
    except Exception:
        raise HTTPException(status_code=400, detail="payload must be valid JSON for VendorSubmission")

    submission_schema.documents = []
    run = create_run(db, submission_schema)
    submission_row = db.get(VendorSubmission, run.submission_id)
    stored_documents = []
    try:
        for upload, doc_type in zip(files, doc_types):
            data = await upload.read()
            if detect_magic(data) is None:
                raise ValueError("Unsupported file; upload a PNG, JPEG or PDF")
            stored_path = save_bytes(run.submission_id, upload.filename or "document", data)
            stored_documents.append((doc_type, upload.filename, stored_path))
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error))

    raw_payload = submission_schema.model_dump()
    raw_payload["documents"] = [
        {
            "doc_type": doc_type,
            "filename": filename,
            "extracted": None,
            "stored_path": stored_path,
        }
        for doc_type, filename, stored_path in stored_documents
    ]

    submission_row.raw_payload = raw_payload
    for doc_type, filename, stored_path in stored_documents:
        db.add(Document(
            submission_id=run.submission_id,
            doc_type=doc_type,
            filename=filename or "document",
            stored_path=stored_path,
            extracted=None,
        ))
    db.commit()

    background_tasks.add_task(execute_run, run.id)
    return {"submission_id": run.submission_id, "run_id": run.id}


@router.get("/documents/{document_id}/file")
def get_document_file(document_id: int, db=Depends(get_db)):
    document = db.get(Document, document_id)
    if document is None or not document.stored_path:
        raise HTTPException(status_code=404, detail="Document not found")
    uploads_root = (Path(__file__).resolve().parent / "uploads").resolve()
    try:
        stored = Path(document.stored_path).resolve()
        stored.relative_to(uploads_root)
    except (ValueError, OSError):
        raise HTTPException(status_code=404, detail="Document not found")
    if not stored.is_file():
        raise HTTPException(status_code=404, detail="Document not found")
    data = stored.read_bytes()
    kind = detect_magic(data)
    media_type = {"pdf": "application/pdf", "png": "image/png", "jpg": "image/jpeg"}.get(kind)
    if media_type is None:
        raise HTTPException(status_code=404, detail="Document not found")
    return FileResponse(stored, media_type=media_type, filename=document.filename)


@router.post("/submissions", status_code=202)
def submit(raw: SubmissionSchema, background_tasks: BackgroundTasks, db=Depends(get_db)):
    run = create_run(db, raw)
    background_tasks.add_task(execute_run, run.id)
    return {"submission_id": run.submission_id, "run_id": run.id}


@router.get("/runs/{run_id}")
def get_run(run_id: int, db=Depends(get_db)):
    snapshot = run_to_dict(db, run_id)
    if snapshot is None:
        raise HTTPException(status_code=404, detail="Run not found")
    return snapshot


@router.get("/runs/{run_id}/events")
def run_events(run_id: int, db=Depends(get_db)):
    if db.get(Run, run_id) is None:
        raise HTTPException(status_code=404, detail="Run not found")

    def generate():
        for event in iter_run_events(run_id):
            yield f"event: {event['event']}\n"
            if "data" in event:
                yield "data: " + json.dumps(event["data"], default=str) + "\n"
            yield "\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"},
    )


@router.get("/runs")
def list_runs(
    q: str | None = None,
    status: str | None = Query(default=None, pattern="^(approved|pending_vendor|pending_internal|rejected|processing)$"),
    offset: int = Query(default=0, ge=0),
    limit: int = Query(default=25, ge=1, le=100),
    db=Depends(get_db),
):
    all_runs = db.scalars(select(Run).order_by(Run.started_at.desc(), Run.id.desc())).all()
    query = q.strip().casefold() if q else ""
    runs = []
    for run in all_runs:
        submission = db.get(VendorSubmission, run.submission_id)
        if query and query not in (submission.legal_name or "").casefold():
            continue
        row_status = run.decision.get("status") if run.decision else ("processing" if run.status in ("queued", "running") else run.status)
        pending_on = run.decision.get("pending_on") if run.decision else None
        if status:
            if status == "pending_vendor" and not (row_status == PENDING and pending_on == PENDING_VENDOR):
                continue
            if status == "pending_internal" and not (row_status == PENDING and pending_on == PENDING_INTERNAL):
                continue
            if status == "processing" and row_status != "processing":
                continue
            if status in ("approved", "rejected") and row_status != status:
                continue
        runs.append(run)
    total = len(runs)
    runs = runs[offset:offset + limit]
    rows = []
    for run in runs:
        submission = db.get(VendorSubmission, run.submission_id)
        counts = {}
        for severity in ("block", "fix", "review", "info"):
            counts[severity] = db.scalar(
                select(func.count()).select_from(Finding).where(
                    Finding.run_id == run.id,
                    Finding.severity == severity,
                )
            ) or 0
        pending_on = run.decision.get("pending_on") if run.decision else None
        row_status = run.decision.get("status") if run.decision else ("processing" if run.status in ("queued", "running") else run.status)
        rows.append({
            "run_id": run.id,
            "submission_id": run.submission_id,
            "legal_name": submission.legal_name,
            "country": submission.country,
            "status": row_status,
            "pending_on": pending_on,
            "submitted_at": run.started_at.isoformat() if run.started_at else None,
            "created/started time": run.started_at.isoformat() if run.started_at else None,
            "duration_ms": _duration_ms(run),
            "finding_counts": counts,
            "findings_by_severity": counts,
        })
        if len(rows) >= limit:
            break
    return JSONResponse(content=jsonable_encoder(rows), headers={"X-Total-Count": str(total)})


@router.get("/stats")
def stats(db=Depends(get_db)):
    runs = db.scalars(select(Run)).all()
    total = len(runs)
    counts = {APPROVED: 0, PENDING: 0, REJECTED: 0, "processing": 0}
    pending_vendor = 0
    pending_internal = 0
    durations = []
    for run in runs:
        duration = _duration_ms(run)
        if run.status in ("queued", "running"):
            counts["processing"] += 1
        elif run.status == RUN_ERRORED:
            counts["processing"] += 1
        elif run.decision:
            status = run.decision["status"]
            counts[status] = counts.get(status, 0) + 1
            if status == PENDING:
                if run.decision.get("pending_on") == PENDING_VENDOR:
                    pending_vendor += 1
                elif run.decision.get("pending_on") == PENDING_INTERNAL:
                    pending_internal += 1
        if run.finished_at:
            durations.append(duration)

    code_rows = db.execute(
        select(Finding.code, func.count(Finding.id))
        .group_by(Finding.code)
        .order_by(func.count(Finding.id).desc(), Finding.code)
        .limit(8)
    ).all()
    top = []
    for code, count in code_rows:
        severity, title, _action = CODES.get(code, ("info", code, None))
        top.append({"code": code, "title": title, "severity": severity, "count": count})

    finished = [run for run in runs if run.status == RUN_FINISHED]
    approved_finished = sum(
        1 for run in finished
        if run.decision and run.decision.get("status") == APPROVED
    )
    approval_rate = approved_finished / len(finished) if finished else 0.0

    return {
        "total": total,
        "approved": counts[APPROVED],
        "pending_vendor": pending_vendor,
        "pending_internal": pending_internal,
        "rejected": counts[REJECTED],
        "processing": counts["processing"],
        "avg_duration_ms": int(sum(durations) / len(durations)) if durations else 0,
        "approval_rate": approval_rate,
        "top_finding_codes": top,
    }


@router.get("/stats/timeline")
def stats_timeline(days: int = Query(default=14, ge=1, le=365), db=Depends(get_db)):
    from datetime import date, timedelta
    today = date.today()
    totals = {today - timedelta(days=index): {"approved": 0, "pending": 0, "rejected": 0} for index in range(days - 1, -1, -1)}
    runs = db.scalars(select(Run)).all()
    for run in runs:
        if not run.started_at:
            continue
        day = run.started_at.date()
        if day not in totals:
            continue
        if run.decision:
            status = run.decision.get("status")
            if status == APPROVED:
                totals[day]["approved"] += 1
            elif status == PENDING:
                totals[day]["pending"] += 1
            elif status == REJECTED:
                totals[day]["rejected"] += 1
    return [
        {"date": day.isoformat(), **totals[day]}
        for day in sorted(totals)
    ]


@router.get("/stats/stages")
def stats_stages(db=Depends(get_db)):
    from .constants import STAGE_KEYS
    rows = []
    finished = db.scalars(select(Run).where(Run.status == RUN_FINISHED)).all()
    for stage_key in STAGE_KEYS:
        durations = []
        count = 0
        for run in finished:
            stage = db.scalar(
                select(RunStage).where(
                    RunStage.run_id == run.id,
                    RunStage.stage_key == stage_key,
                    RunStage.started_at.is_not(None),
                    RunStage.finished_at.is_not(None),
                )
            )
            if stage:
                count += 1
                durations.append(max(0, int((stage.finished_at - stage.started_at).total_seconds() * 1000)))
        rows.append({
            "stage_key": stage_key,
            "label": STAGE_LABELS.get(stage_key, stage_key),
            "avg_ms": int(sum(durations) / len(durations)) if durations else 0,
            "runs": count,
        })
    return rows


def mask_text(value):
    if value is None:
        return None
    text = str(value)
    return "*" * max(4, len(text) - 4) + text[-4:] if len(text) > 4 else "****"


def mask_identifiers(value):
    sensitive = {"tax_id", "pan", "account_number", "bank_account_number"}
    if isinstance(value, dict):
        return {
            key: mask_text(item) if key.casefold() in sensitive and item else mask_identifiers(item)
            for key, item in value.items()
        }
    if isinstance(value, list):
        return [mask_identifiers(item) for item in value]
    return value


@router.get("/runs/{run_id}/report")
def run_report(run_id: int, db=Depends(get_db)):
    run = db.get(Run, run_id)
    if run is None:
        raise HTTPException(status_code=404, detail="Run not found")
    snapshot = run_to_dict(db, run_id)
    submission = db.get(VendorSubmission, run.submission_id)
    payload = dict(submission.raw_payload or submission.payload or {})
    payload = mask_identifiers(payload)
    documents = []
    for document in db.scalars(select(Document).where(Document.submission_id == run.submission_id).order_by(Document.id)).all():
        documents.append({
            "id": document.id,
            "doc_type": document.doc_type,
            "filename": document.filename,
            "detected_type": document.detected_type,
            "method": document.method,
            "confidence": float(document.confidence) if document.confidence is not None else None,
            "elapsed_ms": float(document.elapsed_ms) if document.elapsed_ms is not None else None,
            "extracted": mask_identifiers(document.extracted),
        })
    report = {
        "run": {
            "run_id": run.id,
            "submission_id": run.submission_id,
            "status": run.status,
            "started_at": run.started_at.isoformat() if run.started_at else None,
            "finished_at": run.finished_at.isoformat() if run.finished_at else None,
            "duration_ms": snapshot["duration_ms"],
        },
        "payload": payload,
        "stages": snapshot["stages"],
        "decision": snapshot["decision"],
        "messages": snapshot["messages"],
        "documents": documents,
    }
    return JSONResponse(
        content=jsonable_encoder(report),
        headers={"Content-Disposition": f'attachment; filename="vendor-onboarding-run-{run_id}.json"'},
    )
