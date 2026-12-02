APPROVED = "approved"
PENDING = "pending"
REJECTED = "rejected"

PENDING_VENDOR = "vendor"
PENDING_INTERNAL = "internal"

SEVERITY_BLOCK = "block"
SEVERITY_FIX = "fix"
SEVERITY_REVIEW = "review"
SEVERITY_INFO = "info"

STAGE_PENDING = "pending"
STAGE_RUNNING = "running"
STAGE_PASSED = "passed"
STAGE_FLAGGED = "flagged"
STAGE_FAILED = "failed"
STAGE_SKIPPED = "skipped"

TAX_CERTIFICATE = "tax_certificate"
BANK_PROOF = "bank_proof"
INCORPORATION_PROOF = "incorporation_proof"

DOC_LABELS = {
    TAX_CERTIFICATE: "tax registration certificate",
    BANK_PROOF: "bank proof (cancelled cheque or bank letter)",
    INCORPORATION_PROOF: "incorporation or business registration proof",
}

PIPELINE_INTAKE = "intake"
PIPELINE_COMPLETENESS = "completeness"
PIPELINE_DOCUMENT_READ = "document_read"
PIPELINE_FORMAT_CHECK = "format_check"
PIPELINE_REGISTRY_LOOKUP = "registry_lookup"
PIPELINE_CROSS_CHECK = "cross_check"
PIPELINE_RISK_SCREEN = "risk_screen"
PIPELINE_DECISION = "decision"
PIPELINE_COMMUNICATION = "communication"

STAGE_KEYS = [
    PIPELINE_INTAKE,
    PIPELINE_COMPLETENESS,
    PIPELINE_DOCUMENT_READ,
    PIPELINE_FORMAT_CHECK,
    PIPELINE_REGISTRY_LOOKUP,
    PIPELINE_CROSS_CHECK,
    PIPELINE_RISK_SCREEN,
    PIPELINE_DECISION,
    PIPELINE_COMMUNICATION,
]

RUN_QUEUED = "queued"
RUN_RUNNING = "running"
RUN_FINISHED = "finished"
RUN_ERRORED = "errored"

STATUS_PROCESSING = "processing"
AUDIENCE_VENDOR = "vendor"
AUDIENCE_INTERNAL = "internal"

STAGE_LABELS = {
    "intake": "Receive submission",
    "completeness": "Check completeness",
    "document_read": "Read documents",
    "format_check": "Check formats",
    "registry_lookup": "Verify tax registry",
    "cross_check": "Cross-check details",
    "risk_screen": "Screen risk",
    "decision": "Make decision",
    "communication": "Prepare messages",
}
