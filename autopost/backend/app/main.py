"""FastAPI entry point: API + dashboard (built React app) + background worker.

Run:  uvicorn app.main:app --port 8000     (from the backend/ folder)
"""
from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .config import PROJECT_DIR, config
from .db import init_db
from .routers import accounts, oauth, publications, system, videos
from .security import require_admin
from .worker import worker

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")

FRONTEND_DIST = PROJECT_DIR / "frontend" / "dist"


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    if config.worker_enabled:
        worker.start()
    yield
    worker.stop()


app = FastAPI(title="AutoPost", version="1.0.0", lifespan=lifespan)

protected = [Depends(require_admin)]
for r in (system.router, accounts.router, videos.router, publications.router):
    app.include_router(r, dependencies=protected)
# OAuth callbacks come back from Google/Instagram in your browser; they are protected by the state value.
app.include_router(oauth.router, dependencies=[])


@app.get("/media/images/{name}", include_in_schema=False)
def public_image(name: str):
    """Thumbnails/covers, public so Instagram can fetch cover_url. Only files from the images folder."""
    path = (config.images_dir / Path(name).name).resolve()
    if path.parent != config.images_dir.resolve() or not path.exists():
        raise HTTPException(404)
    return FileResponse(path)


if FRONTEND_DIST.exists():
    app.mount("/assets", StaticFiles(directory=FRONTEND_DIST / "assets"), name="assets")

    @app.get("/{full_path:path}", include_in_schema=False, dependencies=protected)
    def spa(full_path: str):
        if full_path.startswith("api/"):
            raise HTTPException(404)
        candidate = FRONTEND_DIST / full_path
        if full_path and candidate.is_file():
            return FileResponse(candidate)
        return FileResponse(FRONTEND_DIST / "index.html")
