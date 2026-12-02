from .intake import intake
from .document_read import read_documents
from .rule_wrappers import completeness, format_check, registry_lookup, cross_check, risk_screen
from .decision_stage import decision
from .communication import communication

PIPELINE = [
    ("intake", intake),
    ("completeness", completeness),
    ("document_read", read_documents),
    ("format_check", format_check),
    ("registry_lookup", registry_lookup),
    ("cross_check", cross_check),
    ("risk_screen", risk_screen),
    ("decision", decision),
    ("communication", communication),
]
