"""Publishing engines (YouTube, Instagram) as a persistent state machine.

All state lives in the database, so after a crash or restart the worker simply continues:
  draft -> (awaiting_approval ->) queued -> uploading -> processing -> scheduled/published
Each call to `step()` moves one publication forward by one step.
"""
from __future__ import annotations

import datetime as dt
from pathlib import Path

from sqlalchemy import or_, select
from sqlalchemy.orm import Session

from ..config import config
from ..models import (AWAITING_APPROVAL, DRAFT, FAILED, PROCESSING, PUBLISHED, QUEUED, SCHEDULED, SIMULATED,
                      UPLOADING, Account, Publication, Video, utcnow)
from ..platforms.base import AuthError, ConfigError, PermanentError, PlatformError, QuotaExceeded, TransientError
from ..platforms.youtube import YouTubeClient
from . import metadata, quota, thumbnails
from .accounts import instagram_client, mark_auth_failed, youtube_client
from .activity import log
from .settings_store import account_setting, get_setting

LEASE = dt.timedelta(minutes=30)
PUBLISH_NOW_WINDOW = dt.timedelta(minutes=15)


class Skip(Exception):
    """Not an error: the publication is not ready to move yet."""


def approval_required(db: Session, account: Account) -> bool:
    value = (account.settings or {}).get("approval_required")
    return bool(get_setting(db, "approval_required") if value is None else value)


# ---------------------------------------------------------------- preparation
def prepare(db: Session, pub: Publication) -> None:
    """Metadata + thumbnail, then hand over to approval or the queue."""
    if not pub.title and not pub.caption:
        metadata.apply_to_publication(db, pub, metadata.generate_for_video(db, pub.video))
    if pub.thumbnail_mode != "none" and not pub.thumbnail_path:
        try:
            thumbnails.build(db, pub)
        except (thumbnails.ThumbnailError, Exception) as exc:  # a thumbnail problem must not block the video
            pub.thumbnail_status = "failed"
            log(db, f"Thumbnail for publication #{pub.id} failed: {exc}", level="warning", category="thumbnail",
                publication_id=pub.id, account_id=pub.account_id)
    submit(db, pub)


def submit(db: Session, pub: Publication) -> None:
    if approval_required(db, pub.account) and not pub.approved:
        pub.status = AWAITING_APPROVAL
    else:
        pub.approved = True
        pub.status = QUEUED
    db.flush()


def approve(db: Session, pub: Publication) -> None:
    pub.approved = True
    if pub.status in (DRAFT, AWAITING_APPROVAL):
        pub.status = QUEUED
    log(db, f"Publication #{pub.id} approved", category="approval", publication_id=pub.id, account_id=pub.account_id)


# ---------------------------------------------------------------- due checks
def due_at(db: Session, pub: Publication) -> dt.datetime:
    when = pub.scheduled_at or utcnow()
    if pub.platform == "youtube":
        return when - dt.timedelta(hours=float(get_setting(db, "youtube").get("upload_lead_hours", 6)))
    return when - dt.timedelta(minutes=float(get_setting(db, "instagram").get("prepare_minutes", 20)))


def _preflight(db: Session, pub: Publication) -> None:
    account = pub.account
    if account.paused:
        raise Skip("account paused")
    if account.auth_status != "connected":
        raise Skip(f"account {account.auth_status}")
    if approval_required(db, account) and not pub.approved:
        pub.status = AWAITING_APPROVAL
        raise Skip("waiting for approval")
    if not Path(pub.video.path).exists():
        raise PermanentError(f"Video file missing: {pub.video.path}")
    if not pub.allow_duplicate:
        dup = db.scalar(
            select(Publication).join(Video, Video.id == Publication.video_id).where(
                Publication.account_id == account.id, Publication.id != pub.id, Video.sha256 == pub.video.sha256,
                Publication.status.in_([UPLOADING, PROCESSING, SCHEDULED, PUBLISHED])))
        if dup:
            raise PermanentError(f"Duplicate blocked: this video is already on {account.name} (publication #{dup.id}).")


def _simulate(db: Session, pub: Publication) -> None:
    pub.dry_run = True
    pub.status = SIMULATED
    pub.published_at = utcnow()
    what = (f"upload '{pub.title}' to YouTube channel {pub.account.name}" if pub.platform == "youtube"
            else f"publish Reel to @{pub.account.handle}")
    log(db, f"DRY RUN: would {what} (scheduled {pub.scheduled_at} UTC)", level="info", category="upload",
        publication_id=pub.id, account_id=pub.account_id,
        details={"title": pub.title, "thumbnail": pub.thumbnail_path, "caption": metadata.instagram_full_caption(pub)
                 if pub.platform == "instagram" else metadata.youtube_full_description(pub)})


