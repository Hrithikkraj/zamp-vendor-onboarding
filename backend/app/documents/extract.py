import re

GSTIN_PATTERN = re.compile(r"\d{2}[A-Z]{5}\d{4}[A-Z][0-9A-Z]Z[0-9A-Z]")
PAN_PATTERN = re.compile(r"[A-Z]{5}[0-9]{4}[A-Z]")
EIN_PATTERN = re.compile(r"\d{2}-\d{7}")
VAT_PATTERN = re.compile(r"GB\d{9}")
IFSC_PATTERN = re.compile(r"[A-Z]{4}0[A-Z0-9]{6}")
GSTIN_ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"

LABELS = {
    "legal_name": (
        "LEGAL NAME", "LEGAL NAME OF BUSINESS", "COMPANY NAME",
        "NAME OF COMPANY", "REGISTERED NAME",
    ),
    "account_holder": (
        "ACCOUNT HOLDER", "A/C HOLDER", "A/C HOLDER NAME",
        "NAME OF ACCOUNT HOLDER", "BENEFICIARY",
    ),
    "address": (
        "ADDRESS", "PRINCIPAL PLACE OF BUSINESS",
        "ADDRESS OF PRINCIPAL PLACE OF BUSINESS", "REGISTERED OFFICE",
    ),
    "valid_till": (
        "VALID TILL", "VALID UPTO", "VALID UNTIL", "EXPIRY DATE", "DATE OF EXPIRY",
    ),
    "document_date": ("DATE OF ISSUE", "DATE"),
    "pan": ("PERMANENT ACCOUNT NUMBER", "PAN"),
}


def gstin_check_character(first_14: str) -> str:
    total = 0
    for position, character in enumerate(first_14):
        product = GSTIN_ALPHABET.index(character) * (1 if position % 2 == 0 else 2)
        total += product // 36 + product % 36
    return GSTIN_ALPHABET[(36 - total % 36) % 36]


def is_valid_gstin(value: str) -> bool:
    return bool(re.fullmatch(r"\d{2}[A-Z]{5}\d{4}[A-Z][0-9A-Z]Z[0-9A-Z]", value)) and gstin_check_character(value[:14]) == value[14]


def clean_gstin(text: str) -> str:
    digit_positions = {0, 1, 7, 8, 9, 10}
    letter_positions = {2, 3, 4, 5, 6, 11}
    digit_map = {"O": "0", "I": "1", "L": "1", "S": "5", "B": "8", "Z": "2"}
    letter_map = {"0": "O", "1": "I", "5": "S", "8": "B", "2": "Z"}
    characters = list(re.sub(r"[^A-Z0-9]", "", text.upper()))
    for position, character in enumerate(characters):
        if position in digit_positions:
            characters[position] = digit_map.get(character, character)
        elif position in letter_positions:
            characters[position] = letter_map.get(character, character)
    value = "".join(characters)
    if len(value) == 15 and not is_valid_gstin(value):
        last = value[14]
        alternative = digit_map.get(last) or letter_map.get(last)
        if alternative and is_valid_gstin(value[:14] + alternative):
            value = value[:14] + alternative
    return value


def extract_fields(lines: list[str], doc_type: str) -> dict:
    fields = {}
    joined = "\n".join(lines)
    label_pattern = re.compile(r"^\s*([^:]{2,60}?)\s*:\s*(.+?)\s*$")
    expanded_lines = list(lines)
    split_lines = []
    for index, line in enumerate(expanded_lines):
        compact = re.sub(r"\s+", "", line).upper()
        if ":" not in line:
            for labels_field, labels in LABELS.items():
                if any(re.sub(r"[^A-Z0-9]", "", label) in re.sub(r"[^A-Z0-9]", "", compact) for label in labels):
                    if index + 1 < len(expanded_lines):
                        split_lines.append(line + " : " + expanded_lines[index + 1])
                    break
            else:
                split_lines.append(line)
        else:
            split_lines.append(line)
    lines = split_lines

    for index, line in enumerate(lines):
        match = label_pattern.match(line)
        if not match:
            continue
        label = re.sub(r"\s+", " ", match.group(1).strip().upper())
        compact_label = re.sub(r"[^A-Z0]", "", label)
        value = match.group(2).strip()
        compact_label = re.sub(r"[^A-Z0-9]", "", label)
        if label in ("PERMANENT ACCOUNT NUMBER", "PAN"):
            pan_match = PAN_PATTERN.fullmatch(re.sub(r"\s+", "", value).upper())
            if pan_match:
                fields["pan"] = pan_match.group(0)
        for field, labels in LABELS.items():
            if label in labels or any(re.sub(r"[^A-Z0-9]", "", label_name) == compact_label for label_name in labels):
                if not value:
                    continue
                fields[field] = value
                if field == "address":
                    continuation = []
                    for next_line in lines[index + 1:index + 3]:
                        if label_pattern.match(next_line):
                            break
                        upper_next = re.sub(r"\s+", "", next_line.upper())
                        if any(marker in upper_next for marker in ("COMPANIESACT", "MINISTRYOF", "CORPORATEIDENTITY", "CERTIFICATEOF")):
                            break
                        if next_line.strip():
                            continuation.append(next_line.strip())
                    if continuation:
                        fields[field] = value + " " + " ".join(continuation)

    whole_upper = re.sub(r"\s+", " ", joined).upper()
    compact = re.sub(r"[^A-Z0-9]", "", whole_upper)

    if doc_type == "tax_certificate":
        gstin_matches = GSTIN_PATTERN.findall(compact)
        if gstin_matches:
            fields["tax_id"] = clean_gstin(gstin_matches[0])
        else:
            ein_matches = EIN_PATTERN.findall(joined.upper())
            vat_matches = VAT_PATTERN.findall(re.sub(r"\s+", "", joined).upper())
            if ein_matches:
                fields["tax_id"] = ein_matches[0]
            elif vat_matches:
                fields["tax_id"] = vat_matches[0]
        pan_matches = PAN_PATTERN.findall(compact)
        if pan_matches and "pan" not in fields:
            fields["pan"] = pan_matches[0]

    if doc_type == "bank_proof":
        ifsc_matches = IFSC_PATTERN.findall(compact)
        if ifsc_matches:
            fields["ifsc"] = ifsc_matches[0]
        account_pattern = re.compile(
            r"(?:A/C\s*NO|ACCOUNT\s*(?:NO|NUMBER)?|ACCOUNT)\s*[:\-]?\s*([0-9][0-9 \-]{8,17}[0-9])",
            re.IGNORECASE,
        )
        account_match = account_pattern.search(joined)
        if account_match:
            digits = re.sub(r"\D", "", account_match.group(1))
            if 9 <= len(digits) <= 18:
                fields["account_number"] = digits

    return fields
