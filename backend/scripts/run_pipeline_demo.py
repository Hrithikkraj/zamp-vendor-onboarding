import os
import sys
import threading
import time
from datetime import date

from app.database import Base, SessionLocal, engine, add_later_columns
from app.demo_vendors import SCENARIO_REGISTRY, build_scenario, happy_vendor
from app.models import Document, VendorSubmission as SubmissionRow
from app.pipeline.runner import create_run, execute_run
from app.pipeline.serialize import run_to_dict
from app.pipeline.uploads import save_bytes
from app.seed import seed_if_empty
from pathlib import Path


def key_to_name(key):
    item = next((item for item in SCENARIO_REGISTRY if item["key"] == key), None)
    return item


def main(keys=None):
    os.environ["STAGE_DELAY_SECONDS"] = "0.2"
    Base.metadata.create_all(engine)
    add_later_columns()
    seed_if_empty()
    keys = keys or ["happy", "bank-mismatch", "cancelled-gstin"]

    for key in keys:
        item = key_to_name(key)
        if item is None:
            print(f"[unknown scenario] {key}")
            continue
        with SessionLocal() as db:
            if item.get("uses_files"):
                submission = happy_vendor(db, date(2026, 12, 1))
                submission.documents = []
            else:
                submission = build_scenario(db, item["name"], date(2026, 12, 1))
            run = create_run(db, submission)
            if item.get("uses_files"):
                declarations = ["tax_certificate", "bank_proof", "incorporation_proof"]
                folder = Path(__file__).resolve().parent.parent / "sample_docs" / key
                stored = []
                for file_path, doc_type in zip(sorted(folder.iterdir()), declarations):
                    stored_path = save_bytes(run.submission_id, file_path.name, file_path.read_bytes())
                    stored.append((doc_type, file_path.name, stored_path))
                    db.add(Document(
                        submission_id=run.submission_id,
                        doc_type=doc_type,
                        filename=file_path.name,
                        stored_path=stored_path,
                        extracted=None,
                    ))
                submission_row = db.get(SubmissionRow, run.submission_id)
                raw_payload = submission.model_dump()
                raw_payload["documents"] = [
                    {"doc_type": doc_type, "filename": filename, "extracted": None, "stored_path": stored_path}
                    for doc_type, filename, stored_path in stored
                ]
                submission_row.raw_payload = raw_payload
                db.commit()
            run_id = run.id

        print(f"\nScenario: {item['title']}")
        worker = threading.Thread(target=execute_run, args=(run_id,), daemon=True)
        worker.start()

        seen = {}
        while worker.is_alive():
            with SessionLocal() as poll_db:
                snapshot = run_to_dict(poll_db, run_id)
            if snapshot:
                for index, stage in enumerate(snapshot["stages"], start=1):
                    signature = (stage["status"], stage["finished_at"])
                    if seen.get(stage["key"]) != signature and stage["status"] != "pending":
                        print(f"[{index}/{len(snapshot['stages'])}] {stage['key']} ... {stage['status']}")
                        seen[stage["key"]] = signature
            time.sleep(0.05)
        worker.join()

        with SessionLocal() as poll_db:
            snapshot = run_to_dict(poll_db, run_id)
        print("Decision:", snapshot["decision"]["headline"])
        print("Messages:")
        for message in snapshot["messages"]:
            print(f"- [{message['audience']}] {message['subject']}: {message['body']}")


if __name__ == "__main__":
    main(sys.argv[1:] or None)
