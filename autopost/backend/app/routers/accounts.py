from __future__ import annotations

from typing import Any, Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Account
from ..serializers import account_out, iso_local
from ..services import accounts as svc
from ..services.activity import log
from ..services.scheduling import normalize_schedule, reflow_overdue, tz, upcoming_slots

router = APIRouter(prefix="/api/accounts", tags=["accounts"])


class AccountPatch(BaseModel):
    paused: Optional[bool] = None
    use_global_schedule: Optional[bool] = None
    schedule: Optional[dict[str, Any]] = None       # {"times": ["12:00","18:00"], "days": [0..6]}
    settings: Optional[dict[str, Any]] = None       # merged into existing account settings


def _get(db: Session, account_id: int) -> Account:
    account = db.get(Account, account_id)
    if not account:
        raise HTTPException(404, "Account not found")
    return account


@router.get("")
def list_accounts(platform: Optional[str] = None, db: Session = Depends(get_db)):
    q = select(Account).order_by(Account.platform, Account.id)
    if platform:
        q = q.where(Account.platform == platform)
    return [account_out(db, a) for a in db.scalars(q)]


@router.get("/{account_id}")
def get_account(account_id: int, db: Session = Depends(get_db)):
    return account_out(db, _get(db, account_id))


@router.patch("/{account_id}")
def patch_account(account_id: int, body: AccountPatch, db: Session = Depends(get_db)):
    a = _get(db, account_id)
    if body.schedule is not None:
        try:
            a.schedule = normalize_schedule(body.schedule)
        except (ValueError, TypeError) as exc:
            raise HTTPException(422, f"Invalid schedule: {exc}")
    if body.use_global_schedule is not None:
        a.use_global_schedule = body.use_global_schedule
    if body.settings is not None:
        merged = dict(a.settings or {})
        for k, v in body.settings.items():
            if v is None:
                merged.pop(k, None)   # null = back to the global default
            else:
                merged[k] = v
        a.settings = merged
    if body.paused is not None and body.paused != a.paused:
        a.paused = body.paused
        log(db, f"{a.name} {'paused' if a.paused else 'resumed'}", category="schedule", account_id=a.id)
        if not a.paused:
            reflow_overdue(db, a)
    db.commit()
    return account_out(db, a)


@router.post("/{account_id}/pause")
def pause(account_id: int, db: Session = Depends(get_db)):
    return patch_account(account_id, AccountPatch(paused=True), db)


@router.post("/{account_id}/resume")
def resume(account_id: int, db: Session = Depends(get_db)):
    return patch_account(account_id, AccountPatch(paused=False), db)


@router.get("/{account_id}/slots")
def slots(account_id: int, count: int = 10, db: Session = Depends(get_db)):
    a = _get(db, account_id)
    zone = tz(db)
    return [iso_local(s, zone) for s in upcoming_slots(db, a, min(count, 100))]


@router.post("/{account_id}/test")
def test_connection(account_id: int, db: Session = Depends(get_db)):
    a = _get(db, account_id)
    if not a.token_enc:
        raise HTTPException(400, "Account is disconnected")
    result = svc.check_connection(db, a)
    db.commit()
    return result


@router.post("/{account_id}/disconnect")
def disconnect(account_id: int, db: Session = Depends(get_db)):
    a = _get(db, account_id)
    svc.disconnect(db, a)
    db.commit()
    return account_out(db, a)


@router.delete("/{account_id}")
def delete(account_id: int, db: Session = Depends(get_db)):
    a = _get(db, account_id)
    if a.auth_status != "disconnected":
        raise HTTPException(400, "Disconnect the account before removing it")
    log(db, f"{a.name} removed with its queue and history", level="warning", category="auth")
    db.delete(a)
    db.commit()
    return {"ok": True}