# ---------------------------------------------------------------- YouTube
def _yt_upload(db: Session, pub: Publication) -> None:
    _preflight(db, pub)
    if get_setting(db, "dry_run"):
        return _simulate(db, pub)
    if not quota.youtube_can_spend(db, "videos.insert"):
        raise QuotaExceeded("YouTube daily quota would be exceeded; upload postponed to the next quota day.")
    account = pub.account
    client = youtube_client(db, account)
    channel = client.my_channel()
    quota.youtube_spend(db, "channels.list")
    if channel["id"] != account.external_id:
        raise PermanentError(f"Destination check failed: token is for channel {channel['id']}, "
                             f"expected {account.external_id}. Nothing uploaded.")
    now = utcnow()
    publish_at = pub.scheduled_at if pub.scheduled_at and pub.scheduled_at > now + PUBLISH_NOW_WINDOW else None
    if not pub.upload_session:
        body = YouTubeClient.build_body(
            title=pub.title or pub.video.original_name, description=metadata.youtube_full_description(pub),
            tags=pub.tags, category_id=pub.category_id, privacy=pub.visibility or "public", publish_at=publish_at,
            made_for_kids=bool(account_setting(db, account, "made_for_kids")),
            synthetic=bool(account_setting(db, account, "contains_synthetic_media")))
        pub.upload_session = client.start_upload(Path(pub.video.path), body)
        quota.youtube_spend(db, "videos.insert")
        db.commit()  # persist the session so a restart resumes instead of uploading twice
        log(db, f"Upload started to {account.name}", category="upload", publication_id=pub.id, account_id=account.id)
    pub.status = UPLOADING
    db.commit()

    last = [0.0]

    def progress(p: float) -> None:
        if p - last[0] >= 0.1 or p >= 1.0:
            last[0] = p
            pub.progress = round(p, 3)
            db.commit()

    try:
        resource = client.upload(pub.upload_session, Path(pub.video.path), progress)
    except TransientError as exc:
        if isinstance(exc.payload, dict) and exc.payload.get("session_expired"):
            pub.upload_session = ""
        raise
    vid = resource["id"]
    pub.remote_id = vid
    pub.remote_url = f"https://youtube.com/shorts/{vid}" if pub.video.shorts_ok else f"https://youtu.be/{vid}"
    pub.upload_session = ""
    pub.progress = 1.0
    pub.status = PROCESSING
    pub.thumbnail_status = pub.thumbnail_status or ("pending" if pub.thumbnail_path else "skipped")
    log(db, f"Uploaded to {account.name}: {pub.remote_url}" + (f" (goes public {publish_at} UTC)" if publish_at else ""),
        level="success", category="upload", publication_id=pub.id, account_id=account.id)


def _yt_processing(db: Session, pub: Publication) -> None:
    account = pub.account
    client = youtube_client(db, account)
    info = client.video_status(pub.remote_id)
    quota.youtube_spend(db, "videos.list")
    st = info.get("status", {})
    proc = (info.get("processingDetails") or {}).get("processingStatus", "")
    if st.get("uploadStatus") in ("rejected", "failed") or proc in ("failed", "terminated"):
        reason = st.get("rejectionReason") or st.get("failureReason") or proc
        raise PermanentError(f"YouTube did not accept the video: {reason}")
    if proc != "succeeded" and st.get("uploadStatus") != "processed":
        raise Skip("still processing")
    # Thumbnail only after the video exists and finished processing.
    if pub.thumbnail_path and pub.thumbnail_status in ("pending", ""):
        if pub.video.shorts_ok and not get_setting(db, "thumbnails").get("upload_shorts_thumbnail", True):
            pub.thumbnail_status = "skipped"
        elif not quota.youtube_can_spend(db, "thumbnails.set"):
            raise QuotaExceeded("YouTube quota exhausted before the thumbnail could be set")
        else:
            try:
                client.set_thumbnail(pub.remote_id, Path(pub.thumbnail_path))
                quota.youtube_spend(db, "thumbnails.set")
                pub.thumbnail_status = "uploaded"
                log(db, f"Thumbnail set on {pub.remote_url}", category="thumbnail", publication_id=pub.id,
                    account_id=account.id)
            except PermanentError as exc:  # e.g. channel not verified for custom thumbnails
                pub.thumbnail_status = "failed"
                log(db, f"Thumbnail rejected by YouTube (video is fine): {exc}", level="warning", category="thumbnail",
                    publication_id=pub.id, account_id=account.id)
    if st.get("publishAt") and st.get("privacyStatus") == "private":
        pub.status = SCHEDULED
        log(db, f"Scheduled on {account.name} for {st['publishAt']}", category="upload", publication_id=pub.id,
            account_id=account.id)
    else:
        _done(db, pub)


