from pathlib import Path

from app.pipeline.uploads import save_bytes


SAMPLE_ROOT = Path(__file__).resolve().parents[1] / "sample_docs"


def test_payload_file_multipart(client):
    path = next((SAMPLE_ROOT / "doc_pdf_clean").glob("*tax_certificate.pdf"))
    payload = b'{"legal_name":"Mallow Bridge Trading","country":"IN"}'
    response = client.post(
        "/api/submissions/upload",
        data={"doc_types": ["tax_certificate"]},
        files={
            "payload": ("payload.json", payload, "application/json"),
            "files": ("document.pdf", path.read_bytes(), "application/pdf"),
        },
    )
    assert response.status_code == 202


def test_payload_plain_text_form_field(client):
    path = next((SAMPLE_ROOT / "doc_pdf_clean").glob("*tax_certificate.pdf"))
    payload = '{"legal_name":"Mallow Bridge Trading","country":"IN"}'
    response = client.post(
        "/api/submissions/upload",
        data={"payload": payload, "doc_types": ["tax_certificate"]},
        files={"files": ("document.pdf", path.read_bytes(), "application/pdf")},
    )
    assert response.status_code == 202


def test_multipart_three_files(client):
    files = []
    for path, doc_type in [
        (next((SAMPLE_ROOT / "doc_pdf_clean").glob("*tax_certificate.pdf")), "tax_certificate"),
        (next((SAMPLE_ROOT / "doc_pdf_clean").glob("*bank_proof.pdf")), "bank_proof"),
        (next((SAMPLE_ROOT / "doc_pdf_clean").glob("*incorporation_proof.pdf")), "incorporation_proof"),
    ]:
        files.append(("files", (path.name, path.read_bytes(), "application/pdf")))
    response = client.post(
        "/api/submissions/upload",
        data={"payload": "{}", "doc_types": ["tax_certificate", "bank_proof", "incorporation_proof"]},
        files=files,
    )
    assert response.status_code == 202
    run_id = response.json()["run_id"]
    snapshot = client.get(f"/api/runs/{run_id}").json()
    assert snapshot["status"] in ("finished", "errored")
    assert snapshot["documents"]
    assert all(document["filename"] not in ("", None) for document in snapshot["documents"])


def test_text_renamed_pdf_rejected(client, tmp_path):
    fake = tmp_path / "fake.pdf"
    fake.write_text("this is plain text")
    response = client.post(
        "/api/submissions/upload",
        data={"payload": "{}", "doc_types": ["bank_proof"]},
        files={"files": ("fake.pdf", fake.read_bytes(), "application/pdf")},
    )
    assert response.status_code == 400


def test_seven_files_rejected(client):
    fake = (SAMPLE_ROOT / "doc_pdf_clean" / "1_tax_certificate.pdf").read_bytes()
    response = client.post(
        "/api/submissions/upload",
        data={"payload": "{}", "doc_types": ["tax_certificate"] * 7},
        files=[("files", (f"{index}.pdf", fake, "application/pdf")) for index in range(7)],
    )
    assert response.status_code == 400


def test_file_type_count_mismatch(client):
    fake = (SAMPLE_ROOT / "doc_pdf_clean" / "1_tax_certificate.pdf").read_bytes()
    response = client.post(
        "/api/submissions/upload",
        data={"payload": "{}", "doc_types": ["tax_certificate", "bank_proof"]},
        files={"files": ("one.pdf", fake, "application/pdf")},
    )
    assert response.status_code == 400


def test_stored_name_not_client_filename(client):
    path = next((SAMPLE_ROOT / "doc_pdf_clean").glob("*tax_certificate.pdf"))
    response = client.post(
        "/api/submissions/upload",
        data={"payload": "{}", "doc_types": ["tax_certificate"]},
        files={"files": ("client-secret-name.pdf", path.read_bytes(), "application/pdf")},
    )
    assert response.status_code == 202
    snapshot = client.get(f"/api/runs/{response.json()['run_id']}").json()
    document = snapshot["documents"][0]
    assert document["filename"] == "client-secret-name.pdf"


def test_document_file_and_unknown(client):
    path = next((SAMPLE_ROOT / "doc_pdf_clean").glob("*tax_certificate.pdf"))
    response = client.post(
        "/api/submissions/upload",
        data={"payload": "{}", "doc_types": ["tax_certificate"]},
        files={"files": ("document.pdf", path.read_bytes(), "application/pdf")},
    )
    run_id = response.json()["run_id"]
    snapshot = client.get(f"/api/runs/{run_id}").json()
    document_id = snapshot["documents"][0]["id"]
    served = client.get(f"/api/documents/{document_id}/file")
    assert served.status_code == 200
    assert served.headers["content-type"].startswith("application/pdf")
    assert client.get("/api/documents/999999/file").status_code == 404


def test_outside_upload_path_not_served(client, db):
    from app.models import Document, VendorSubmission

    outside = tmp_path = Path(__file__).resolve().parent / "outside-test.txt"
    outside.write_text("outside")
    submission = VendorSubmission(
        legal_name="Outside",
        country="IN",
        payload={},
        raw_payload={},
        status="processing",
    )
    db.add(submission)
    db.flush()
    row = Document(
        submission_id=submission.id,
        doc_type="bank_proof",
        filename="outside.txt",
        stored_path=str(outside),
        extracted=None,
    )
    db.add(row)
    db.commit()
    response = client.get(f"/api/documents/{row.id}/file")
    assert response.status_code == 404
    outside.unlink(missing_ok=True)
