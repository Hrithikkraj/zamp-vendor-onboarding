import re
from datetime import date
from difflib import SequenceMatcher


MONTHS = {
    "jan": 1, "feb": 2, "mar": 3, "apr": 4, "may": 5, "jun": 6,
    "jul": 7, "aug": 8, "sep": 9, "oct": 10, "nov": 11, "dec": 12,
}


def parse_date(text: str | None) -> date | None:
    if not text:
        return None
    text = str(text).strip()
    patterns = [
        (r"^(\d{4})-(\d{1,2})-(\d{1,2})$", lambda m: (int(m[1]), int(m[2]), int(m[3]))),
        (r"^(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})$", lambda m: (int(m[3]), int(m[2]), int(m[1]))),
        (r"^(\d{1,2})\s+([A-Za-z]{3})[A-Za-z]*[\s,-]+(\d{4})$", lambda m: (int(m[3]), MONTHS.get(m[2].lower(), 0), int(m[1]))),
        (r"^([A-Za-z]{3})[A-Za-z]*\s+(\d{1,2}),?\s+(\d{4})$", lambda m: (int(m[3]), MONTHS.get(m[1].lower(), 0), int(m[2]))),
    ]
    for pattern, make_values in patterns:
        match = re.match(pattern, text)
        if match:
            try:
                return date(*make_values(match))
            except (TypeError, ValueError):
                return None
    return None


def pin_code(address: str | None) -> str | None:
    match = re.search(r"(\d{6})\s*$", address or "")
    return match.group(1) if match else None


def squeeze_upper(text: str | None) -> str:
    return re.sub(r"[^A-Z0-9]", "", (text or "").upper())


def same_address(first: str | None, second: str | None) -> bool:
    if not first or not second:
        return False
    score = SequenceMatcher(None, squeeze_upper(first), squeeze_upper(second)).ratio()
    if pin_code(first) or pin_code(second):
        return score >= 0.90 and pin_code(first) == pin_code(second)
    return score >= 0.90


def mask_identifier(identifier: str | None) -> str | None:
    if not identifier:
        return None
    return "•" * max(len(identifier) - 4, 0) + identifier[-4:]
