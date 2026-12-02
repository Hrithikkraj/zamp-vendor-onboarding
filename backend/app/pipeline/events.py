import json
import time
from datetime import datetime

from ..database import SessionLocal
from .serialize import run_to_dict


def iter_run_events(run_id: int, poll_seconds: float = 0.3, max_seconds: int = 120):
    db = SessionLocal()
    try:
        initial = run_to_dict(db, run_id)
    finally:
        db.close()
    yield {"event": "snapshot", "data": initial}

    if initial is None:
        yield {"event": "timeout"}
        return
    if initial["status"] in ("finished", "errored"):
        yield {"event": "run_finished", "data": initial}
        return

    last = {
        stage["key"]: (stage["status"], stage["finished_at"])
        for stage in initial["stages"]
    }

    deadline = time.monotonic() + max_seconds
    while time.monotonic() < deadline:
        db = SessionLocal()
        try:
            snapshot = run_to_dict(db, run_id)
        finally:
            db.close()
        if snapshot is None:
            yield {"event": "timeout"}
            return

        for stage in snapshot["stages"]:
            signature = (stage["status"], stage["finished_at"])
            if last and stage["key"] in last and last[stage["key"]] == signature:
                continue
            if stage["finished_at"] is not None and last:
                yield {"event": "stage_update", "data": stage}
            last[stage["key"]] = signature

        if snapshot["status"] in ("finished", "errored"):
            yield {"event": "run_finished", "data": snapshot}
            return
        time.sleep(poll_seconds)

    yield {"event": "timeout"}
