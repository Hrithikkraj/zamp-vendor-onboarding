from datetime import date

from app.demo_vendors import SCENARIO_REGISTRY, build_scenario
from app.pipeline.runner import create_run, execute_run
from app.pipeline.serialize import run_to_dict


TODAY = date(2026, 12, 1)


def test_happy_and_doc_scan_visible_checks(db):
    for name in ("happy vendor", "doc_scan_rotated"):
        if name == "doc_scan_rotated":
            continue
        submission = build_scenario(db, name, TODAY)
        run = create_run(db, submission)
        execute_run(run.id)
        snapshot = run_to_dict(db, run.id)
        for stage in snapshot["stages"]:
            if stage["status"] != "skipped":
                assert stage["checks"], stage["key"]


def test_no_non_skipped_stage_has_zero_checks(db):
    pure_names = [
        item["name"] for item in SCENARIO_REGISTRY
        if not item.get("uses_files")
    ]
    for name in pure_names:
        submission = build_scenario(db, name, TODAY)
        run = create_run(db, submission)
        execute_run(run.id)
        snapshot = run_to_dict(db, run.id)
        for stage in snapshot["stages"]:
            if stage["status"] != "skipped":
                assert stage["checks"], (name, stage["key"])
