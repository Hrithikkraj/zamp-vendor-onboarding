import re

from ..schemas import VendorSubmission
from ..rules.findings import CheckResult, StageResult


def _collapse(text):
    if text is None:
        return None
    return re.sub(r"\s+", " ", str(text).strip())


def clean_submission(raw: VendorSubmission) -> VendorSubmission:
    data = raw.model_dump()
    text_fields = [
        "legal_name", "trade_name", "entity_type", "registered_address",
        "contact_name", "bank_account_holder", "bank_name",
    ]
    for field_name in text_fields:
        if data.get(field_name) is not None:
            data[field_name] = _collapse(data[field_name])

    for field_name in ("country", "tax_id", "tax_id_type", "pan", "bank_code"):
        if data.get(field_name) is not None:
            value = _collapse(data[field_name])
            data[field_name] = value.upper() if value else value

    if data.get("account_number") is not None:
        value = re.sub(r"[- ]", "", str(data["account_number"]).strip())
        data["account_number"] = value
    if data.get("contact_email") is not None:
        value = _collapse(data["contact_email"])
        data["contact_email"] = value.lower() if value else value
    if data.get("tax_id") is not None:
        data["tax_id"] = re.sub(r"\s", "", data["tax_id"])
    if data.get("pan") is not None:
        data["pan"] = re.sub(r"\s", "", data["pan"])

    return VendorSubmission.model_validate(data)


def intake(state, ctx):
    raw = state.submission
    cleaned = clean_submission(raw)
    checks = []

    raw_data = raw.model_dump()
    cleaned_data = cleaned.model_dump()
    for field_name in raw_data:
        if field_name == "documents":
            continue
        before = raw_data.get(field_name)
        after = cleaned_data.get(field_name)
        if before != after:
            checks.append(CheckResult(
                field_name,
                True,
                f"{field_name}: '{before}' -> '{after}'",
            ))

    checks.append(CheckResult(
        "payload_received",
        True,
        f"{len(raw_data) - 1} fields received, {len(cleaned.documents)} documents received",
    ))
    state.submission = cleaned
    return StageResult("intake", "passed", checks, [])
