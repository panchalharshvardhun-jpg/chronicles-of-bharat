"""Per-account publishing slots (Europe/Zurich by default)."""
from __future__ import annotations

import datetime as dt
from zoneinfo import ZoneInfo

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import AWAITING_APPROVAL, DRAFT, QUEUED, Account, Publication, utcnow
from .settings_store import get_setting

OPEN_SLOT_STATUSES = {"draft", "awaiting_approval", "queued", "uploading", "processing", "scheduled", "published", "simulated"}


def tz(db: Session) -> ZoneInfo:
    return ZoneInfo(get_setting(db, "timezone") or "Europe/Zurich")


def parse_hhmm(value: str) -> dt.time:
    h, m = value.strip().split(":")
    t = dt.time(int(h), int(m))
    return t


def normalize_schedule(schedule: dict) -> dict:
    times = sorted({parse_hhmm(t).strftime("%H:%M") for t in schedule.get("times", [])})
    days = sorted({int(d) for d in schedule.get("days", range(7)) if 0 <= int(d) <= 6})
    return {"times": times, "days": days}


def account_schedule(db: Session, account: Account) -> dict:
    if account.use_global_schedule or not account.schedule:
        return normalize_schedule(get_setting(db, "global_schedule"))
    return normalize_schedule(account.schedule)


def to_utc_naive(local: dt.datetime) -> dt.datetime:
    return local.astimezone(dt.timezone.utc).replace(tzinfo=None)


def to_local(db: Session, utc_naive: dt.datetime | None) -> dt.datetime | None:
    if utc_naive is None:
        return None
    return utc_naive.replace(tzinfo=dt.timezone.utc).astimezone(tz(db))


def taken_slots(db: Session, account_id: int) -> set[dt.datetime]:
    rows = db.scalars(
        select(Publication.scheduled_at).where(
            Publication.account_id == account_id,
            Publication.status.in_(OPEN_SLOT_STATUSES),
            Publication.scheduled_at.is_not(None),
        )
    )
    return {r.replace(second=0, microsecond=0) for r in rows if r}


def upcoming_slots(db: Session, account: Account, count: int, after: dt.datetime | None = None,
                   horizon_days: int = 366) -> list[dt.datetime]:
    """Next `count` free slots (UTC, naive) for an account."""
    sched = account_schedule(db, account)
    if not sched["times"] or not sched["days"]:
        return []
    zone = tz(db)
    earliest = (after or utcnow()) + dt.timedelta(minutes=10)
    taken = taken_slots(db, account.id)
    start_day = earliest.replace(tzinfo=dt.timezone.utc).astimezone(zone).date()
    out: list[dt.datetime] = []
    for offset in range(horizon_days):
        day = start_day + dt.timedelta(days=offset)
        if day.weekday() not in sched["days"]:
            continue
        for t in sched["times"]:
            local = dt.datetime.combine(day, parse_hhmm(t), tzinfo=zone)
            utc = to_utc_naive(local)
            if utc <= earliest or utc in taken:
                continue
            out.append(utc)
            taken.add(utc)
            if len(out) >= count:
                return out
    return out


def next_free_slot(db: Session, account: Account) -> dt.datetime | None:
    slots = upcoming_slots(db, account, 1)
    return slots[0] if slots else None


def reflow_overdue(db: Session, account: Account) -> int:
    """Move auto-slotted items whose time has passed (paused account, late approval) to new free slots."""
    now = utcnow()
    rows = db.scalars(
        select(Publication).where(
            Publication.account_id == account.id,
            Publication.auto_slot.is_(True),
            Publication.status.in_([DRAFT, AWAITING_APPROVAL, QUEUED]),
            Publication.scheduled_at.is_not(None),
            Publication.scheduled_at < now - dt.timedelta(minutes=30),
        ).order_by(Publication.scheduled_at)
    ).all()
    for pub in rows:
        pub.scheduled_at = None
        db.flush()
        pub.scheduled_at = next_free_slot(db, account)
    db.flush()
    return len(rows)
