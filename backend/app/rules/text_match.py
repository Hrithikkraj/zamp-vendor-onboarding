import re
from difflib import SequenceMatcher

from pydantic import BaseModel

from .thresholds import NAME_MATCH, NAME_SIMILAR


class NameMatch(BaseModel):
    score: float
    level: str


LEGAL_SUFFIX_TOKENS = {
    "pvt", "private", "ltd", "limited", "llp", "inc", "incorporated",
    "llc", "corp", "corporation", "co", "company", "gmbh", "plc", "opc",
}


def normalise_company_name(text: str) -> str:
    if not text:
        return ""
    lowered = text.lower().replace("&", " and ")
    words = re.findall(r"[a-z0-9]+", lowered)
    core = [word for word in words if word not in LEGAL_SUFFIX_TOKENS]
    return " ".join(sorted(core))


def name_candidates(text: str) -> list[str]:
    if not text:
        return []
    candidates = [text]
    match = re.match(r"^(.+?)\s*\(\s*Prop\.?\s*(.+?)\s*\)$", text, re.IGNORECASE)
    if match:
        candidates.extend([match.group(1).strip(), match.group(2).strip()])
    return list(dict.fromkeys(candidate for candidate in candidates if candidate))


def compare_names(a: str | None, b: str | None) -> NameMatch:
    if not a or not b:
        return NameMatch(score=0.0, level="mismatch")
    best = 0.0
    for first in name_candidates(a):
        for second in name_candidates(b):
            normalised_first = normalise_company_name(first)
            normalised_second = normalise_company_name(second)
            if not normalised_first or not normalised_second:
                continue
            score = SequenceMatcher(None, normalised_first, normalised_second).ratio()
            best = max(best, score)
    level = "match" if best >= NAME_MATCH else "similar" if best >= NAME_SIMILAR else "mismatch"
    return NameMatch(score=round(best, 4), level=level)