def _yt_scheduled(db: Session, pub: Publication) -> None:
    if pub.scheduled_at and utcnow() < pub.scheduled_at:
        raise Skip("not yet public")
    info = youtube_client(db, pub.account).video_status(pub.remote_id)
    quota.youtube_spend(db, "videos.list")
    if info.get("status", {}).get("privacyStatus") in ("public", "unlisted"):
        _done(db, pub)
    elif pub.scheduled_at and utcnow() > pub.scheduled_at + dt.timedelta(hours=2):
        raise PermanentError("Scheduled time passed but the video is still private on YouTube. If your Google Cloud project has not passed the YouTube API audit, YouTube locks API uploads to private (see docs/CREDENTIALS.md). Check YouTube Studio.")
    else:
        raise Skip("waiting for YouTube to publish")


# ---------------------------------------------------------------- Instagram
def _ig_cover_url(pub: Publication) -> str:
    if pub.thumbnail_mode == "none" or not pub.thumbnail_path or not config.public_base_url:
        return ""
    return f"{config.public_base_url}/media/images/{Path(pub.thumbnail_path).name}"


def _ig_upload(db: Session, pub: Publication) -> None:
    _preflight(db, pub)
    if get_setting(db, "dry_run"):
        return _simulate(db, pub)
    account = pub.account
    client = instagram_client(db, account)
    owner = str(client.profile().get("user_id") or "")
    if owner and owner != account.external_id:
        raise PermanentError("Destination check failed: token belongs to another Instagram account.")
    cover_url = _ig_cover_url(pub)
    thumb_offset = None
    if not cover_url and pub.thumbnail_mode == "frame" and pub.frame_time >= 0:
        thumb_offset = int(pub.frame_time * 1000)
    if pub.thumbnail_path and not cover_url and pub.thumbnail_mode in ("ai", "manual"):
        log(db, "Custom cover not applied: Instagram needs it at a public URL (set PUBLIC_BASE_URL on a server). "
                "Instagram will pick a frame.", level="warning", category="thumbnail", publication_id=pub.id,
            account_id=account.id)
        pub.thumbnail_status = "skipped"
    res = client.create_reel_container(
        account.external_id, caption=metadata.instagram_full_caption(pub), cover_url=cover_url,
        thumb_offset_ms=thumb_offset, share_to_feed=bool(account_setting(db, account, "share_to_feed")))
    pub.container_id = res["id"]
    pub.status = UPLOADING
    db.commit()
    client.upload_video(pub.container_id, Path(pub.video.path), res.get("uri", ""))
    pub.progress = 1.0
    pub.status = PROCESSING
    if cover_url:
        pub.thumbnail_status = "uploaded"
    log(db, f"Video sent to Instagram @{account.handle}, processing", category="upload", publication_id=pub.id,
        account_id=account.id)


def _ig_processing(db: Session, pub: Publication) -> None:
    account = pub.account
    client = instagram_client(db, account)
    st = client.container_status(pub.container_id)
    code = st.get("status_code", "")
    if code == "IN_PROGRESS":
        raise Skip("Instagram still processing")
    if code == "EXPIRED":
        pub.container_id, pub.status = "", QUEUED
        raise TransientError("Media container expired before publishing; it will be re-created.")
    if code == "ERROR":
        raise PermanentError(f"Instagram could not process the video: {st.get('status', 'unknown error')}")
    if code == "PUBLISHED":  # published before a crash; media id unknown
        pub.remote_url = pub.remote_url or f"https://www.instagram.com/{account.handle}/"
        return _done(db, pub)
    if code != "FINISHED":
        raise Skip(f"container status {code or 'unknown'}")
    if pub.scheduled_at and utcnow() < pub.scheduled_at:
        raise Skip("ready, waiting for publish time")
    limit = client.publishing_limit(account.external_id)
    used, allowed = limit.get("quota_usage"), (limit.get("config") or {}).get("quota_total")
    if used is not None and allowed and used >= allowed:
        raise QuotaExceeded(f"Instagram publishing limit reached for @{account.handle} ({used}/{allowed} in 24 h)")
    media_id = client.publish(account.external_id, pub.container_id)
    quota.instagram_spend(db, account.id)
    pub.remote_id = media_id
    try:
        pub.remote_url = client.media_info(media_id).get("permalink", "")
    except PlatformError:
        pub.remote_url = f"https://www.instagram.com/{account.handle}/"
    _done(db, pub)


def _done(db: Session, pub: Publication) -> None:
    pub.status = PUBLISHED
    pub.published_at = utcnow()
    pub.last_error = ""
    log(db, f"Published on {pub.account.name}: {pub.remote_url}", level="success", category="upload",
        publication_id=pub.id, account_id=pub.account_id)


