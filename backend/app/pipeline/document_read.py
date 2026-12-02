from pathlib import Path

from sqlalchemy import select

from ..constants import TAX_CERTIFICATE, BANK_PROOF, INCORPORATION_PROOF, DOC_LABELS
from ..documents.service import process_document
from ..models import Document
from ..rules.codes import make_finding
from ..rules.findings import CheckResult, StageResult


def read_documents(state, ctx):
    documents = state.submission.documents
    if not documents:
        return StageResult(
            "document_read",
            "skipped",
            [CheckResult("document_reading", True, "No documents were submitted")],
            [],
        )

    checks = []
    findings = []
    processed = 0
    uploads_root = (Path(__file__).resolve().parent.parent / "uploads").resolve()

    for document in documents:
        declared = document.doc_type or "document"
        document_name = DOC_LABELS.get(declared, declared)
        if document.extracted:
            document_name = DOC_LABELS.get(declared, declared)
            if not document.field_sources:
                document.field_sources = {
                    key: "rules"
                    for key in document.extracted
                    if key != "detected_doc_type"
                }
            if ctx.submission_id:
                row = ctx.db.scalar(
                    select(Document).where(
                        Document.submission_id == ctx.submission_id,
                        Document.doc_type == declared,
                    )
                )
                if row and not row.field_sources:
                    row.field_sources = document.field_sources
            checks.append(CheckResult(
                f"{declared}_supplied",
                True,
                f"Using supplied fields for {document_name}",
            ))
            processed += 1
            continue
        if not document.stored_path:
            checks.append(CheckResult(
                f"{declared}_missing",
                True,
                f"No file or fields for {declared}",
            ))
            continue

        try:
            resolved = Path(document.stored_path).resolve()
            resolved.relative_to(uploads_root)
        except (ValueError, OSError):
            result = None
            unreadable_note = "invalid path"
        else:
            if not resolved.is_file():
                result = None
                unreadable_note = "invalid path"
            else:
                try:
                    result = process_document(resolved.read_bytes(), declared)
                    unreadable_note = None
                except Exception:
                    result = None
                    unreadable_note = "invalid path"

        if result is None:
            findings.append(make_finding(
                "DOC_UNREADABLE", "document_read", declared,
                f"We could not read the {document_name}.",
                document_name=document_name,
            ))
            checks.append(CheckResult(f"{declared}_unreadable", False, unreadable_note or "Document unreadable"))
            continue

        processed += 1
        document_name = DOC_LABELS.get(declared, declared)
        checks.append(CheckResult(
            f"{declared}_method",
            True,
            f"{document_name}: read by {result.method.upper() if result.method == 'ocr' else 'text layer'} in {result.elapsed_ms / 1000:.1f} s (confidence {result.confidence:.2f})",
        ))
        if result.detected_type:
            checks.append(CheckResult(
                f"{declared}_detected",
                True,
                f"Detected as {DOC_LABELS.get(result.detected_type, result.detected_type)}",
            ))
        field_parts = [
            f"{field} ({source})"
            for field, source in result.field_sources.items()
        ]
        if field_parts:
            checks.append(CheckResult(
                f"{declared}_fields",
                True,
                "Fields found: " + ", ".join(field_parts),
            ))
        for note in result.notes:
            checks.append(CheckResult(f"{declared}_llm_note", True, note))

        if result.unreadable:
            findings.append(make_finding(
                "DOC_UNREADABLE", "document_read", declared,
                f"We could not read the {document_name}.",
                document_name=document_name,
            ))
            continue

        if result.detected_type is None:
            findings.append(make_finding(
                "DOC_TYPE_UNRECOGNISED", "document_read", declared,
                f"We could not recognise the {document_name}.",
                document_name=document_name,
            ))
            extracted = {"detected_doc_type": None}
            document.extracted = extracted
            if ctx.submission_id:
                row = ctx.db.scalar(
                    select(Document).where(
                        Document.submission_id == ctx.submission_id,
                        Document.doc_type == declared,
                    )
                )
                if row:
                    row.extracted = extracted
                    row.detected_type = None
                    row.method = result.method
                    row.confidence = float(result.confidence)
                    row.elapsed_ms = result.elapsed_ms
                    row.field_sources = result.field_sources
            continue

        extracted = dict(result.fields)
        extracted["detected_doc_type"] = result.detected_type
        document.extracted = extracted

        if ctx.submission_id:
            row = ctx.db.scalar(
                select(Document).where(
                    Document.submission_id == ctx.submission_id,
                    Document.doc_type == declared,
                )
            )
            if row:
                row.extracted = extracted
                row.detected_type = result.detected_type
                row.method = result.method
                row.confidence = result.confidence
                row.elapsed_ms = result.elapsed_ms
                row.field_sources = result.field_sources

    if not processed:
        status = "skipped"
    elif findings:
        status = "flagged"
        state.all_findings.extend(findings)
    else:
        status = "passed"
    return StageResult("document_read", status, checks, findings)
