import re

GSTIN_PATTERN = re.compile(r"^\d{2}[A-Z]{5}\d{4}[A-Z][0-9A-Z]Z[0-9A-Z]$")
GSTIN_ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def gstin_check_character(first_14: str) -> str:
    total = 0
    for position, character in enumerate(first_14):
        product = GSTIN_ALPHABET.index(character) * (1 if position % 2 == 0 else 2)
        total += product // 36 + product % 36
    return GSTIN_ALPHABET[(36 - total % 36) % 36]


def is_valid_gstin(gstin: str) -> bool:
    """Validate a GSTIN's pattern and checksum."""
    return bool(GSTIN_PATTERN.match(gstin)) and gstin_check_character(gstin[:14]) == gstin[14]


PAN_PATTERN = re.compile(r"^[A-Z]{5}[0-9]{4}[A-Z]$")
EIN_PATTERN = re.compile(r"^\d{2}-\d{7}$")
GB_VAT_PATTERN = re.compile(r"^GB\d{9}$")
IFSC_PATTERN = re.compile(r"^[A-Z]{4}0[A-Z0-9]{6}$")
GB_SORT_CODE_PATTERN = re.compile(r"^\d{6}$")
IN_ACCOUNT_PATTERN = re.compile(r"^\d{9,18}$")


def is_valid_pan(pan: str) -> bool:
    """Validate the Indian PAN format."""
    return bool(PAN_PATTERN.match(pan or ""))


def is_valid_ein(ein: str) -> bool:
    """Validate the US EIN format."""
    return bool(EIN_PATTERN.match(ein or ""))


def is_valid_gb_vat(vat: str) -> bool:
    """Validate the GB VAT format."""
    return bool(GB_VAT_PATTERN.match(vat or ""))


def is_valid_ifsc(ifsc: str) -> bool:
    """Validate the Indian IFSC format."""
    return bool(IFSC_PATTERN.match(ifsc or ""))


def is_valid_us_routing(routing: str) -> bool:
    """Validate a US routing number and its ABA checksum."""
    if not routing or not re.fullmatch(r"\d{9}", routing):
        return False
    digits = [int(character) for character in routing]
    checksum = 3 * (digits[0] + digits[3] + digits[6]) + 7 * (digits[1] + digits[4] + digits[7]) + (digits[2] + digits[5] + digits[8])
    return checksum % 10 == 0


def is_valid_gb_sort_code(sort_code: str) -> bool:
    """Validate a GB sort code after removing dashes."""
    cleaned = re.sub(r"[- ]", "", sort_code or "")
    return bool(GB_SORT_CODE_PATTERN.match(cleaned))


def is_valid_in_account_number(account_number: str) -> bool:
    """Validate an Indian account number's digit-only length."""
    return bool(IN_ACCOUNT_PATTERN.match(account_number or ""))


def gstin_state_code_ok(gstin: str) -> bool:
    """Check that the GSTIN state code is between 01 and 38."""
    if not gstin or len(gstin) < 2 or not gstin[:2].isdigit():
        return False
    return 1 <= int(gstin[:2]) <= 38


def pan_from_gstin(gstin: str) -> str:
    """Return the PAN embedded in a GSTIN."""
    return gstin[2:12].upper() if gstin and len(gstin) >= 12 else ""


def guess_tax_id_country(value: str) -> str | None:
    """Identify whether an identifier belongs to IN, US or GB."""
    value = (value or "").strip().upper()
    if len(value) == 15 and re.match(r"^\d{2}[A-Z]{5}", value):
        return "IN"
    if is_valid_pan(value):
        return "IN"
    if is_valid_ein(value):
        return "US"
    if is_valid_gb_vat(value):
        return "GB"
    return None
