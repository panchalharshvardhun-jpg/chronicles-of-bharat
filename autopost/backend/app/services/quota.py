"""API quota tracking.

YouTube: the quota belongs to the Google Cloud *project* (shared by all channels), default
10,000 units/day, reset at midnight Pacific time. A video upload costs YOUTUBE_UPLOAD_COST units
(1,600 by default; check your project's quota page). 20 uploads/day needs a quota increase.

Instagram: each account may publish a limited number of posts per rolling 24 h
(INSTAGRAM_DAILY_PUBLISH_LIMIT); the live value is also read from content_publishing_limit.
"""
from __future__ import annotations

import datetime as dt
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..config import config
from ..models import QuotaUsage

PACIFIC = ZoneInfo("America/Los_Angeles")

YOUTUBE_COSTS = {
    "videos.insert": None,   # taken from config.youtube_upload_cost
    "thumbnails.set": 50,
    "channels.list": 1,
    "videos.list": 1,
}


def _day(provider: str) -> str:
    tz = PACIFIC if provider == "youtube" else dt.timezone.utc
    return dt.datetime.now(tz).strftime("%Y-%m-%d")


def _row(db: Session, provider: str, key: str) -> QuotaUsage:
    day = _day(provider)
    row = db.scalar(select(QuotaUsage).where(QuotaUsage.provider == provider, QuotaUsage.key == key, QuotaUsage.day == day))
    if row is None:
        row = QuotaUsage(provider=provider, key=key, day=day, units=0)
        db.add(row)
        db.flush()
    return row


def youtube_cost(method: str) -> int:
    cost = YOUTUBE_COSTS.get(method, 1)
    return config.youtube_upload_cost if cost is None else cost


def youtube_used(db: Session) -> int:
    return _row(db, "youtube", "project").units


def youtube_can_spend(db: Session, method: str) -> bool:
    return youtube_used(db) + youtube_cost(method) <= config.youtube_daily_quota


def youtube_spend(db: Session, method: str) -> None:
    _row(db, "youtube", "project").units += youtube_cost(method)
    db.flush()


def instagram_used(db: Session, account_id: int) -> int:
    return _row(db, "instagram", str(account_id)).units


def instagram_spend(db: Session, account_id: int) -> None:
    _row(db, "instagram", str(account_id)).units += 1
    db.flush()


def summary(db: Session) -> dict:
    return {
        "youtube": {
            "used": youtube_used(db),
            "limit": config.youtube_daily_quota,
            "upload_cost": config.youtube_upload_cost,
            "uploads_left_today": max(0, (config.youtube_daily_quota - youtube_used(db)) // max(1, config.youtube_upload_cost)),
            "resets": "midnight Pacific time",
        },
        "instagram": {"per_account_limit": config.instagram_daily_publish_limit},
    }
