from __future__ import annotations

import datetime as dt
from typing import Any, Optional

from fastapi import APIRouter, Body, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from ..config import config
from ..db import get_db
from ..models import Account, ActivityLog, Publication, Video, utcnow
from ..serializers import log_out, parse_user_datetime, pub_out
from ..services import quota
from ..services.scheduling import normalize_schedule, tz
from ..services.settings_store import DEFAULTS, all_settings, set_setting

router = APIRouter(prefix="/api", tags=["system"])


@router.get("/health")
def health():
    from ..worker import worker
    return {"ok": True, "worker_running": worker.running, "time": utcnow().isoformat() + "Z"}


@router.get("/dashboard")
def dashboard(db: Session = Depends(get_db)):
    zone = tz(db)
    accounts = db.execute(select(Account.platform, Account.auth_status, func.count()).group_by(Account.platform, Account.auth_status)).all()

    def n_accounts(platform: str) -> int:
        return sum(c for p, s, c in accounts if p == platform and s != "disconnected")

    counts = dict(db.execute(select(Publication.status, func.count()).group_by(Publication.status)).all())
    upcoming = db.scalars(select(Publication).where(
        Publication.status.in_(["awaiting_approval", "queued", "processing", "scheduled"]),
        Publication.scheduled_at.is_not(None)).order_by(Publication.scheduled_at).limit(12)).all()
    recent = db.scalars(select(ActivityLog).order_by(ActivityLog.id.desc()).limit(15)).all()
    needs_attention = db.scalars(select(Account).where(Account.auth_status.in_(["expired", "error"]))).all()
    from ..services.settings_store import get_setting
    from ..worker import worker
    return {
        "youtube_channels": n_accounts("youtube"),
        "instagram_accounts": n_accounts("instagram"),
        "videos": db.scalar(select(func.count()).select_from(Video).where(Video.status == "ready")) or 0,
        "awaiting_publication": sum(counts.get(s, 0) for s in ("draft", "awaiting_approval", "queued")),
        "awaiting_approval": counts.get("awaiting_approval", 0),
        "scheduled": counts.get("queued", 0) + counts.get("scheduled", 0) + counts.get("processing", 0) + counts.get("uploading", 0),
        "published": counts.get("published", 0),
        "failed": counts.get("failed", 0),
        "simulated": counts.get("simulated", 0),
        "upcoming": [pub_out(db, p, zone, brief=True) for p in upcoming],
        "recent_activity": [log_out(r) for r in recent],
        "needs_attention": [{"id": a.id, "name": a.name, "platform": a.platform, "auth_status": a.auth_status,
                             "auth_error": a.auth_error} for a in needs_attention],
        "quota": quota.summary(db),
        "dry_run": get_setting(db, "dry_run"),
        "approval_required": get_setting(db, "approval_required"),
        "worker": {"running": worker.running, "last_tick": worker.last_tick, "last_error": worker.last_error},
    }


@router.get("/calendar")
def calendar(start: str, end: str, platform: Optional[str] = None, account_id: Optional[int] = None,
             db: Session = Depends(get_db)):
    zone = tz(db)
    s, e = parse_user_datetime(start, zone), parse_user_datetime(end, zone)
    q = select(Publication).where(Publication.scheduled_at >= s, Publication.scheduled_at < e,
                                  Publication.status != "cancelled").order_by(Publication.scheduled_at)
    if platform:
        q = q.where(Publication.platform == platform)
    if account_id:
        q = q.where(Publication.account_id == account_id)
    return [pub_out(db, p, zone, brief=True) for p in db.scalars(q)]


@router.get("/settings")
def get_settings(db: Session = Depends(get_db)):
    return {"settings": all_settings(db), "static": {
        "timezone_default": config.timezone, "youtube_daily_quota": config.youtube_daily_quota,
        "youtube_upload_cost": config.youtube_upload_cost, "anthropic_model_default": config.anthropic_model,
        "public_base_url": config.public_base_url, "app_base_url": config.app_base_url,
        "inbox_dir": str(config.inbox_dir), "worker_interval_seconds": config.worker_interval_seconds,
    }}


@router.put("/settings/{key}")
def put_setting(key: str, value: Any = Body(...), db: Session = Depends(get_db)):
    if key not in DEFAULTS:
        raise HTTPException(404, f"Unknown setting {key}")
    if key == "global_schedule":
        try:
            value = normalize_schedule(value)
        except (ValueError, TypeError, AttributeError) as exc:
            raise HTTPException(422, f"Invalid schedule: {exc}")
    if key == "timezone":
        from zoneinfo import ZoneInfo
        try:
            ZoneInfo(value)
        except Exception:
            raise HTTPException(422, f"Unknown timezone {value}")
    new = set_setting(db, key, value)
    from ..services.activity import log
    log(db, f"Setting '{key}' changed", category="settings", details={"value": new})
    db.commit()
    return {"key": key, "value": new}


@router.get("/logs")
def logs(level: Optional[str] = None, category: Optional[str] = None, account_id: Optional[int] = None,
         publication_id: Optional[int] = None, limit: int = 200, before_id: Optional[int] = None,
         db: Session = Depends(get_db)):
    q = select(ActivityLog).order_by(ActivityLog.id.desc()).limit(min(limit, 1000))
    if level:
        q = q.where(ActivityLog.level.in_(level.split(",")))
    if category:
        q = q.where(ActivityLog.category == category)
    if account_id:
        q = q.where(ActivityLog.account_id == account_id)
    if publication_id:
        q = q.where(ActivityLog.publication_id == publication_id)
    if before_id:
        q = q.where(ActivityLog.id < before_id)
    return [log_out(r) for r in db.scalars(q)]


@router.post("/worker/run")
def run_worker():
    from ..worker import worker
    return worker.tick()


@router.get("/quota")
def get_quota(db: Session = Depends(get_db)):
    return quota.summary(db)
