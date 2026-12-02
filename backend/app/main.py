from contextlib import asynccontextmanager
from pathlib import Path
import threading

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from .database import Base, engine, add_later_columns
from .routes_registries import router as registries_router
from .routes_runs import router as runs_router
from .routes_demo import router as demo_router
from .pipeline.runner import mark_stale_runs_errored
from .database import SessionLocal
from .seed import seed_if_empty

FRONTEND_DIST = Path(__file__).resolve().parents[2] / "frontend" / "dist"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(engine)
    add_later_columns()
    seed_if_empty()
    with SessionLocal() as db:
        mark_stale_runs_errored(db)
    from .documents import ocr
    threading.Thread(target=ocr.warm_up, daemon=True).start()
    yield


app = FastAPI(title="Zamp Vendor Onboarding", lifespan=lifespan)
app.include_router(registries_router)
app.include_router(runs_router)
app.include_router(demo_router)


@app.get("/api/health")
def health():
    return {"status": "ok"}


if FRONTEND_DIST.is_dir():
    app.mount("/", StaticFiles(directory=FRONTEND_DIST, html=True), name="frontend")
