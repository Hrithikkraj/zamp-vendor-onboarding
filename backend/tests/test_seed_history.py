import os
import sqlite3
import subprocess
import sys
import tempfile
import shutil
from pathlib import Path


def test_seed_history_script_imports():
    import scripts.seed_demo_history as seed
    assert callable(seed.main)


def test_seed_history_creates_24_runs_over_multiple_days():
    source_backend = Path(__file__).resolve().parents[1]
    with tempfile.TemporaryDirectory() as folder:
        isolated_backend = Path(folder) / "backend"
        ignore = shutil.ignore_patterns("uploads", "__pycache__", ".pytest_cache", "vendor_onboarding.db")
        for name in ("app", "data", "sample_docs", "scripts"):
            shutil.copytree(source_backend / name, isolated_backend / name, ignore=ignore)
        database = isolated_backend / "seed-test.db"
        environment = os.environ.copy()
        environment["DATABASE_URL"] = f"sqlite:///{database}"
        environment["STAGE_DELAY_SECONDS"] = "0"
        environment["GROQ_API_KEY"] = ""
        environment["GROKE_API_KEY"] = ""
        result = subprocess.run(
            [sys.executable, "-m", "scripts.seed_demo_history"],
            cwd=isolated_backend,
            env=environment,
            capture_output=True,
            text=True,
            timeout=300,
            check=False,
        )
        assert result.returncode == 0, result.stderr
        connection = sqlite3.connect(database)
        try:
            runs, days = connection.execute(
                "SELECT COUNT(*), COUNT(DISTINCT date(started_at)) FROM runs"
            ).fetchone()
        finally:
            connection.close()
        assert runs == 24
        assert days > 5
        assert "distinct_days:" in result.stdout
