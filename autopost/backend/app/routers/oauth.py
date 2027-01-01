"""OAuth flows. Connecting another channel/account = press 'Connect' again in the dashboard."""
from __future__ import annotations

import datetime as dt
import secrets
import urllib.parse
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy import delete
from sqlalchemy.orm import Session

from ..config import config
from ..db import get_db
from ..models import OAuthState, utcnow
from ..platforms import instagram as ig
from ..platforms import youtube as yt
from ..platforms.base import PlatformError
from ..services import accounts as svc
from ..services.activity import log

router = APIRouter(prefix="/api/oauth", tags=["oauth"])


def _new_state(db: Session, platform: str, reconnect: Optional[int]) -> str:
    db.execute(delete(OAuthState).where(OAuthState.created_at < utcnow() - dt.timedelta(hours=1)))
    state = secrets.token_urlsafe(24)
    db.add(OAuthState(state=state, platform=platform, reconnect_account_id=reconnect))
    db.commit()
    return state


def _take_state(db: Session, state: str, platform: str) -> OAuthState:
    row = db.get(OAuthState, state or "")
    if not row or row.platform != platform or row.created_at < utcnow() - dt.timedelta(hours=1):
        raise HTTPException(400, "Invalid or expired OAuth state. Start the connection again from the dashboard.")
    db.delete(row)
    db.flush()
    return row


def _back(platform: str, ok: bool, message: str) -> RedirectResponse:
    q = urllib.parse.urlencode({"oauth": "ok" if ok else "error", "message": message})
    return RedirectResponse(f"/{platform}?{q}", status_code=303)


@router.get("/status")
def status():
    return {
        "google_configured": bool(config.google_client_id and config.google_client_secret),
        "instagram_configured": bool(config.instagram_app_id and config.instagram_app_secret),
        "google_redirect_uri": config.google_redirect_uri,
        "instagram_redirect_uri": config.instagram_redirect_uri,
        "anthropic_configured": bool(config.anthropic_api_key),
        "openai_configured": bool(config.openai_api_key),
        "public_base_url": config.public_base_url,
    }


@router.get("/google/start")
def google_start(reconnect: Optional[int] = None, db: Session = Depends(get_db)):
    try:
        return RedirectResponse(yt.authorization_url(_new_state(db, "youtube", reconnect)))
    except PlatformError as exc:
        return _back("youtube", False, str(exc))


@router.get("/google/callback")
def google_callback(state: str = "", code: str = "", error: str = "", db: Session = Depends(get_db)):
    if error:
        return _back("youtube", False, f"Google: {error}")
    row = _take_state(db, state, "youtube")
    try:
        account = svc.upsert_youtube(db, yt.exchange_code(code), row.reconnect_account_id)
        db.commit()
        return _back("youtube", True, f"Connected {account.name}")
    except PlatformError as exc:
        db.rollback()
        log(db, f"YouTube connection failed: {exc}", level="error", category="auth")
        db.commit()
        return _back("youtube", False, str(exc))


@router.get("/instagram/start")
def instagram_start(reconnect: Optional[int] = None, db: Session = Depends(get_db)):
    try:
        return RedirectResponse(ig.authorization_url(_new_state(db, "instagram", reconnect)))
    except PlatformError as exc:
        return _back("instagram", False, str(exc))


@router.get("/instagram/callback")
def instagram_callback(state: str = "", code: str = "", error: str = "", error_description: str = "",
                       db: Session = Depends(get_db)):
    if error:
        return _back("instagram", False, f"Instagram: {error_description or error}")
    row = _take_state(db, state, "instagram")
    try:
        account = svc.upsert_instagram(db, ig.exchange_code(code.split("#")[0]), row.reconnect_account_id)
        db.commit()
        return _back("instagram", True, f"Connected @{account.handle}")
    except PlatformError as exc:
        db.rollback()
        log(db, f"Instagram connection failed: {exc}", level="error", category="auth")
        db.commit()
        return _back("instagram", False, str(exc))
