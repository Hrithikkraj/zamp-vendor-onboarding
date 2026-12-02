import shutil
from pathlib import Path

from sqlalchemy import delete

from app.database import Base, SessionLocal, engine
from app.models import Document, Finding, Message, Run, RunStage, VendorSubmission


TABLES = [Document, Finding, Message, RunStage, Run, VendorSubmission]


def counts(db):
    return {
        "vendor_submissions": db.query(VendorSubmission).count(),
        "runs": db.query(Run).count(),
        "run_stages": db.query(RunStage).count(),
        "findings": db.query(Finding).count(),
        "documents": db.query(Document).count(),
        "messages": db.query(Message).count(),
    }


def main():
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        before = counts(db)
        for model in TABLES:
            db.execute(delete(model))
        db.commit()
        after = counts(db)

    uploads = Path(__file__).resolve().parent.parent / "uploads"
    if uploads.exists():
        shutil.rmtree(uploads)

    print("before:", before)
    print("after:", after)


if __name__ == "__main__":
    main()
