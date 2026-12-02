import time


CASES = [
    ("doc_pdf_clean", "approved", None, []),
    ("doc_scan_rotated", "approved", None, []),
    ("doc_wrong_type", "pending", "vendor", ["DOC_WRONG_TYPE"]),
    ("doc_cheque_account_differs", "pending", "vendor", ["BANK_PROOF_ACCOUNT_MISMATCH"]),
    ("doc_expired_cert", "pending", "vendor", ["DOC_EXPIRED"]),
    ("doc_unreadable", "pending", "vendor", ["DOC_UNREADABLE"]),
    ("doc_other_company", "pending", "internal", ["DOC_NAME_MISMATCH"]),
    ("doc_not_a_document", "pending", "vendor", ["DOC_TYPE_UNRECOGNISED"]),
]


def wait_finished(client, run_id):
    for _ in range(100):
        snapshot = client.get(f"/api/runs/{run_id}")
        if snapshot.status_code == 200 and snapshot.json()["status"] in ("finished", "errored"):
            return snapshot.json()
        time.sleep(0.05)
    raise AssertionError("run did not finish")


def test_all_document_scenarios(client):
    for key, status, pending_on, required in CASES:
        response = client.post(f"/api/demo/scenarios/{key}/run")
        assert response.status_code == 202
        snapshot = wait_finished(client, response.json()["run_id"])
        assert snapshot["decision"]["status"] == status
        assert snapshot["decision"]["pending_on"] == pending_on
        codes = {finding["code"] for stage in snapshot["stages"] for finding in stage["findings"]}
        for code in required:
            assert code in codes
