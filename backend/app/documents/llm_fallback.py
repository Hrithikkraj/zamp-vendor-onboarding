from pydantic import BaseModel

from .. import llm


class ExtractedFields(BaseModel):
    legal_name: str | None = None
    tax_id: str | None = None
    pan: str | None = None
    address: str | None = None
    account_number: str | None = None
    ifsc: str | None = None
    account_holder: str | None = None
    valid_till: str | None = None
    document_date: str | None = None


def normalize(value):
    return "".join(character for character in (value or "").upper() if character.isalnum())


def fill_missing(text: str, doc_type: str, fields: dict) -> tuple[dict, list[str]]:
    missing = (
        ("tax_id", "tax_id") if doc_type == "tax_certificate"
        else ("account_number", "ifsc") if doc_type == "bank_proof"
        else ("legal_name",)
    ) if doc_type in ("tax_certificate", "bank_proof", "incorporation_proof") else ()

    missing_needed = any(field not in fields for field in missing)
    if not llm.is_available() or not missing_needed:
        return fields, []

    system = (
        "Extract only values literally written in the document text. "
        "Return null if a value is not present. Never guess."
    )
    try:
        response = llm.ask(system, [{"role": "user", "content": text}], ExtractedFields)
    except Exception:
        return fields, []

    result = dict(fields)
    notes = []
    ground = normalize(text)
    for field in ("legal_name", "tax_id", "pan", "address", "account_number", "ifsc", "account_holder", "valid_till", "document_date"):
        if field in result:
            continue
        value = getattr(response, field, None)
        if not value:
            continue
        if normalize(value) and normalize(value) in ground:
            result[field] = value
        else:
            notes.append(f"LLM suggested {field} but it is not in the document, ignored")
    return result, notes
