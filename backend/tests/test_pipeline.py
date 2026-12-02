from datetime import date

import pytest
import os
import threading
from sqlalchemy import select

from app.constants import PENDING_INTERNAL
from app.database import SessionLocal
from app.demo_vendors import SCENARIO_REGISTRY, build_scenario
from app.models import Message, Run, RunStage, VendorSubmission as SubmissionRow
from app.pipeline.events import iter_run_events
from app.pipeline.runner import create_run, execute_run, mark_stale_runs_errored
from app.rules.engine import evaluate
from app.schemas import VendorSubmission
from app.pipeline.serialize import run_to_dict


TODAY = date(2026, 12, 1)
PIPELINE_KEYS = [
    "intake", "completeness", "document_read", "format_check",
    "registry_lookup", "cross_check", "risk_screen", "decision", "communication",
]


def test_happy_run(db):
    submission = build_scenario(db, "happy vendor", TODAY)
    run = create_run(db, submission)
    execute_run(run.id)
    with SessionLocal() as fresh:
        saved = fresh.get(Run, run.id)
        stages = fresh.scalars(select(RunStage).where(RunStage.run_id == run.id).order_by(RunStage.id)).all()
        row = fresh.get(SubmissionRow, saved.submission_id)
        messages = fresh.scalars(select(Message).where(Message.run_id == run.id)).all()
        assert [stage.stage_key for stage in stages] == PIPELINE_KEYS
        assert all(stage.status not in ("pending", "running") for stage in stages)
        assert saved.status == "finished"
        assert row.status == "approved"
        assert len(messages) == 1


@pytest.mark.parametrize("item", [item for item in SCENARIO_REGISTRY if not item.get("uses_files")])
def test_pipeline_parity(db, item):
    submission = build_scenario(db, item["name"], TODAY)
    direct = evaluate(submission, db, today=TODAY)
    run = create_run(db, submission)
    execute_run(run.id)
    with SessionLocal() as fresh:
        saved = fresh.get(Run, run.id)
        pipeline_codes = {
            finding.code
            for finding in fresh.scalars(
                select(__import__("app.models", fromlist=["Finding"]).Finding).where(
                    __import__("app.models", fromlist=["Finding"]).Finding.run_id == run.id
                )
            ).all()
        }
    assert saved.decision["status"] == direct.decision.status
    assert saved.decision["pending_on"] == direct.decision.pending_on
    assert pipeline_codes == {finding.code for finding in direct.findings}


def test_intake_cleans_messy_values(db):
    submission = VendorSubmission(
        legal_name="  VN-12   Traders  ",
        country=" in ",
        tax_id=" 29aBcde0001f1Z9 ",
        pan=" abcdE1234f ",
        account_number="1234-5678-9012",
        contact_email="  USER@EXAMPLE.COM ",
        bank_code=" hdfc0123456 ",
    )
    run = create_run(db, submission)
    execute_run(run.id)
    with SessionLocal() as fresh:
        stage = fresh.scalars(
            select(RunStage).where(
                RunStage.run_id == run.id,
                RunStage.stage_key == "intake",
            )
        ).first()
        assert stage.detail["checks"]
        saved = fresh.get(SubmissionRow, fresh.get(Run, run.id).submission_id)
        assert saved.raw_payload["account_number"] == "1234-5678-9012"


def test_error_handling(monkeypatch, db):
    submission = build_scenario(db, "happy vendor", TODAY)
    run = create_run(db, submission)
    import app.pipeline.stages as stages_module

    def broken(state, ctx):
        raise RuntimeError("synthetic")

    stages_module.PIPELINE[4] = ("registry_lookup", broken)
    try:
        execute_run(run.id)
    finally:
        stages_module.PIPELINE[4] = ("registry_lookup", __import__("app.pipeline.rule_wrappers", fromlist=["registry_lookup"]).registry_lookup)
    with SessionLocal() as fresh:
        saved = fresh.get(Run, run.id)
        rows = fresh.scalars(select(RunStage).where(RunStage.run_id == run.id).order_by(RunStage.id)).all()
        row = fresh.get(SubmissionRow, saved.submission_id)
        assert saved.status == "errored"
        assert saved.error == "RuntimeError"
        assert rows[4].status == "failed"
        assert all(stage.status == "skipped" for stage in rows[5:])
        assert row.status == "pending"
        assert row.pending_on == PENDING_INTERNAL


def test_stale_cleanup(db):
    submission = build_scenario(db, "happy vendor", TODAY)
    run = create_run(db, submission)
    run.status = "running"
    db.add(run)
    db.commit()
    mark_stale_runs_errored(db)
    db.refresh(run)
    assert run.status == "errored"


def test_message_variants(db):
    for name in ("happy vendor", "bank holder mismatch", "suspended GSTIN", "cancelled GSTIN"):
        submission = build_scenario(db, name, TODAY)
        run = create_run(db, submission)
        execute_run(run.id)
        with SessionLocal() as fresh:
            messages = fresh.scalars(select(Message).where(Message.run_id == run.id)).all()
            if name == "happy vendor":
                assert len(messages) == 1
                assert messages[0].audience == "vendor"
            elif name == "bank holder mismatch":
                assert any("cancelled cheque" in message.body for message in messages)
            elif name == "suspended GSTIN":
                assert any(message.audience == "internal" for message in messages)
                assert any(message.audience == "vendor" for message in messages)
            else:
                vendor = next(message for message in messages if message.audience == "vendor")
                assert "TAX_ID_CANCELLED" not in vendor.body
                assert "29ABCDE" not in vendor.body
                assert any(message.audience == "internal" for message in messages)


def test_events_finished(db):
    submission = build_scenario(db, "happy vendor", TODAY)
    run = create_run(db, submission)
    execute_run(run.id)
    events = list(iter_run_events(run.id, poll_seconds=0.01, max_seconds=5))
    assert events[0]["event"] == "snapshot"
    assert events[-1]["event"] == "run_finished"


def test_events_include_every_stage_in_pipeline_order(db):
    os.environ["STAGE_DELAY_SECONDS"] = "0.05"
    submission = build_scenario(db, "happy vendor", TODAY)
    run = create_run(db, submission)
    worker = threading.Thread(target=execute_run, args=(run.id,), daemon=True)
    worker.start()

    events = list(iter_run_events(run.id, poll_seconds=0.05, max_seconds=5))
    worker.join(timeout=5)
    stage_events = [event["data"] for event in events if event["event"] == "stage_update"]
    stage_keys = [stage["key"] for stage in stage_events]

    assert events[0]["event"] == "snapshot"
    assert stage_keys == PIPELINE_KEYS
    assert all("checks" in stage and stage["checks"] for stage in stage_events)
    assert events[-1]["event"] == "run_finished"


def test_json_stored_path_is_ignored(db):
    submission = VendorSubmission(
        legal_name="Asteria",
        documents=[{"doc_type": "bank_proof", "filename": "evil.pdf", "stored_path": "C:/Windows/win.ini"}],
    )
    run = create_run(db, submission)
    payload = run_to_dict(SessionLocal(), run.id)
    assert payload["documents"][0]["extracted"] is None
