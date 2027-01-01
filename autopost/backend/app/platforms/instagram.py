"""Instagram API with Instagram Login (Business and Creator accounts), over plain HTTPS.

Every Instagram account authorises separately and gets its own long-lived token (60 days,
refreshed automatically), so accounts never share a token and can be connected/disconnected
independently.

Publishing a Reel:
  1. POST /{ig-user-id}/media  media_type=REELS, upload_type=resumable, caption, cover_url/thumb_offset
  2. POST https://rupload.facebook.com/ig-api-upload/{version}/{container-id}  (the video bytes)
  3. GET  /{container-id}?fields=status_code  until FINISHED
  4. POST /{ig-user-id}/media_publish  creation_id=<container-id>
"""
from __future__ import annotations

import datetime as dt
import os
import urllib.parse
from pathlib import Path
from typing import Any, Optional

import httpx

from ..config import config
from .base import (AuthError, ConfigError, PermanentError, QuotaExceeded, TransientError, http_client,
                   raise_for_network)

AUTHORIZE_URL = "https://www.instagram.com/oauth/authorize"
SHORT_TOKEN_URL = "https://api.instagram.com/oauth/access_token"
GRAPH = "https://graph.instagram.com"
RUPLOAD = "https://rupload.facebook.com/ig-api-upload"
SCOPES = ["instagram_business_basic", "instagram_business_content_publish"]


def _v() -> str:
    return config.instagram_graph_version


def _require_config() -> None:
    if not (config.instagram_app_id and config.instagram_app_secret):
        raise ConfigError("INSTAGRAM_APP_ID / INSTAGRAM_APP_SECRET are not set. See docs/CREDENTIALS.md.")


def authorization_url(state: str) -> str:
    _require_config()
    params = {
        "client_id": config.instagram_app_id,
        "redirect_uri": config.instagram_redirect_uri,
        "response_type": "code",
        "scope": ",".join(SCOPES),
        "state": state,
        "force_reauth": "true",  # show the login so you can pick a different account each time
    }
    return f"{AUTHORIZE_URL}?{urllib.parse.urlencode(params)}"


def _check(r: httpx.Response) -> dict[str, Any]:
    try:
        body = r.json()
    except ValueError:
        body = {"raw": r.text[:500]}
    if r.status_code == 200 and "error" not in body:
        return body
    err = body.get("error", {}) if isinstance(body.get("error"), dict) else {"message": str(body)}
    code = err.get("code")
    msg = f"Instagram API {r.status_code}: {err.get('message') or body}"
    if code == 190 or r.status_code == 401:
        raise AuthError(msg, status=r.status_code, payload=err)
    if code in (4, 17, 32, 613) or err.get("error_subcode") == 2207042:  # rate / publishing limits
        raise QuotaExceeded(msg, status=r.status_code, payload=err)
    if code in (1, 2) or r.status_code >= 500 or err.get("is_transient"):
        raise TransientError(msg, status=r.status_code, payload=err)
    raise PermanentError(msg, status=r.status_code, payload=err)


def _get(url: str, params: dict[str, Any], timeout: float = 60) -> dict[str, Any]:
    try:
        with http_client(timeout) as c:
            return _check(c.get(url, params=params))
    except httpx.HTTPError as exc:
        raise_for_network(exc)
    return {}


def _post(url: str, data: dict[str, Any], timeout: float = 60) -> dict[str, Any]:
    try:
        with http_client(timeout) as c:
            return _check(c.post(url, data=data))
    except httpx.HTTPError as exc:
        raise_for_network(exc)
    return {}


def _expiry(seconds: int) -> str:
    return (dt.datetime.now(dt.timezone.utc) + dt.timedelta(seconds=int(seconds))).isoformat()


