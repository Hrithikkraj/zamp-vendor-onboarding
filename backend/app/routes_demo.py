from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request
from datetime import date

from .database import get_db
from .demo_vendors import SCENARIO_REGISTRY, FILE_SCENARIO_DOC_TYPES, build_scenario, happy_vendor
from .pipeline.runner import create_run, execute_run
from .pipeline.uploads import save_bytes
from .models import Document, VendorSubmission as SubmissionRow
from .schemas import DocumentIn
from pathlib import Path
from fastapi.responses import FileResponse

router = APIRouter(prefix="/api/demo", tags=["demo"])

SAMPLE_ROOT = Path(__file__).resolve().parent.parent / "sample_docs"


@router.get("/sample-vendor")
def sample_vendor(db=Depends(get_db)):
    vendor = happy_vendor(db, date(2026, 12, 1))
    data = vendor.model_dump()
    data["documents"] = []
    return data


@router.get("/sample-sets")
def sample_sets():
    if not SAMPLE_ROOT.is_dir():
        return []
    result = []
    for folder in sorted(SAMPLE_ROOT.iterdir(), key=lambda item: item.name):
        if not folder.is_dir():
            continue
        item = next((entry for entry in SCENARIO_REGISTRY if entry["key"] == folder.name), None)
        title = item["title"] if item else folder.name
        files = []
        for path in sorted(folder.iterdir(), key=lambda item: item.name):
            if not path.is_file():
                continue
            if "_tax_certificate" in path.name:
                doc_type = "tax_certificate"
            elif "_bank_proof" in path.name:
                doc_type = "bank_proof"
            elif "_incorporation_proof" in path.name:
                doc_type = "incorporation_proof"
            else:
                continue
            files.append({"doc_type": doc_type, "filename": path.name})
        result.append({"key": folder.name, "title": title, "files": files})
    return result


@router.get("/sample-sets/{key}/{filename}")
def sample_set_file(request: Request, key: str, filename: str):
    raw_path = request.url.path
    if "/." in raw_path or "%2e" in raw_path.lower() or "%2f" in raw_path.lower() or "%5c" in raw_path.lower():
        raise HTTPException(status_code=404, detail="Sample file not found")
    if key in ("", ".", "..") or filename in ("", ".", "..", "...") or "\\" in key or "\\" in filename or "/" in key or "/" in filename or "%2e" in key.lower() or "%2e" in filename.lower():
        raise HTTPException(status_code=404, detail="Sample file not found")
    folder = SAMPLE_ROOT / key
    if not folder.is_dir() or key not in {item.name for item in SAMPLE_ROOT.iterdir() if item.is_dir()}:
        raise HTTPException(status_code=404, detail="Sample file not found")
    allowed = {item.name for item in folder.iterdir() if item.is_file()}
    if filename not in allowed:
        raise HTTPException(status_code=404, detail="Sample file not found")
    path = (folder / filename).resolve()
    try:
        path.relative_to(folder.resolve())
    except ValueError:
        raise HTTPException(status_code=404, detail="Sample file not found")
    media_type = "application/pdf" if path.suffix.lower() == ".pdf" else "image/png" if path.suffix.lower() == ".png" else None
    if media_type is None:
        raise HTTPException(status_code=404, detail="Sample file not found")
    return FileResponse(path, media_type=media_type, filename=filename)


@router.get("/scenarios")
def demo_scenarios():
    return [
        {
            "key": item["key"],
            "title": item["title"],
            "what": item["description"],
            "expected_status": item["expected_status"],
            "uses_files": item.get("uses_files", False),
        }
        for item in SCENARIO_REGISTRY
    ]


@router.post("/scenarios/{key}/run", status_code=202)
def run_demo_scenario(key: str, background_tasks: BackgroundTasks, db=Depends(get_db)):
    item = next((item for item in SCENARIO_REGISTRY if item["key"] == key), None)
    if item is None:
        raise HTTPException(status_code=404, detail="Demo scenario not found")
    if item.get("uses_files"):
        submission = happy_vendor(db, date(2026, 12, 1))
        submission.documents = []
        declarations = FILE_SCENARIO_DOC_TYPES[key]
    else:
        submission = build_scenario(db, item["name"], date(2026, 12, 1))

    run = create_run(db, submission)
    if item.get("uses_files"):
        folder = Path(__file__).resolve().parent.parent / "sample_docs" / key
        files = sorted(folder.iterdir(), key=lambda path: path.name)
        stored = []
        for file_path, doc_type in zip(files, declarations):
            stored_path = save_bytes(run.submission_id, file_path.name, file_path.read_bytes())
            stored.append((doc_type, file_path.name, stored_path))
            db.add(Document(
                submission_id=run.submission_id,
                doc_type=doc_type,
                filename=file_path.name,
                stored_path=stored_path,
                extracted=None,
            ))
        submission_row = db.get(SubmissionRow, run.submission_id)
        raw_payload = submission.model_dump()
        raw_payload["documents"] = [
            {
                "doc_type": doc_type,
                "filename": filename,
                "extracted": None,
                "stored_path": stored_path,
            }
            for doc_type, filename, stored_path in stored
        ]
        submission_row.raw_payload = raw_payload
        db.commit()
    background_tasks.add_task(execute_run, run.id)
    return {"submission_id": run.submission_id, "run_id": run.id}
