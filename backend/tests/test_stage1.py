import csv
from pathlib import Path

from sqlalchemy import select

from app.database import SessionLocal
from app.models import ExistingVendor, TaxRegistry
from app.tax_ids import is_valid_gstin


def test_health(client):
    response = client.get("/api/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_registry_summary_exact_counts(client):
    response = client.get("/api/registries/summary")
    assert response.status_code == 200
    assert response.json() == {
        "tax_registry": 418,
        "existing_vendors": 72,
        "sanctions_list": 25,
        "bank_directory": 18,
    }


def test_every_seed_gstin_passes_checksum():
    data_file = Path(__file__).resolve().parents[1] / "data" / "tax_registry.csv"
    with data_file.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 418
    assert all(is_valid_gstin(row["tax_id"]) for row in rows)


def test_registry_rows_share_bank_account_with_different_tax_id():
    with SessionLocal() as db:
        vendors = db.scalars(select(ExistingVendor)).all()
    shared = {}
    for vendor in vendors:
        shared.setdefault(vendor.bank_account_number, set()).add(vendor.tax_id)
    assert any(len(tax_ids) >= 2 for tax_ids in shared.values())
