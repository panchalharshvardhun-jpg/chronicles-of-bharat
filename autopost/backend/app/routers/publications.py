from __future__ import annotations

from pathlib import Path
from typing import Optional

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import AWAITING_APPROVAL, DRAFT, FAILED, QUEUED, Publication, utcnow
from ..serializers import parse_user_datetime, pub_out
from ..services import library, metadata, publisher, thumbnails
from ..services.activity import log
from ..services.scheduling import next_free_slot, tz

router = APIRouter(prefix="/api/publications", tags=["publications"])

EDITABLE = {DRAFT, AWAITING_APPROVAL, QUEUED, FAILED}


class PubPatch(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    tags: Optional[list[str]] = None
    hashtags: Optional[list[str]] = None
    category_id: Optional[str] = None
    caption: Optional[str] = None
    cta: Optional[str] = None
    visibility: Optional[str] = None
    scheduled_at: Optional[str] = None          # local time; "auto" = next free slot
    thumbnail_mode: Optional[str] = None
    thumbnail_text: Optional[str] = None
    frame_time: Optional[float] = None


class IdsBody(BaseModel):
    ids: list[int]


def _get(db: Session, pub_id: int) -> Publication:
    p = db.get(Publication, pub_id)
    if not p:
        raise HTTPException(404, "Publication not found")
    return p


@router.get("")
def list_pubs(status: Optional[str] = None, account_id: Optional[int] = None, platform: Optional[str] = None,
              limit: int = 500, db: Session = Depends(get_db)):
    q = select(Publication).order_by(Publication.scheduled_at.is_(None), Publication.scheduled_at.desc()).limit(min(limit, 2000))
    if status:
        q = q.where(Publication.status.in_(status.split(",")))
    if account_id:
        q = q.where(Publication.account_id == account_id)
    if platform:
        q = q.where(Publication.platform == platform)
    zone = tz(db)
    return [pub_out(db, p, zone) for p in db.scalars(q)]


@router.get("/{pub_id}")
def get_pub(pub_id: int, db: Session = Depends(get_db)):
    return pub_out(db, _get(db, pub_id))


@router.patch("/{pub_id}")
def patch_pub(pub_id: int, body: PubPatch, db: Session = Depends(get_db)):
    p = _get(db, pub_id)
    if p.status not in EDITABLE:
        raise HTTPException(409, f"Cannot edit a publication that is {p.status}")
    data = body.model_dump(exclude_unset=True)
    meta_fields = {"title", "description", "tags", "hashtags", "category_id", "caption", "cta"}
    for field in meta_fields & data.keys():
        value = data[field]
        if field == "title" and value is not None and len(value) > 100 and p.platform == "youtube":
            raise HTTPException(422, "YouTube titles are limited to 100 characters")
        if field == "hashtags":
            value = [h.lstrip("#").strip() for h in value if h.strip()]
        setattr(p, field, value)
    if meta_fields & data.keys():
        p.metadata_source = "manual"
    if "visibility" in data:
        if data["visibility"] not in ("public", "unlisted", "private"):
            raise HTTPException(422, "visibility must be public, unlisted or private")
        p.visibility = data["visibility"]
    if "scheduled_at" in data:
        if data["scheduled_at"] in (None, "", "auto"):
            p.auto_slot = True
            p.scheduled_at = None
            db.flush()
            p.scheduled_at = next_free_slot(db, p.account)
        else:
            p.auto_slot = False
            p.scheduled_at = parse_user_datetime(data["scheduled_at"], tz(db))
        p.next_attempt_at = None
    rebuild = False
    if "thumbnail_mode" in data:
        if data["thumbnail_mode"] not in ("ai", "frame", "manual", "none"):
            raise HTTPException(422, "thumbnail_mode must be ai, frame, manual or none")
        rebuild = data["thumbnail_mode"] != p.thumbnail_mode
        p.thumbnail_mode = data["thumbnail_mode"]
    for f in ("thumbnail_text", "frame_time"):
        if f in data:
            rebuild = rebuild or getattr(p, f) != data[f]
            setattr(p, f, data[f])
    if rebuild and p.thumbnail_mode in ("ai", "frame"):
        try:
            thumbnails.build(db, p)
        except Exception as exc:
            raise HTTPException(422, f"Thumbnail failed: {exc}")
    elif rebuild and p.thumbnail_mode == "none":
        p.thumbnail_path, p.thumbnail_status = "", "skipped"
    db.commit()
    return pub_out(db, p)


@router.post("/{pub_id}/regenerate-metadata")
def regenerate(pub_id: int, db: Session = Depends(get_db)):
    p = _get(db, pub_id)
    if p.status not in EDITABLE:
        raise HTTPException(409, f"Cannot edit a publication that is {p.status}")
    metadata.apply_to_publication(db, p, metadata.generate_for_video(db, p.video, force=True))
    db.commit()
    return pub_out(db, p)


@router.post("/{pub_id}/thumbnail")
def rebuild_thumbnail(pub_id: int, db: Session = Depends(get_db)):
    p = _get(db, pub_id)
    try:
        thumbnails.build(db, p)
    except Exception as exc:
        raise HTTPException(422, f"Thumbnail failed: {exc}")
    db.commit()
    return pub_out(db, p)


@router.post("/{pub_id}/thumbnail/upload")
async def upload_thumbnail(pub_id: int, file: UploadFile = File(...), db: Session = Depends(get_db)):
    p = _get(db, pub_id)
    data = await file.read()
    if len(data) > 20 * 1024 * 1024:
        raise HTTPException(413, "Image too large")
    try:
        p.thumbnail_path = thumbnails.store_upload(p, data, file.filename or "upload.jpg")
        p.thumbnail_mode = "manual"
        thumbnails.build(db, p)   # resized copy in the right format/size
    except thumbnails.ThumbnailError as exc:
        raise HTTPException(422, str(exc))
    db.commit()
    return pub_out(db, p)


@router.get("/{pub_id}/thumbnail")
def get_thumbnail(pub_id: int, db: Session = Depends(get_db)):
    p = _get(db, pub_id)
    if not p.thumbnail_path or not Path(p.thumbnail_path).exists():
        raise HTTPException(404, "No thumbnail")
    return FileResponse(p.thumbnail_path, headers={"Cache-Control": "no-store"})


@router.post("/{pub_id}/approve")
def approve(pub_id: int, db: Session = Depends(get_db)):
    p = _get(db, pub_id)
    if p.status == DRAFT:
        publisher.prepare(db, p)
    publisher.approve(db, p)
    db.commit()
    return pub_out(db, p)


@router.post("/approve")
def approve_many(body: IdsBody, db: Session = Depends(get_db)):
    done = []
    for pid in body.ids:
        p = db.get(Publication, pid)
        if p and p.status in (DRAFT, AWAITING_APPROVAL):
            if p.status == DRAFT:
                publisher.prepare(db, p)
            publisher.approve(db, p)
            done.append(pid)
    db.commit()
    return {"approved": done}


@router.post("/{pub_id}/cancel")
def cancel(pub_id: int, db: Session = Depends(get_db)):
    p = _get(db, pub_id)
    if p.status in ("uploading", "processing", "scheduled", "published"):
        raise HTTPException(409, f"Already {p.status} on the platform; remove it there (YouTube Studio / Instagram).")
    library.cancel(db, p)
    db.commit()
    return pub_out(db, p)


@router.post("/{pub_id}/retry")
def retry(pub_id: int, db: Session = Depends(get_db)):
    p = _get(db, pub_id)
    if p.status not in (FAILED, "simulated", "cancelled"):
        raise HTTPException(409, "Only failed, cancelled or dry-run publications can be retried")
    if p.remote_id and p.status == FAILED:
        raise HTTPException(409, "This video already reached the platform; check it there before retrying.")
    p.attempts, p.last_error, p.next_attempt_at = 0, "", None
    p.dry_run = False
    p.upload_session = p.container_id = ""
    if p.scheduled_at is None or p.scheduled_at < utcnow():
        p.scheduled_at = None
        db.flush()
        p.scheduled_at = next_free_slot(db, p.account)
        p.auto_slot = True
    publisher.submit(db, p)
    log(db, f"Publication #{p.id} re-queued", category="retry", publication_id=p.id, account_id=p.account_id)
    db.commit()
    return pub_out(db, p)


@router.post("/{pub_id}/publish-now")
def publish_now(pub_id: int, db: Session = Depends(get_db)):
    p = _get(db, pub_id)
    if p.status not in (DRAFT, AWAITING_APPROVAL, QUEUED):
        raise HTTPException(409, f"Publication is {p.status}")
    p.scheduled_at, p.auto_slot, p.next_attempt_at = utcnow(), False, None
    if p.status == DRAFT:
        publisher.prepare(db, p)
    db.commit()
    from ..worker import worker
    worker.wake()
    return pub_out(db, p)
