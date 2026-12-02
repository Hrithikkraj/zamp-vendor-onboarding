from datetime import date

from sqlalchemy.orm import Session
from dataclasses import dataclass

@dataclass
class PreviousAttempt:
    run_id: int
    attempt: int
    payload: dict
    finding_codes: set[str]


class RuleContext:
    def __init__(self, db: Session, today: date | None = None, submission_id: int | None = None, previous: PreviousAttempt | None = None, attempt: int = 1):
        self.db = db
        self.today = today or date.today()
        self.submission_id = submission_id
        self.previous = previous
        self.attempt = attempt
