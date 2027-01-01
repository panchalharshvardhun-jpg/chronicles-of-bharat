"""Turn database rows into API JSON (never includes tokens)."""
from __future__ import annotations

import datetime as dt
from zoneinfo import ZoneInfo

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from .models import Account, ActivityLog, Publication, Video
from .services.scheduling import account_schedule, next_free_slot, tz


def iso_utc(value: dt.datetime | None) -> str | None:
    return value.replace(tzinfo=dt.timezone.utc).isoformat() if value else None


def iso_local(value: dt.datetime | None, zone: ZoneInfo) -> str | None:
    return value.replace(tzinfo=dt.timezone.utc).astimezone(zone).isoformat() if value else None


def parse_user_datetime(value: str | None, zone: ZoneInfo) -> dt.datetime | None:
    """Naive input = local time (Europe/Zurich by default). Returns naive UTC."""
    if not value:
        return None
    parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=zone)
    return parsed.astimezone(dt.timezone.utc).replace(tzinfo=None)


def account_out(db: Session, a: Account, with_stats: bool = True) -> dict:
    zone = tz(db)
    out = {
        "id": a.id, "platform": a.platform, "external_id": a.external_id, "name": a.name, "handle": a.handle,
        "profile_image": a.profile_image, "account_type": a.account_type, "auth_status": a.auth_status,
        "auth_error": a.auth_error, "token_expires_at": iso_utc(a.token_expires_at), "paused": a.paused,
        "use_global_schedule": a.use_global_schedule, "schedule": account_schedule(db, a),
        "custom_schedule": a.schedule or {}, "settings": a.settings or {},
        "created_at": iso_utc(a.created_at),
    }
    if with_stats:
        counts = dict(db.execute(select(Publication.status, func.count()).where(Publication.account_id == a.id)
                                 .group_by(Publication.status)).all())
        out["stats"] = {
            "waiting": sum(counts.get(s, 0) for s in ("draft", "awaiting_approval", "queued")),
            "awaiting_approval": counts.get("awaiting_approval", 0),
            "scheduled": counts.get("scheduled", 0) + counts.get("queued", 0),
            "published": counts.get("published", 0),
            "failed": counts.get("failed", 0),
            "simulated": counts.get("simulated", 0),
        }
        nxt = db.scalar(select(func.min(Publication.scheduled_at)).where(
            Publication.account_id == a.id, Publication.status.in_(["awaiting_approval", "queued", "scheduled", "processing"])))
        out["next_post"] = iso_local(nxt, zone)
        out["next_free_slot"] = iso_local(next_free_slot(db, a), zone)
    return out


def video_out(db: Session, v: Video, with_pubs: bool = True) -> dict:
    zone = tz(db)
    out = {
        "id": v.id, "original_name": v.original_name, "sha256": v.sha256, "size_bytes": v.size_bytes,
        "duration": v.duration, "width": v.width, "height": v.height, "fps": v.fps, "video_codec": v.video_codec,
        "audio_codec": v.audio_codec, "shorts_ok": v.shorts_ok, "reels_ok": v.reels_ok,
        "suitability_notes": v.suitability_notes or [], "has_preview": bool(v.preview_path), "topic": v.topic,
        "transcript": v.transcript, "ai_suggestions": v.ai_suggestions or {}, "status": v.status,
        "created_at": iso_utc(v.created_at),
    }
    if with_pubs:
        out["publications"] = [pub_out(db, p, zone, brief=True) for p in v.publications]
    return out


def pub_out(db: Session, p: Publication, zone: ZoneInfo | None = None, brief: bool = False) -> dict:
    zone = zone or tz(db)
    out = {
        "id": p.id, "video_id": p.video_id, "account_id": p.account_id, "platform": p.platform, "status": p.status,
        "scheduled_at": iso_utc(p.scheduled_at), "scheduled_local": iso_local(p.scheduled_at, zone),
        "auto_slot": p.auto_slot, "account_name": p.account.name if p.account else "",
        "account_handle": p.account.handle if p.account else "", "title": p.title, "remote_url": p.remote_url,
        "progress": p.progress, "last_error": p.last_error, "approved": p.approved, "dry_run": p.dry_run,
        "thumbnail_status": p.thumbnail_status, "has_thumbnail": bool(p.thumbnail_path),
        "published_at": iso_utc(p.published_at),
    }
    if not brief:
        out.update({
            "description": p.description, "tags": p.tags or [], "hashtags": p.hashtags or [],
            "category_id": p.category_id, "caption": p.caption, "cta": p.cta, "visibility": p.visibility,
            "metadata_source": p.metadata_source, "thumbnail_mode": p.thumbnail_mode, "thumbnail_text": p.thumbnail_text,
            "frame_time": p.frame_time, "allow_duplicate": p.allow_duplicate, "remote_id": p.remote_id,
            "attempts": p.attempts, "next_attempt_at": iso_utc(p.next_attempt_at),
            "video_name": p.video.original_name if p.video else "", "video_duration": p.video.duration if p.video else 0,
            "shorts_ok": p.video.shorts_ok if p.video else False,
        })
    return out


def log_out(row: ActivityLog) -> dict:
    return {"id": row.id, "ts": iso_utc(row.ts), "level": row.level, "category": row.category,
            "account_id": row.account_id, "publication_id": row.publication_id, "video_id": row.video_id,
            "message": row.message, "details": row.details or {}}
