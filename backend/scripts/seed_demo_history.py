import argparse
import os
import random
from datetime import date, datetime, timedelta
from pathlib import Path

from sqlalchemy import select

from app.database import Base, SessionLocal, engine
from app.demo_vendors import SCENARIO_REGISTRY, FILE_SCENARIO_DOC_TYPES, build_scenario, happy_vendor
from app.models import Document, Run, VendorSubmission
from app.pipeline.runner import create_run, execute_run
from app.pipeline.uploads import save_bytes
from app.seed import seed_if_empty


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args()
    Base.metadata.create_all(engine)
    seed_if_empty()
    with SessionLocal() as db:
        existing = db.scalar(select(Run.id).limit(1))
        if existing is not None and not args.force:
            raise SystemExit("Refusing to seed: runs already exist. Use --force.")
        if args.force:
            from scripts.reset_runs import main as reset
            reset()
    os.environ["STAGE_DELAY_SECONDS"] = "0"

    random.seed(20261202)
    counts = {"approved": 0, "pending": 0, "rejected": 0}
    today = date.today()
    offsets = list(range(14)) + [random.randrange(10) for _ in range(10)]
    random.shuffle(offsets)
    distinct_days = set()
    with SessionLocal() as db:
        for index, item in enumerate(SCENARIO_REGISTRY):
            if item.get("uses_files"):
                submission = happy_vendor(db, today)
                submission.documents = []
            else:
                submission = build_scenario(db, item["name"], today)
            run = create_run(db, submission)
            if item.get("uses_files"):
                sample_folder = Path(__file__).resolve().parent.parent / "sample_docs" / item["key"]
                paths = sorted(sample_folder.iterdir(), key=lambda path: path.name)
                documents = []
                for path, doc_type in zip(paths, FILE_SCENARIO_DOC_TYPES[item["key"]]):
                    stored_path = save_bytes(run.submission_id, path.name, path.read_bytes())
                    db.add(Document(
                        submission_id=run.submission_id,
                        doc_type=doc_type,
                        filename=path.name,
                        stored_path=stored_path,
                    ))
                    documents.append({
                        "doc_type": doc_type,
                        "filename": path.name,
                        "extracted": None,
                        "stored_path": stored_path,
                    })
                submission_row = db.get(VendorSubmission, run.submission_id)
                raw_payload = submission.model_dump()
                raw_payload["documents"] = documents
                submission_row.raw_payload = raw_payload
                db.commit()
            execute_run(run.id)
            day_offset = offsets[index]
            day = today - timedelta(days=day_offset)
            distinct_days.add(day)
            run_row = db.get(Run, run.id)
            hour = 8 + (index * 3) % 12
            minute = (index * 7) % 60
            started = datetime.combine(day, datetime.min.time()).replace(hour=hour, minute=minute)
            finished = started + timedelta(milliseconds=700 + (index % 5) * 250)
            run_row.started_at = started
            run_row.finished_at = finished
            submission_row = db.get(VendorSubmission, run_row.submission_id)
            submission_row.created_at = started
            db.commit()
            status = run_row.decision.get("status") if run_row.decision else "pending"
            counts[status if status in counts else "pending"] += 1
    print("approved:", counts["approved"])
    print("pending:", counts["pending"])
    print("rejected:", counts["rejected"])
    print("distinct_days:", len(distinct_days))


if __name__ == "__main__":
    main()
