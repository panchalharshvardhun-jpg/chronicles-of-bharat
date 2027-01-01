from __future__ import annotations

import shutil
import tempfile
from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import config
from ..db import get_db
from ..models import DRAFT, Video
from ..serializers import parse_user_datetime, video_out
from ..services import library, media, metadata, publisher
from ..services.scheduling import tz

router = APIRouter(prefix="/api/videos", tags=["videos"])


class VideoPatch(BaseModel):
    topic: Optional[str] = None
    transcript: Optional[str] = None
    status: Optional[str] = None


class AssignBody(BaseModel):
    account_ids: list[int]
    scheduled_at: Optional[str] = None   # local time (Europe/Zurich) if no offset; empty = next free slot
    allow_duplicate: bool = False


def _get(db: Session, video_id: int) -> Video:
    v = db.get(Video, video_id)
    if not v:
        raise HTTPException(404, "Video not found")
    return v


@router.get("")
def list_videos(status: Optional[str] = "ready", db: Session = Depends(get_db)):
    q = select(Video).order_by(Video.id.desc())
    if status:
        q = q.where(Video.status == status)
    return [video_out(db, v) for v in db.scalars(q)]


@router.post("/upload")
async def upload(file: UploadFile = File(...), topic: str = Form(""), db: Session = Depends(get_db)):
    if Path(file.filename or "").suffix.lower() not in library.ALLOWED_EXTENSIONS:
        raise HTTPException(415, "MP4 files only")
    config.data_dir.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4", dir=config.data_dir) as tmp:
        shutil.copyfileobj(file.file, tmp)
        tmp_path = Path(tmp.name)
    try:
        video = library.ingest_file(db, tmp_path, original_name=file.filename, topic=topic, move=True)
        db.commit()
    except library.DuplicateVideo as dup:
        db.rollback()
        raise HTTPException(409, str(dup))
    except media.MediaError as exc:
        db.rollback()
        raise HTTPException(422, str(exc))
    finally:
        tmp_path.unlink(missing_ok=True)
    return video_out(db, video)


@router.get("/{video_id}")
def get_video(video_id: int, db: Session = Depends(get_db)):
    return video_out(db, _get(db, video_id))


@router.patch("/{video_id}")
def patch_video(video_id: int, body: VideoPatch, db: Session = Depends(get_db)):
    v = _get(db, video_id)
    for field in ("topic", "transcript", "status"):
        value = getattr(body, field)
        if value is not None:
            setattr(v, field, value)
    db.commit()
    return video_out(db, v)


@router.post("/{video_id}/generate-metadata")
def generate(video_id: int, force: bool = True, apply_to_drafts: bool = True, db: Session = Depends(get_db)):
    v = _get(db, video_id)
    s = metadata.generate_for_video(db, v, force=force)
    if apply_to_drafts:
        for pub in v.publications:
            if pub.status in (DRAFT, "awaiting_approval", "queued") and pub.metadata_source != "manual":
                metadata.apply_to_publication(db, pub, s)
    db.commit()
    return video_out(db, v)


@router.post("/{video_id}/assign")
def assign(video_id: int, body: AssignBody, db: Session = Depends(get_db)):
    v = _get(db, video_id)
    try:
        when = parse_user_datetime(body.scheduled_at, tz(db))
        pubs = library.assign(db, v, body.account_ids, scheduled_at=when, allow_duplicate=body.allow_duplicate)
        for pub in pubs:
            if v.ai_suggestions:
                publisher.prepare(db, pub)
        db.commit()
    except library.DuplicatePublication as exc:
        db.rollback()
        raise HTTPException(409, str(exc))
    except ValueError as exc:
        db.rollback()
        raise HTTPException(422, str(exc))
    return video_out(db, v)


@router.get("/{video_id}/file")
def video_file(video_id: int, db: Session = Depends(get_db)):
    v = _get(db, video_id)
    return FileResponse(v.path, media_type="video/mp4")


@router.get("/{video_id}/preview")
def preview(video_id: int, db: Session = Depends(get_db)):
    v = _get(db, video_id)
    if not v.preview_path or not Path(v.preview_path).exists():
        raise HTTPException(404, "No preview")
    return FileResponse(v.preview_path, media_type="image/jpeg")


@router.delete("/{video_id}")
def delete_video(video_id: int, db: Session = Depends(get_db)):
    v = _get(db, video_id)
    active = [p for p in v.publications if p.status not in ("cancelled", "failed", "simulated")]
    if active:
        v.status = "archived"   # keep upload records; just hide from the library
        db.commit()
        return {"ok": True, "archived": True}
    Path(v.path).unlink(missing_ok=True)
    if v.preview_path:
        Path(v.preview_path).unlink(missing_ok=True)
    db.delete(v)
    db.commit()
    return {"ok": True, "deleted": True}
