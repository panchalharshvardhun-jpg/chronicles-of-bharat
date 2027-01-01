"""Connected accounts: create/update from OAuth, encrypted token storage, refresh, disconnect."""
from __future__ import annotations

import datetime as dt
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..models import Account, utcnow
from ..platforms import instagram as ig
from ..platforms import youtube as yt
from ..platforms.base import AuthError, PlatformError
from ..security import decrypt_json, encrypt_json
from .activity import log


def _parse_exp(value: str | None) -> dt.datetime | None:
    if not value:
        return None
    try:
        return dt.datetime.fromisoformat(value).astimezone(dt.timezone.utc).replace(tzinfo=None)
    except ValueError:
        return None


def save_token(account: Account, token: dict[str, Any]) -> None:
    account.token_enc = encrypt_json(token)
    account.token_expires_at = _parse_exp(token.get("expires_at"))


def load_token(account: Account) -> dict[str, Any]:
    return decrypt_json(account.token_enc)


def mark_auth_failed(db: Session, account: Account, error: Exception) -> None:
    account.auth_status = "expired"
    account.auth_error = str(error)[:500]
    log(db, f"{account.name}: authorisation lost, reconnect the account ({error})", level="error", category="auth",
        account_id=account.id)


def upsert_youtube(db: Session, token: dict[str, Any], expected_account_id: int | None = None) -> Account:
    client = yt.YouTubeClient(token)
    ch = client.my_channel()
    token = client.token
    channel_id = ch["id"]
    account = db.scalar(select(Account).where(Account.platform == "youtube", Account.external_id == channel_id))
    if expected_account_id and (account is None or account.id != expected_account_id):
        expected = db.get(Account, expected_account_id)
        raise PlatformError(f"You picked channel '{ch['snippet']['title']}', but you were reconnecting "
                            f"'{expected.name if expected else expected_account_id}'. Pick that channel in the Google picker.")
    created = account is None
    if created:
        account = Account(platform="youtube", external_id=channel_id)
        db.add(account)
    sn = ch.get("snippet", {})
    account.name = sn.get("title", channel_id)
    account.handle = sn.get("customUrl", "")
    account.profile_image = (sn.get("thumbnails", {}).get("default") or {}).get("url", "")
    account.extra = {**(account.extra or {}),
                     "uploads_playlist": ch.get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads", "")}
    account.auth_status, account.auth_error = "connected", ""
    save_token(account, token)
    db.flush()
    log(db, f"YouTube channel {'connected' if created else 'reconnected'}: {account.name} ({channel_id})",
        level="success", category="auth", account_id=account.id)
    return account


def upsert_instagram(db: Session, token: dict[str, Any], expected_account_id: int | None = None) -> Account:
    profile = ig.InstagramClient(token).profile()
    ig_id = str(profile.get("user_id") or token.get("user_id") or profile.get("id"))
    if profile.get("account_type") and profile["account_type"] not in ("BUSINESS", "MEDIA_CREATOR", "CREATOR"):
        raise PlatformError(f"@{profile.get('username')} is a personal account. Switch it to a Business or Creator "
                            "account in the Instagram app, then connect again.")
    account = db.scalar(select(Account).where(Account.platform == "instagram", Account.external_id == ig_id))
    if expected_account_id and (account is None or account.id != expected_account_id):
        raise PlatformError(f"You logged in as @{profile.get('username')}, which is not the account you were reconnecting.")
    created = account is None
    if created:
        account = Account(platform="instagram", external_id=ig_id)
        db.add(account)
    account.name = profile.get("name") or profile.get("username") or ig_id
    account.handle = profile.get("username", "")
    account.profile_image = profile.get("profile_picture_url", "")
    account.account_type = profile.get("account_type", "")
    account.auth_status, account.auth_error = "connected", ""
    save_token(account, token)
    db.flush()
    log(db, f"Instagram account {'connected' if created else 'reconnected'}: @{account.handle} ({ig_id})",
        level="success", category="auth", account_id=account.id)
    return account


def youtube_client(db: Session, account: Account) -> yt.YouTubeClient:
    def persist(tok: dict[str, Any]) -> None:
        save_token(account, tok)
        db.flush()
    return yt.YouTubeClient(load_token(account), on_token=persist)


def instagram_client(db: Session, account: Account) -> ig.InstagramClient:
    tok = load_token(account)
    if ig.needs_refresh(tok):
        try:
            tok = ig.refresh(tok)
            save_token(account, tok)
            db.flush()
        except AuthError:
            raise
        except PlatformError as exc:  # keep using the current token if it is still valid
            log(db, f"@{account.handle}: token refresh failed, will retry ({exc})", level="warning", category="auth",
                account_id=account.id)
    return ig.InstagramClient(tok)


def refresh_tokens(db: Session) -> None:
    """Keep Instagram tokens alive (60-day tokens) and flag accounts that lost authorisation."""
    for account in db.scalars(select(Account).where(Account.platform == "instagram", Account.auth_status == "connected")):
        try:
            tok = load_token(account)
            if not tok.get("access_token"):
                continue
            if ig.needs_refresh(tok):
                save_token(account, ig.refresh(tok))
                log(db, f"@{account.handle}: access token refreshed", category="auth", account_id=account.id)
        except AuthError as exc:
            mark_auth_failed(db, account, exc)
        except Exception as exc:  # one account must never block the others
            log(db, f"@{account.handle}: token refresh failed ({exc!r})", level="warning", category="auth", account_id=account.id)


def check_connection(db: Session, account: Account) -> dict[str, Any]:
    """Live test of an account's credentials (used by the 'Test connection' button)."""
    try:
        if account.platform == "youtube":
            ch = youtube_client(db, account).my_channel()
            ok = ch["id"] == account.external_id
            info = {"channel_id": ch["id"], "title": ch["snippet"]["title"]}
        else:
            client = instagram_client(db, account)
            prof = client.profile()
            ok = str(prof.get("user_id")) == account.external_id
            info = {"username": prof.get("username"), "publishing_limit": client.publishing_limit(account.external_id)}
        account.auth_status, account.auth_error = ("connected", "") if ok else ("error", "Token belongs to another account")
        return {"ok": ok, **info}
    except AuthError as exc:
        mark_auth_failed(db, account, exc)
        return {"ok": False, "error": str(exc)}
    except (PlatformError, ValueError) as exc:
        return {"ok": False, "error": str(exc)}


def disconnect(db: Session, account: Account) -> None:
    if account.platform == "youtube" and account.token_enc:
        try:
            yt.revoke(load_token(account))
        except ValueError:
            pass
    account.token_enc = ""
    account.token_expires_at = None
    account.auth_status = "disconnected"
    account.updated_at = utcnow()
    log(db, f"{account.name} disconnected. Its queue is kept and resumes if you reconnect.", category="auth",
        account_id=account.id)
