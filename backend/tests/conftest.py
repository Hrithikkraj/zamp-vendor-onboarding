import os
import tempfile
from pathlib import Path

test_db = Path(tempfile.mkdtemp()) / "test.db"
os.environ["DATABASE_URL"] = f"sqlite:///{test_db}"
os.environ["GROQ_API_KEY"] = ""
os.environ["GROKE_API_KEY"] = ""
os.environ["STAGE_DELAY_SECONDS"] = "0"

import pytest
from fastapi.testclient import TestClient

from app.database import Base, SessionLocal, engine, add_later_columns
from app.main import app
from app.seed import seed_if_empty


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def db():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    add_later_columns()
    seed_if_empty()
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
