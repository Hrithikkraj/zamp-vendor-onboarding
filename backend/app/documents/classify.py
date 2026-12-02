import re

PHRASES = {
    "tax_certificate": (
        "REGISTRATION CERTIFICATE", "GOODS AND SERVICES TAX", "GSTIN",
        "LEGAL NAME OF BUSINESS", "PRINCIPAL PLACE OF BUSINESS",
        "PERMANENT ACCOUNT NUMBER", "EMPLOYER IDENTIFICATION NUMBER",
        "VAT REGISTRATION",
    ),
    "bank_proof": (
        "CANCELLED CHEQUE", "CANCELLED", "CHEQUE", "IFSC", "A/C NO",
        "ACCOUNT NUMBER", "ACCOUNT HOLDER", "BANK LETTER", "BRANCH",
    ),
    "incorporation_proof": (
        "CERTIFICATE OF INCORPORATION", "MINISTRY OF CORPORATE AFFAIRS",
        "COMPANIES ACT", "CORPORATE IDENTITY NUMBER", "REGISTRAR OF COMPANIES",
        "COMPANIES HOUSE", "UDYAM", "SHOP AND ESTABLISHMENT",
    ),
}


def classify(lines: list[str]) -> str | None:
    text = " ".join(lines).upper()
    text = text.replace("PERMANENT ACCOUNT NUMBER", "")
    scores = {}
    for doc_type, phrases in PHRASES.items():
        score = 0
        for phrase in phrases:
            if re.search(r"(?<![A-Z0-9])" + re.escape(phrase) + r"(?![A-Z0-9])", text):
                score += 1
        scores[doc_type] = score
    ranked = sorted(scores.items(), key=lambda item: (-item[1], item[0]))
    winner, score = ranked[0]
    runner_up = ranked[1][1]
    if score >= 2 and score > runner_up:
        return winner
    return None
