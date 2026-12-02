from datetime import date, timedelta
from app.demo_vendors import build_scenario
from app.pipeline.runner import create_run, execute_run
from app.models import VendorSubmission
from app.schemas import VendorSubmission as SubmissionSchema


TODAY = date(2026, 12, 1)


def test_runs_filters_and_header(client, db):
    for name in ("Acme One", "Acme Two", "Other Supplier"):
        run = create_run(db, SubmissionSchema(legal_name=name, country="IN"))
        if name == "Other Supplier":
            execute_run(run.id)
    response = client.get("/api/runs", params={"q": "aCmE", "limit": 1, "offset": 1})
    assert response.status_code == 200
    assert response.headers["X-Total-Count"] == "2"
    assert len(response.json()) == 1
    assert "Acme" in response.json()[0]["legal_name"]
    assert response.json()[0]["submitted_at"]
    assert set(response.json()[0]["findings_by_severity"]) == {"block", "fix", "review", "info"}
    assert client.get("/api/runs", params={"status": "processing"}).headers["X-Total-Count"] == "2"
    assert client.get("/api/runs", params={"status": "not-a-status"}).status_code == 422


def test_stats_timeline_stages_and_report(client, db):
    submission = build_scenario(db, "happy vendor", TODAY)
    run = create_run(db, submission)
    execute_run(run.id)

    stats = client.get("/api/stats")
    assert stats.status_code == 200
    body = stats.json()
    assert "approval_rate" in body
    assert len(body["top_finding_codes"]) <= 8
    assert all({"code", "title", "severity", "count"} <= row.keys() for row in body["top_finding_codes"])

    timeline = client.get("/api/stats/timeline", params={"days": 7})
    assert timeline.status_code == 200
    assert len(timeline.json()) == 7
    assert [row["date"] for row in timeline.json()] == [(date.today() - timedelta(days=day)).isoformat() for day in range(6, -1, -1)]
    assert any(row["approved"] + row["pending"] + row["rejected"] == 0 for row in timeline.json())

    stages = client.get("/api/stats/stages")
    assert stages.status_code == 200
    keys = [row["stage_key"] for row in stages.json()]
    assert keys == ["intake", "completeness", "document_read", "format_check", "registry_lookup", "cross_check", "risk_screen", "decision", "communication"]
    assert all(row["runs"] == 1 and row["avg_ms"] >= 0 for row in stages.json())

    report = client.get(f"/api/runs/{run.id}/report")
    assert report.status_code == 200
    assert "vendor-onboarding-run-" in report.headers["content-disposition"]
    report_body = report.json()
    assert {"run", "payload", "stages", "decision", "messages", "documents"} <= report_body.keys()
    assert all(stage["key"] in [row["stage_key"] for row in stages.json()] for stage in report_body["stages"])
    snapshot = client.get(f"/api/runs/{run.id}").json()
    for document in snapshot["documents"]:
        assert all(source in {"rules", "llm"} for source in document["field_sources"].values())
    payload = dict(db.get(VendorSubmission, run.submission_id).payload)
    if payload.get("account_number"):
        assert payload["account_number"] not in report.text
        assert report_body["payload"]["account_number"].endswith(payload["account_number"][-4:])
    if payload.get("tax_id"):
        assert payload["tax_id"] not in report.text
        assert report_body["payload"]["tax_id"].endswith(payload["tax_id"][-4:])