# ---------------------------------------------------------------- driver
def _backoff(pub: Publication, exc: PlatformError) -> dt.datetime:
    now = utcnow()
    if isinstance(exc, QuotaExceeded):
        if pub.platform == "youtube":
            pac = dt.datetime.now(quota.PACIFIC)
            nxt = (pac + dt.timedelta(days=1)).replace(hour=0, minute=5, second=0, microsecond=0)
            return nxt.astimezone(dt.timezone.utc).replace(tzinfo=None)
        return now + dt.timedelta(hours=1)
    return now + min(dt.timedelta(minutes=2 ** pub.attempts), dt.timedelta(hours=6))


def step(db: Session, pub: Publication) -> None:
    """Advance one publication by one step, with error handling. Commits."""
    handlers = {
        ("youtube", QUEUED): _yt_upload, ("youtube", UPLOADING): _yt_upload,
        ("youtube", PROCESSING): _yt_processing, ("youtube", SCHEDULED): _yt_scheduled,
        ("instagram", QUEUED): _ig_upload, ("instagram", UPLOADING): _ig_upload,
        ("instagram", PROCESSING): _ig_processing,
    }
    if pub.status == DRAFT:
        prepare(db, pub)
        db.commit()
        return
    handler = handlers.get((pub.platform, pub.status))
    if handler is None:
        return
    if pub.platform == "instagram" and pub.status == UPLOADING and pub.container_id:
        pub.status = PROCESSING  # crashed after container creation: the upload is checked via container status
        handler = _ig_processing
    pub.lease_until = utcnow() + LEASE
    db.commit()
    max_retries = int(get_setting(db, "library").get("max_retries", 5))
    try:
        handler(db, pub)
        pub.attempts = 0 if pub.status in (PUBLISHED, SCHEDULED, SIMULATED) else pub.attempts
        pub.next_attempt_at = None
    except Skip:
        pass
    except AuthError as exc:
        mark_auth_failed(db, pub.account, exc)
        pub.last_error = str(exc)
        if pub.status == UPLOADING and not pub.upload_session and not pub.container_id:
            pub.status = QUEUED
    except (PermanentError, ConfigError) as exc:
        pub.status, pub.last_error = FAILED, str(exc)
        log(db, f"Publication #{pub.id} failed: {exc}", level="error", category="upload", publication_id=pub.id,
            account_id=pub.account_id, details={"payload": exc.payload} if exc.payload else None)
    except (TransientError, Exception) as exc:  # noqa: BLE001 - unknown errors are retried, then fail
        if not isinstance(exc, PlatformError):
            exc = TransientError(f"Unexpected error: {exc!r}")
        pub.attempts += 1
        pub.last_error = str(exc)
        if pub.status == UPLOADING and pub.platform == "youtube":
            pub.status = QUEUED  # resumes from the stored upload session
        if pub.attempts > max_retries and not isinstance(exc, QuotaExceeded):
            pub.status = FAILED
            log(db, f"Publication #{pub.id} failed after {pub.attempts} attempts: {exc}", level="error",
                category="upload", publication_id=pub.id, account_id=pub.account_id)
        else:
            pub.next_attempt_at = _backoff(pub, exc)
            log(db, f"Publication #{pub.id}: temporary problem, retry at {pub.next_attempt_at:%Y-%m-%d %H:%M} UTC ({exc})",
                level="warning", category="retry", publication_id=pub.id, account_id=pub.account_id)
    finally:
        pub.lease_until = None
        db.commit()


def due_publications(db: Session, limit: int = 20) -> list[Publication]:
    now = utcnow()
    rows = db.scalars(
        select(Publication).where(
            Publication.status.in_([QUEUED, UPLOADING, PROCESSING, SCHEDULED]),
            or_(Publication.next_attempt_at.is_(None), Publication.next_attempt_at <= now),
            or_(Publication.lease_until.is_(None), Publication.lease_until <= now),
        ).order_by(Publication.scheduled_at.is_(None), Publication.scheduled_at)
    ).all()
    out = []
    for pub in rows:
        if pub.status == QUEUED and due_at(db, pub) > now:
            continue
        out.append(pub)
        if len(out) >= limit:
            break
    return out


def recover_after_restart(db: Session) -> int:
    """Uploads interrupted by a crash/restart go back to the queue; YouTube resumes its upload session."""
    rows = db.scalars(select(Publication).where(Publication.status == UPLOADING)).all()
    for pub in rows:
        pub.lease_until = None
        if pub.platform == "youtube":
            pub.status = QUEUED
        log(db, f"Publication #{pub.id} was interrupted by a restart and will resume", level="warning",
            category="retry", publication_id=pub.id, account_id=pub.account_id)
    db.commit()
    return len(rows)
