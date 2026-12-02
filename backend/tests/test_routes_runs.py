import time

from fastapi.testclient import TestClient

from app.main import app


def wait_until_finished(client, run_id):
    deadline = time.monotonic() + 5
    while time.monotonic() < deadline:
        response = client.get(f"/api/runs/{run_id}")
        if response.status_code == 200 and response.json()["status"] in ("finished", "errored"):
            return response
        time.sleep(0.05)
    raise AssertionError("Run did not finish")


def test_empty_submission_route(client):
    response = client.post("/api/submissions", json={})
    assert response.status_code == 202
    snapshot = wait_until_finished(client, response.json()["run_id"]).json()
    assert snapshot["decision"]["status"] == "pending"
    assert snapshot["decision"]["pending_on"] == "vendor"


def test_demo_route_results(client):
    cases = [
        ("happy", "approved", None),
        ("bank-mismatch", "pending", "vendor"),
        ("cancelled-gstin", "rejected", None),
        ("shared-bank", "pending", "internal"),
    ]
    for key, status, pending_on in cases:
        response = client.post(f"/api/demo/scenarios/{key}/run")
        assert response.status_code == 202
        snapshot = wait_until_finished(client, response.json()["run_id"]).json()
        assert snapshot["decision"]["status"] == status
        assert snapshot["decision"]["pending_on"] == pending_on


def test_runs_list_filter_stats_and_unknowns(client):
    for key in ("happy", "bank-mismatch", "cancelled-gstin", "shared-bank"):
        response = client.post(f"/api/demo/scenarios/{key}/run")
        assert response.status_code == 202
        wait_until_finished(client, response.json()["run_id"])

    runs = client.get("/api/runs").json()
    assert runs
    assert runs == sorted(runs, key=lambda row: row["created/started time"] or "", reverse=True)
    approved = client.get("/api/runs", params={"status": "approved"}).json()
    assert all(row["status"] == "approved" for row in approved)

    stats = client.get("/api/stats").json()
    assert stats["total"] >= 4
    assert stats["approved"] >= 1
    assert stats["pending_vendor"] >= 1
    assert stats["pending_internal"] >= 1
    assert stats["rejected"] >= 1

    assert client.get("/api/runs/999999").status_code == 404
    assert client.post("/api/demo/scenarios/unknown/run").status_code == 404


def test_sse_finished_run(client):
    response = client.post("/api/demo/scenarios/happy/run")
    run_id = response.json()["run_id"]
    wait_until_finished(client, run_id)
    stream = client.get(f"/api/runs/{run_id}/events")
    assert stream.status_code == 200
    assert "text/event-stream" in stream.headers["content-type"]
    assert "event: snapshot" in stream.text
    assert "event: run_finished" in stream.text
