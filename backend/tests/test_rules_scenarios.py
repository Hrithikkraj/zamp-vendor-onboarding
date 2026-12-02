from datetime import date

import pytest

from app.demo_vendors import build_scenario
from app.rules.engine import evaluate
from app.schemas import VendorSubmission


TODAY = date(2026, 12, 1)


@pytest.mark.parametrize(
    "name,expected_status,expected_pending,required_codes,forbidden_codes",
    [
        ("happy vendor", "approved", None, [], []),
        ("bank holder suffix pass", "approved", None, [], []),
        ("bank holder mismatch", "pending", "vendor", ["BANK_NAME_MISMATCH"], []),
        ("empty submission", "pending", "vendor", ["MISSING_FIELD", "MISSING_DOCUMENT"], []),
        ("wrong country EIN", "pending", "vendor", ["TAX_ID_WRONG_COUNTRY"], ["TAX_ID_FORMAT_INVALID"]),
        ("broken GSTIN checksum", "pending", "vendor", ["GSTIN_CHECKDIGIT_INVALID"], ["TAX_ID_NOT_IN_REGISTRY"]),
        ("cancelled GSTIN", "rejected", None, ["TAX_ID_CANCELLED"], []),
        ("suspended GSTIN", "pending", "internal", ["TAX_ID_SUSPENDED"], []),
        ("unknown valid GSTIN", "pending", "internal", ["TAX_ID_NOT_IN_REGISTRY"], []),
        ("sanctions hit", "rejected", None, ["SANCTIONS_HIT"], []),
        ("shared bank account", "pending", "internal", ["BANK_ACCOUNT_SHARED"], []),
        ("expired bank proof", "pending", "vendor", ["DOC_EXPIRED"], []),
        ("proprietorship", "approved", None, [], ["MISSING_DOCUMENT"]),
        ("US vendor", "approved", None, [], []),
        ("cancelled plus missing field", "rejected", None, ["TAX_ID_CANCELLED", "MISSING_FIELD"], []),
        ("document tax ID mismatch", "pending", "vendor", ["DOC_TAX_ID_MISMATCH"], []),
    ],
)
def test_rules_scenario_table(db, name, expected_status, expected_pending, required_codes, forbidden_codes):
    submission = build_scenario(db, name, TODAY)
    evaluation = evaluate(submission, db, today=TODAY)
    codes = [finding.code for finding in evaluation.findings]

    assert evaluation.decision.status == expected_status
    assert evaluation.decision.pending_on == expected_pending
    for code in required_codes:
        if code == "MISSING_FIELD":
            assert any(found.startswith("MISSING_FIELD") or found == "MISSING_FIELD" for found in codes)
        else:
            assert code in codes
    for code in forbidden_codes:
        assert code not in codes


def test_empty_submission_never_raises(db):
    evaluation = evaluate(VendorSubmission(), db, today=TODAY)
    assert evaluation.decision.status == "pending"
    assert evaluation.decision.pending_on == "vendor"
    assert "UNSUPPORTED_COUNTRY" not in [finding.code for finding in evaluation.findings]


@pytest.mark.parametrize(
    "submission",
    [
        VendorSubmission(),
        VendorSubmission(legal_name="   ", tax_id=" ", account_number=" ", country="XX"),
        VendorSubmission(
            legal_name="X" * 10000,
            trade_name=" " * 500,
            country="??",
            tax_id="X" * 10000,
            account_number="not an account",
            bank_code="!",
            contact_email="bad@@email",
        ),
        VendorSubmission(legal_name=None, tax_id=None, account_number=None, bank_code=None),
    ],
)
def test_garbage_inputs_never_raise(db, submission):
    evaluation = evaluate(submission, db, today=TODAY)
    assert evaluation.stages
    assert evaluation.findings
    assert evaluation.decision.status in ("approved", "pending", "rejected")


def test_us_registry_stage_is_skipped(db):
    submission = build_scenario(db, "US vendor", TODAY)
    evaluation = evaluate(submission, db, today=TODAY)
    registry = next(stage for stage in evaluation.stages if stage.stage_key == "registry_lookup")
    assert registry.status == "skipped"
