from pathlib import Path


def test_sample_vendor_and_sets(client):
    vendor = client.get("/api/demo/sample-vendor")
    assert vendor.status_code == 200
    data = vendor.json()
    assert data["legal_name"]
    assert data["country"] == "IN"
    assert data["documents"] == []

    sets = client.get("/api/demo/sample-sets")
    assert sets.status_code == 200
    rows = sets.json()
    assert rows
    first = rows[0]
    assert {"key", "title", "files"} <= set(first)


def test_sample_set_file_and_traversal(client):
    sets = client.get("/api/demo/sample-sets").json()
    known = next(item for item in sets if item["files"])
    filename = known["files"][0]["filename"]
    response = client.get(f"/api/demo/sample-sets/{known['key']}/{filename}")
    assert response.status_code == 200

    for key, filename in (
        ("..", "1_tax_certificate.pdf"),
        ("%252e%252e", "1_tax_certificate.pdf"),
        ("doc_pdf_clean", "%252e%252e"),
        ("doc_pdf_clean", "..%255c1_tax_certificate.pdf"),
        ("not-a-folder", "anything.pdf"),
    ):
        response = client.get(f"/api/demo/sample-sets/{key}/{filename}")
        assert response.status_code == 404
