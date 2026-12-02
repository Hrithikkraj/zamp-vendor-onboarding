import os
from pathlib import Path

from sqlalchemy import create_engine, event
from sqlalchemy.orm import declarative_base, sessionmaker

BACKEND_DIR = Path(__file__).resolve().parent.parent
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{BACKEND_DIR / 'vendor_onboarding.db'}")
IS_SQLITE = DATABASE_URL.startswith("sqlite")

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False} if IS_SQLITE else {},
)
SessionLocal = sessionmaker(bind=engine)
Base = declarative_base()


@event.listens_for(engine, "connect")
def turn_on_foreign_keys(connection, _record):
    if IS_SQLITE:
        connection.execute("PRAGMA foreign_keys = ON")


LATER_COLUMNS = [
    ("runs", "decision", "JSON"),
    ("runs", "error", "VARCHAR"),
    ("runs", "attempt", "INTEGER NOT NULL DEFAULT 1"),
    ("findings", "vendor_action", "VARCHAR"),
    ("messages", "audience", "VARCHAR"),
    ("vendor_submissions", "raw_payload", "JSON"),
    ("documents", "detected_type", "VARCHAR"),
    ("documents", "method", "VARCHAR"),
    ("documents", "confidence", "VARCHAR"),
    ("documents", "elapsed_ms", "FLOAT"),
    ("documents", "field_sources", "JSON"),
]


def add_later_columns():
    if not IS_SQLITE:
        return
    with engine.begin() as connection:
        for table, column, column_type in LATER_COLUMNS:
            existing = {row[1] for row in connection.exec_driver_sql(f"PRAGMA table_info({table})")}
            if existing and column not in existing:
                connection.exec_driver_sql(f"ALTER TABLE {table} ADD COLUMN {column} {column_type}")



def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
