from datetime import datetime

from sqlalchemy import JSON, DateTime, Float, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from .database import Base


def now():
    return datetime.utcnow()


class VendorSubmission(Base):
    __tablename__ = "vendor_submissions"
    id: Mapped[int] = mapped_column(primary_key=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    legal_name: Mapped[str | None] = mapped_column(String)
    country: Mapped[str | None] = mapped_column(String(2))
    payload: Mapped[dict] = mapped_column(JSON)
    status: Mapped[str | None] = mapped_column(String)
    pending_on: Mapped[str | None] = mapped_column(String)
    summary: Mapped[str | None] = mapped_column(Text)
    raw_payload: Mapped[dict | None] = mapped_column(JSON)


class Run(Base):
    __tablename__ = "runs"
    id: Mapped[int] = mapped_column(primary_key=True)
    submission_id: Mapped[int] = mapped_column(ForeignKey("vendor_submissions.id"))
    started_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime)
    status: Mapped[str | None] = mapped_column(String)
    previous_run_id: Mapped[int | None] = mapped_column(ForeignKey("runs.id"))
    decision: Mapped[dict | None] = mapped_column(JSON)
    error: Mapped[str | None] = mapped_column(String)
    attempt: Mapped[int] = mapped_column(default=1)


class RunStage(Base):
    __tablename__ = "run_stages"
    id: Mapped[int] = mapped_column(primary_key=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("runs.id"))
    stage_key: Mapped[str] = mapped_column(String)
    status: Mapped[str] = mapped_column(String)
    started_at: Mapped[datetime | None] = mapped_column(DateTime)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime)
    detail: Mapped[dict | None] = mapped_column(JSON)


class Finding(Base):
    __tablename__ = "findings"
    id: Mapped[int] = mapped_column(primary_key=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("runs.id"))
    stage_key: Mapped[str] = mapped_column(String)
    code: Mapped[str] = mapped_column(String)
    severity: Mapped[str] = mapped_column(String)
    field: Mapped[str | None] = mapped_column(String)
    message: Mapped[str] = mapped_column(Text)
    vendor_action: Mapped[str | None] = mapped_column(String)


class Document(Base):
    __tablename__ = "documents"
    id: Mapped[int] = mapped_column(primary_key=True)
    submission_id: Mapped[int] = mapped_column(ForeignKey("vendor_submissions.id"))
    doc_type: Mapped[str] = mapped_column(String)
    filename: Mapped[str] = mapped_column(String)
    stored_path: Mapped[str | None] = mapped_column(String)
    extracted: Mapped[dict | None] = mapped_column(JSON)
    detected_type: Mapped[str | None] = mapped_column(String)
    method: Mapped[str | None] = mapped_column(String)
    confidence: Mapped[float | None] = mapped_column(Float)
    elapsed_ms: Mapped[float | None] = mapped_column(Float)
    field_sources: Mapped[dict | None] = mapped_column(JSON)


class Message(Base):
    __tablename__ = "messages"
    id: Mapped[int] = mapped_column(primary_key=True)
    submission_id: Mapped[int] = mapped_column(ForeignKey("vendor_submissions.id"))
    run_id: Mapped[int] = mapped_column(ForeignKey("runs.id"))
    subject: Mapped[str] = mapped_column(String)
    body: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=now)
    audience: Mapped[str] = mapped_column(String)


class TaxRegistry(Base):
    __tablename__ = "tax_registry"
    tax_id: Mapped[str] = mapped_column(String, primary_key=True)
    tax_id_type: Mapped[str] = mapped_column(String)
    country: Mapped[str] = mapped_column(String(2))
    legal_name: Mapped[str] = mapped_column(String)
    address: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String)
    registration_date: Mapped[str] = mapped_column(String)


class ExistingVendor(Base):
    __tablename__ = "existing_vendors"
    vendor_id: Mapped[str] = mapped_column(String, primary_key=True)
    legal_name: Mapped[str] = mapped_column(String)
    country: Mapped[str] = mapped_column(String(2))
    tax_id: Mapped[str] = mapped_column(String)
    bank_account_number: Mapped[str] = mapped_column(String)
    bank_code: Mapped[str] = mapped_column(String)
    status: Mapped[str] = mapped_column(String)


class SanctionsList(Base):
    __tablename__ = "sanctions_list"
    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String)
    country: Mapped[str] = mapped_column(String(2))
    reason: Mapped[str] = mapped_column(Text)


class BankDirectory(Base):
    __tablename__ = "bank_directory"
    bank_code_prefix: Mapped[str] = mapped_column(String, primary_key=True)
    bank_name: Mapped[str] = mapped_column(String)
    country: Mapped[str] = mapped_column(String(2))
