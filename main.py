"""FastAPI application entrypoint serving the ESG API and dashboard."""
from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path
import sys

# Ensure project root is importable when launched directly (e.g. `python app/main.py`).
if __package__ in (None, ""):
    _root = str(Path(__file__).resolve().parent.parent)
    if _root not in sys.path:
        sys.path.insert(0, _root)

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes import router as api_router
from app.config import BASE_DIR
from app.db.database import init_db

STATIC_DIR = BASE_DIR / "app" / "static"


@asynccontextmanager
async def lifespan(_app: FastAPI):
    await init_db()
    yield


app = FastAPI(
    title="ESG Sustainability Intelligence Platform",
    description="12-agent ESG intelligence platform for BRSR, GRI, IFRS S1/S2, ESRS, and GHG Protocol",
    version="1.0.0",
    lifespan=lifespan,
)

app.include_router(api_router)
app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")


@app.get("/", include_in_schema=False)
async def serve_dashboard() -> FileResponse:
    return FileResponse(STATIC_DIR / "index.html")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
