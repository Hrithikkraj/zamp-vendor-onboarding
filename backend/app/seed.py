import csv
from pathlib import Path

from sqlalchemy import select

from .database import SessionLocal
from .models import BankDirectory, ExistingVendor, SanctionsList, TaxRegistry

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


def seed_if_empty():
    with SessionLocal() as db:
        if db.scalar(select(TaxRegistry.tax_id).limit(1)) is None:
            with (DATA_DIR / "tax_registry.csv").open(newline="", encoding="utf-8") as handle:
                db.add_all([TaxRegistry(**row) for row in csv.DictReader(handle)])
        if db.scalar(select(ExistingVendor.vendor_id).limit(1)) is None:
            with (DATA_DIR / "existing_vendors.csv").open(newline="", encoding="utf-8") as handle:
                db.add_all([ExistingVendor(**row) for row in csv.DictReader(handle)])
        if db.scalar(select(SanctionsList.id).limit(1)) is None:
            with (DATA_DIR / "sanctions_list.csv").open(newline="", encoding="utf-8") as handle:
                db.add_all([SanctionsList(id=int(row["id"]), name=row["name"], country=row["country"], reason=row["reason"]) for row in csv.DictReader(handle)])
        if db.scalar(select(BankDirectory.bank_code_prefix).limit(1)) is None:
            with (DATA_DIR / "bank_directory.csv").open(newline="", encoding="utf-8") as handle:
                db.add_all([BankDirectory(**row) for row in csv.DictReader(handle)])
        db.commit()
