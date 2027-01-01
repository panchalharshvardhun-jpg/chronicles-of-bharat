"""Video library: import (upload or watch folder), duplicate detection, previews, assignment to accounts."""
from __future__ import annotations

import datetime as dt
import re
import shutil
from pathlib import Path
from typing import Iterable, Optional

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import config
from ..models import (ACTIVE_STATUSES, CANCELLED, DRAFT, Account, Publication, Video)
from . import media
from .activity import log
from .scheduling import next_free_slot
from .settings_store import get_setting

ALLOWED_EXTENSIONS = {".mp4"}


class DuplicateVideo(Exception):
    def __init__(self, video: Video):
        super().__init__(f"Already in the library as video #{video.id} ({video.original_name})")
        self.video = video


class DuplicatePublication(Exception):
    pass


def _safe_name(name: str) -> str:
    stem = re.sub(r"[^A-Za-z0-9._ -]+", "_", Path(name).stem).strip() or "video"
    return stem[:80]


def topic_from_filename(name: str) -> str:
    stem = Path(name).stem
    stem = re.sub(r"^(b\d+_|\d+[_-])", "", stem)
    return re.sub(r"[_-]+", " ", stem).strip()


def ingest_file(db: Session, src: Path, *, original_name: Optional[str] = None, topic: str = "",
                move: bool = False) -> Video:
    """Copy/move a file into the library and create its Video record. Raises DuplicateVideo."""
    src = Path(src)
    if src.suffix.lower() not in ALLOWED_EXTENSIONS:
        raise media.MediaError(f"Unsupported file type {src.suffix}. MP4 only for now.")
    digest = media.sha256_file(src)
    existing = db.scalar(select(Video).where(Video.sha256 == digest))
    if existing:
        raise DuplicateVideo(existing)

    info = media.probe(src)
    size = src.stat().st_size
    suit = media.assess(info, size)
    w, h = info.display_size
    name = original_name or src.name

    config.library_dir.mkdir(parents=True, exist_ok=True)
    dest = config.library_dir / f"{digest[:12]}_{_safe_name(name)}.mp4"
    if move:
        shutil.move(str(src), dest)
    else:
        shutil.copy2(src, dest)

    video = Video(
        original_name=name, path=str(dest), sha256=digest, size_bytes=size, duration=info.duration,
        width=w, height=h, fps=info.fps, video_codec=info.video_codec, audio_codec=info.audio_codec,
        shorts_ok=suit.shorts_ok, reels_ok=suit.reels_ok, suitability_notes=suit.notes,
        topic=topic or topic_from_filename(name),
    )
    db.add(video)
    db.flush()
    try:
        preview = config.previews_dir / f"video_{video.id}.jpg"
        media.grab_frame(dest, preview, min(1.0, info.duration / 2), width=360)
        video.preview_path = str(preview)
    except media.MediaError as exc:
        log(db, f"Preview failed for {name}: {exc}", level="warning", category="library", video_id=video.id)
    log(db, f"Imported {name} ({info.duration:.1f}s, {w}x{h})", level="success", category="library",
        video_id=video.id, details={"shorts_ok": suit.shorts_ok, "reels_ok": suit.reels_ok, "notes": suit.notes})

    auto_accounts = get_setting(db, "library").get("auto_assign_accounts") or []
    if auto_accounts:
        assign(db, video, auto_accounts)
    return video


# Watch folder: a file is imported once its size is unchanged between two scans.
_seen_sizes: dict[str, int] = {}


def scan_inbox(db: Session) -> list[Video]:
    inbox = config.inbox_dir
    inbox.mkdir(parents=True, exist_ok=True)
    imported: list[Video] = []
    for path in sorted(inbox.iterdir()):
        if not path.is_file() or path.name.startswith("."):
            continue
        if path.suffix.lower() not in ALLOWED_EXTENSIONS:
            continue
        size = path.stat().st_size
        key = str(path)
        if _seen_sizes.get(key) != size:
            _seen_sizes[key] = size  # still being written, or first sighting
            continue
        _seen_sizes.pop(key, None)
        try:
            imported.append(ingest_file(db, path, move=True))
        except DuplicateVideo as dup:
            done = inbox / "duplicates"
            done.mkdir(exist_ok=True)
            shutil.move(str(path), done / path.name)
            log(db, f"{path.name} skipped: {dup}", level="warning", category="library", video_id=dup.video.id)
        except media.MediaError as exc:
            bad = inbox / "failed"
            bad.mkdir(exist_ok=True)
            shutil.move(str(path), bad / path.name)
            log(db, f"{path.name} could not be imported: {exc}", level="error", category="library")
    return imported


def find_active_publication(db: Session, video: Video, account_id: int) -> Optional[Publication]:
    """A live (not failed/cancelled) publication of this exact file on this account, incl. re-imports."""
    return db.scalar(
        select(Publication)
        .join(Video, Video.id == Publication.video_id)
        .where(Publication.account_id == account_id, Video.sha256 == video.sha256,
               Publication.status.in_(ACTIVE_STATUSES | {"simulated"}))
    )


def assign(db: Session, video: Video, account_ids: Iterable[int], *, scheduled_at: Optional[dt.datetime] = None,
           allow_duplicate: bool = False) -> list[Publication]:
    created: list[Publication] = []
    thumb_defaults = get_setting(db, "thumbnails")
    for account_id in account_ids:
        account = db.get(Account, int(account_id))
        if account is None:
            raise ValueError(f"Account {account_id} not found")
        existing = find_active_publication(db, video, account.id)
        if existing and not allow_duplicate:
            raise DuplicatePublication(
                f"Video #{video.id} is already assigned to {account.name} (publication #{existing.id}, {existing.status}). "
                "Enable 'allow duplicate' to publish it again.")
        pub = Publication(
            video_id=video.id, account_id=account.id, platform=account.platform, status=DRAFT,
            allow_duplicate=allow_duplicate, thumbnail_mode=thumb_defaults.get("default_mode", "ai"),
            auto_slot=scheduled_at is None,
        )
        db.add(pub)
        db.flush()
        pub.scheduled_at = scheduled_at or next_free_slot(db, account)
        log(db, f"Video #{video.id} assigned to {account.name}", category="library", account_id=account.id,
            publication_id=pub.id, video_id=video.id)
        created.append(pub)
    db.flush()
    return created


def cancel(db: Session, pub: Publication) -> None:
    pub.status = CANCELLED
    pub.lease_until = None
    log(db, f"Publication #{pub.id} cancelled", category="library", account_id=pub.account_id, publication_id=pub.id)
