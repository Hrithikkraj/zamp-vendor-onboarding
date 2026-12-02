from datetime import date

from app.database import Base, SessionLocal, engine
from app.demo_vendors import build_scenario
from app.rules.engine import evaluate
from app.seed import seed_if_empty


SCENARIO_NAMES = [
    "happy vendor",
    "bank holder suffix pass",
    "bank holder mismatch",
    "empty submission",
    "wrong country EIN",
    "broken GSTIN checksum",
    "cancelled GSTIN",
    "suspended GSTIN",
    "unknown valid GSTIN",
    "sanctions hit",
    "shared bank account",
    "expired bank proof",
    "proprietorship",
    "US vendor",
    "cancelled plus missing field",
    "document tax ID mismatch",
]


def main():
    Base.metadata.create_all(engine)
    seed_if_empty()
    today = date(2026, 12, 1)

    print("scenario | status | pending_on | finding codes")
    with SessionLocal() as db:
        for name in SCENARIO_NAMES:
            submission = build_scenario(db, name, today)
            evaluation = evaluate(submission, db, today=today)
            codes = ", ".join(finding.code for finding in evaluation.findings) or "-"
            pending_on = evaluation.decision.pending_on or "-"
            print(f"{name} | {evaluation.decision.status} | {pending_on} | {codes}")


if __name__ == "__main__":
    main()