def exchange_code(code: str) -> dict[str, Any]:
    _require_config()
    short = _post(SHORT_TOKEN_URL, {
        "client_id": config.instagram_app_id, "client_secret": config.instagram_app_secret,
        "grant_type": "authorization_code", "redirect_uri": config.instagram_redirect_uri, "code": code,
    })
    if "data" in short and isinstance(short["data"], list):  # some API versions wrap the response
        short = short["data"][0]
    long = _get(f"{GRAPH}/access_token", {
        "grant_type": "ig_exchange_token", "client_secret": config.instagram_app_secret,
        "access_token": short["access_token"],
    })
    return {"access_token": long["access_token"], "user_id": str(short.get("user_id", "")),
            "expires_at": _expiry(long.get("expires_in", 5184000)),
            "issued_at": dt.datetime.now(dt.timezone.utc).isoformat()}


def refresh(tok: dict[str, Any]) -> dict[str, Any]:
    """Long-lived tokens can be refreshed once they are at least 24 h old and still valid."""
    new = _get(f"{GRAPH}/refresh_access_token", {"grant_type": "ig_refresh_token", "access_token": tok["access_token"]})
    return {**tok, "access_token": new["access_token"], "expires_at": _expiry(new.get("expires_in", 5184000)),
            "issued_at": dt.datetime.now(dt.timezone.utc).isoformat()}


def needs_refresh(tok: dict[str, Any], days_before: int = 10) -> bool:
    try:
        exp = dt.datetime.fromisoformat(tok["expires_at"])
        issued = dt.datetime.fromisoformat(tok.get("issued_at") or tok["expires_at"]) if tok.get("issued_at") else None
    except (KeyError, ValueError):
        return True
    now = dt.datetime.now(dt.timezone.utc)
    old_enough = issued is None or now - issued > dt.timedelta(hours=24)
    return old_enough and exp - now < dt.timedelta(days=days_before)


class InstagramClient:
    """Client for ONE Instagram professional account."""

    def __init__(self, token: dict[str, Any]):
        self.token = token

    @property
    def _at(self) -> str:
        return self.token["access_token"]

    def profile(self) -> dict[str, Any]:
        return _get(f"{GRAPH}/{_v()}/me", {
            "fields": "user_id,username,name,profile_picture_url,account_type", "access_token": self._at})

    def publishing_limit(self, ig_id: str) -> dict[str, Any]:
        data = _get(f"{GRAPH}/{_v()}/{ig_id}/content_publishing_limit",
                    {"fields": "quota_usage,config", "access_token": self._at})
        items = data.get("data", [])
        return items[0] if items else {}

    def create_reel_container(self, ig_id: str, *, caption: str, cover_url: str = "", thumb_offset_ms: Optional[int] = None,
                              share_to_feed: bool = True) -> dict[str, Any]:
        data: dict[str, Any] = {"media_type": "REELS", "upload_type": "resumable", "caption": caption,
                                "share_to_feed": "true" if share_to_feed else "false", "access_token": self._at}
        if cover_url:
            data["cover_url"] = cover_url
        elif thumb_offset_ms is not None:
            data["thumb_offset"] = str(int(thumb_offset_ms))
        return _post(f"{GRAPH}/{_v()}/{ig_id}/media", data)

    def upload_video(self, container_id: str, path: Path, upload_uri: str = "") -> None:
        size = os.path.getsize(path)
        url = upload_uri or f"{RUPLOAD}/{_v()}/{container_id}"
        headers = {"Authorization": f"OAuth {self._at}", "offset": "0", "file_size": str(size),
                   "Content-Type": "application/octet-stream"}
        try:
            with http_client(900) as c, open(path, "rb") as f:
                r = c.post(url, headers=headers, content=f.read())
        except httpx.HTTPError as exc:
            raise_for_network(exc)
        body = _check(r)
        if not body.get("success", True):
            raise TransientError(f"Instagram upload not accepted: {body}")

    def container_status(self, container_id: str) -> dict[str, Any]:
        return _get(f"{GRAPH}/{_v()}/{container_id}", {"fields": "status_code,status", "access_token": self._at})

    def publish(self, ig_id: str, container_id: str) -> str:
        return _post(f"{GRAPH}/{_v()}/{ig_id}/media_publish", {"creation_id": container_id, "access_token": self._at})["id"]

    def media_info(self, media_id: str) -> dict[str, Any]:
        return _get(f"{GRAPH}/{_v()}/{media_id}", {"fields": "id,permalink,timestamp,media_type", "access_token": self._at})
