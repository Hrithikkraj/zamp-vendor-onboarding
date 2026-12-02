import csv
import random
import re
from pathlib import Path

from app.tax_ids import is_valid_gstin

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
GSTIN_PATTERN = re.compile(r"^\d{2}[A-Z]{5}\d{4}[A-Z][0-9A-Z]Z[0-9A-Z]$")
GSTIN_ALPHABET = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def gstin_check_character(first_14: str) -> str:
    total = 0
    for position, character in enumerate(first_14):
        product = GSTIN_ALPHABET.index(character) * (1 if position % 2 == 0 else 2)
        total += product // 36 + product % 36
    return GSTIN_ALPHABET[(36 - total % 36) % 36]


def make_gstin(state_code: str, entity: int) -> str:
    letters = "ABCDE"
    first_13 = f"{state_code}{letters}{entity:04d}F1Z"
    check = gstin_check_character(first_13)
    gstin = first_13 + check
    if not GSTIN_PATTERN.match(gstin) or not is_valid_gstin(gstin):
        raise RuntimeError(f"Generated GSTIN is invalid: {gstin}")
    return gstin


def write_csv(filename: str, fieldnames: list[str], rows: list[dict]):
    with (DATA_DIR / filename).open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def main():
    random.seed(2026)
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    companies = [
        "Asteria Supplies Private Limited",
        "Blue Lantern Components",
        "Cedar Ridge Trading Private Limited",
        "Delta Finch Manufacturing",
        "Evergreen Assembly Private Limited",
        "Fable Forge Solutions",
        "Greyhaven Packaging",
        "Harbor Pine Exports Private Limited",
        "Indigo Relay Industries",
        "Juniper Vale Logistics",
        "Kestrel Mesa Products",
        "Lotus Circuit Works",
        "Mallow Bridge Trading",
        "Nimbus Orchard Foods",
        "Orchid Tower Services",
        "Prairie Lantern Works",
        "Quartz Meadow Systems",
        "Riverstone Arc Industries",
    ]
    tax_rows = []
    statuses = ["Active"] * 15 + ["Cancelled", "Cancelled", "Suspended"]
    for index, company in enumerate(companies, start=1):
        state_code = ["27", "29", "07", "09", "24"][index % 5]
        gstin = make_gstin(state_code, index)
        tax_rows.append({
            "tax_id": gstin,
            "tax_id_type": "GSTIN",
            "country": "IN",
            "legal_name": company,
            "address": f"{100 + index} Market Road, Demo District",
            "status": statuses[index - 1],
            "registration_date": f"202{index % 4}-0{index % 9 + 1}-15",
        })
    write_csv(
        "tax_registry.csv",
        ["tax_id", "tax_id_type", "country", "legal_name", "address", "status", "registration_date"],
        tax_rows,
    )

    existing_rows = []
    shared_account = "0000001234567891"
    for index in range(1, 13):
        if index <= 2:
            account = shared_account
        else:
            account = f"{780000000000 + index}"
        existing_rows.append({
            "vendor_id": f"VEN-{index:03d}",
            "legal_name": companies[index - 1],
            "country": "IN",
            "tax_id": tax_rows[index - 1]["tax_id"],
            "bank_account_number": account,
            "bank_code": f"{['HDFC', 'ICIC', 'SBIN', 'PUNB'][index % 4]}0001",
            "status": "Active",
        })
    write_csv(
        "existing_vendors.csv",
        ["vendor_id", "legal_name", "country", "tax_id", "bank_account_number", "bank_code", "status"],
        existing_rows,
    )

    sanctions = [
        {"id": 1, "name": "Raven Hollow Trading", "country": "IN", "reason": "Synthetic sanctions watch-list record"},
        {"id": 2, "name": "Northstar Quarry Demo", "country": "IN", "reason": "Synthetic sanctions watch-list record"},
        {"id": 3, "name": "Fictitious Atlas Goods", "country": "US", "reason": "Synthetic sanctions watch-list record"},
        {"id": 4, "name": "Mock Meridian Imports", "country": "GB", "reason": "Synthetic sanctions watch-list record"},
        {"id": 5, "name": "Example Regent Supply", "country": "IN", "reason": "Synthetic sanctions watch-list record"},
    ]
    write_csv("sanctions_list.csv", ["id", "name", "country", "reason"], sanctions)

    banks = [
        ("HDFC0001", "Demo HDFC Bank", "IN"),
        ("ICIC0001", "Demo ICICI Bank", "IN"),
        ("SBIN0001", "Demo State Bank", "IN"),
        ("PUNB0001", "Demo Punjab Bank", "IN"),
        ("AXIS0001", "Demo Axis Bank", "IN"),
        ("CNRB0001", "Demo Canara Bank", "IN"),
        ("UTIB0001", "Demo UTI Bank", "IN"),
        ("KKBK0001", "Demo Kotak Bank", "IN"),
    ]
    bank_rows = [
        {"bank_code_prefix": prefix, "bank_name": name, "country": country}
        for prefix, name, country in banks
    ]
    write_csv("bank_directory.csv", ["bank_code_prefix", "bank_name", "country"], bank_rows)

    assert all(is_valid_gstin(row["tax_id"]) for row in tax_rows)
    print("tax_registry.csv: 18")
    print("existing_vendors.csv: 12")
    print("sanctions_list.csv: 5")
    print("bank_directory.csv: 8")


if __name__ == "__main__":
    main()
