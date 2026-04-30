from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import router
from app.db.database import init_db, seed_db

APP_DIR = Path(__file__).resolve().parent
STATIC_DIR = APP_DIR / "static"

init_db()
seed_db()

app = FastAPI(
    title="Enterprise Compliance Agent",
    description="Expense and procurement compliance Agent MVP with auditable multi-agent workflow.",
    version="0.1.0",
)
app.include_router(router)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.get("/")
def index() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")
