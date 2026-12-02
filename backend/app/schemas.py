from typing import Optional

from pydantic import BaseModel, Field


class DocumentIn(BaseModel):
    doc_type: Optional[str] = None
    filename: Optional[str] = None
    extracted: Optional[dict] = None
    stored_path: Optional[str] = None
    field_sources: Optional[dict] = None


class VendorSubmission(BaseModel):
    legal_name: Optional[str] = None
    trade_name: Optional[str] = None
    country: Optional[str] = None
    entity_type: Optional[str] = None
    registered_address: Optional[str] = None
    contact_name: Optional[str] = None
    contact_email: Optional[str] = None
    tax_id: Optional[str] = None
    tax_id_type: Optional[str] = None
    pan: Optional[str] = None
    bank_account_holder: Optional[str] = None
    bank_name: Optional[str] = None
    account_number: Optional[str] = None
    bank_code: Optional[str] = None
    documents: list[DocumentIn] = Field(default_factory=list)
