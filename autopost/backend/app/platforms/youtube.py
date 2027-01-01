"""YouTube Data API v3 + Google OAuth 2.0, over plain HTTPS (httpx).

One OAuth connection per channel: during consent Google shows the account/channel picker, where you
choose the personal channel or a Brand Account channel. Each channel therefore gets its own refresh
token, so channels can be connected and disconnected independently, all under one Google login.
"""
from __future__ import annotations

import datetime as dt
import json
import os
import urllib.parse
from pathlib import Path
from typing import Any, Callable, Optional

import httpx

from ..config import config
from .base import (AuthError, ConfigError, PermanentError, QuotaExceeded, TransientError, http_client,
                   raise_for_network)

AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
TOKEN_URL = "https://oauth2.googleapis.com/token"
REVOKE_URL = "https://oauth2.googleapis.com/revoke"
API = "https://www.googleapis.com/youtube/v3"
UPLOAD_API = "https://www.googleapis.com/upload/youtube/v3"
SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube.readonly",
]
CHUNK = 8 * 1024 * 1024  # multiple of 256 KiB, as the resumable protocol requires


def _require_config() -> None:
    if not (config.google_client_id and config.google_client_secret):
        raise ConfigError("GOOGLE_CLIENT_ID / GOOGLE_CLIENT_SECRET are not set. See docs/CREDENTIALS.md.")


def authorization_url(state: str) -> str:
    _require_config()
    params = {
        "client_id": config.google_client_id,
        "redirect_uri": config.google_redirect_uri,
        "response_type": "code",
        "scope": " ".join(SCOPES),
        "access_type": "offline",
        "include_granted_scopes": "true",
        "prompt": "select_account consent",  # always show the channel picker and return a refresh token
        "state": state,
    }
    return f"{AUTH_URL}?{urllib.parse.urlencode(params)}"


def _token_request(data: dict[str, str]) -> dict[str, Any]:
    try:
        with http_client(30) as c:
            r = c.post(TOKEN_URL, data=data)
    except httpx.HTTPError as exc:
        raise_for_network(exc)
    body = r.json() if r.headers.get("content-type", "").startswith("application/json") else {"raw": r.text}
    if r.status_code == 200:
        return body
    if body.get("error") in ("invalid_grant", "unauthorized_client", "invalid_client"):
        raise AuthError(f"Google refused the token: {body.get('error')} {body.get('error_description', '')}", status=r.status_code)
    if r.status_code >= 500:
        raise TransientError(f"Google token endpoint {r.status_code}", status=r.status_code)
    raise PermanentError(f"Google token error: {body}", status=r.status_code)


def _with_expiry(tok: dict[str, Any]) -> dict[str, Any]:
    tok = dict(tok)
    tok["expires_at"] = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(seconds=int(tok.get("expires_in", 3600)) - 60)).isoformat()
    return tok


def exchange_code(code: str) -> dict[str, Any]:
    _require_config()
    tok = _token_request({
        "code": code, "client_id": config.google_client_id, "client_secret": config.google_client_secret,
        "redirect_uri": config.google_redirect_uri, "grant_type": "authorization_code",
    })
    if "refresh_token" not in tok:
        raise PermanentError("Google returned no refresh token. Remove the app's access at "
                             "https://myaccount.google.com/permissions and connect again.")
    return _with_expiry(tok)


def refresh(tok: dict[str, Any]) -> dict[str, Any]:
    _require_config()
    new = _token_request({
        "client_id": config.google_client_id, "client_secret": config.google_client_secret,
        "refresh_token": tok["refresh_token"], "grant_type": "refresh_token",
    })
    merged = {**tok, **new}
    return _with_expiry(merged)


def revoke(tok: dict[str, Any]) -> None:
    token = tok.get("refresh_token") or tok.get("access_token")
    if not token:
        return
    try:
        with http_client(20) as c:
            c.post(REVOKE_URL, params={"token": token})
    except httpx.HTTPError:
        pass


def _error(r: httpx.Response) -> None:
    try:
        err = r.json().get("error", {})
    except (json.JSONDecodeError, AttributeError):
        err = {}
    reasons = {e.get("reason") for e in err.get("errors", []) if isinstance(e, dict)}
    msg = f"YouTube API {r.status_code}: {err.get('message') or r.text[:300]}"
    if r.status_code == 401:
        raise AuthError(msg, status=401, payload=err)
    if reasons & {"quotaExceeded", "dailyLimitExceeded", "uploadLimitExceeded"}:
        raise QuotaExceeded(msg, status=r.status_code, payload=err)
    if reasons & {"rateLimitExceeded", "userRateLimitExceeded", "backendError"} or r.status_code in (429, 500, 502, 503, 504):
        raise TransientError(msg, status=r.status_code, payload=err)
    raise PermanentError(msg, status=r.status_code, payload=err)


class YouTubeClient:
    """Authenticated client for ONE channel. `on_token` persists refreshed tokens."""

    def __init__(self, token: dict[str, Any], on_token: Optional[Callable[[dict[str, Any]], None]] = None):
        self.token = token
        self.on_token = on_token

    # ---- auth ---------------------------------------------------------
    def _access_token(self) -> str:
        exp = self.token.get("expires_at")
        expired = True
        if exp:
            try:
                expired = dt.datetime.fromisoformat(exp) <= dt.datetime.now(dt.timezone.utc)
            except ValueError:
                expired = True
        if expired or not self.token.get("access_token"):
            self.token = refresh(self.token)
            if self.on_token:
                self.on_token(self.token)
        return self.token["access_token"]

    def _headers(self) -> dict[str, str]:
        return {"Authorization": f"Bearer {self._access_token()}"}

    def _request(self, method: str, url: str, *, retry_auth: bool = True, headers: Optional[dict] = None,
                 timeout: float = 60, **kw) -> httpx.Response:
        try:
            with http_client(timeout) as c:
                r = c.request(method, url, headers={**self._headers(), **(headers or {})}, **kw)
        except httpx.HTTPError as exc:
            raise_for_network(exc)
        if r.status_code == 401 and retry_auth:
            self.token["expires_at"] = None  # force a refresh, then try once more
            return self._request(method, url, retry_auth=False, headers=headers, timeout=timeout, **kw)
        return r

    # ---- reads ----------------------------------------------------------
    def my_channel(self) -> dict[str, Any]:
        r = self._request("GET", f"{API}/channels", params={"part": "snippet,contentDetails,status", "mine": "true"})
        if r.status_code != 200:
            _error(r)
        items = r.json().get("items", [])
        if not items:
            raise PermanentError("This Google login has no YouTube channel. Create the channel first.")
        return items[0]

    def video_status(self, video_id: str) -> dict[str, Any]:
        r = self._request("GET", f"{API}/videos", params={"part": "status,processingDetails,snippet", "id": video_id})
        if r.status_code != 200:
            _error(r)
        items = r.json().get("items", [])
        if not items:
            raise PermanentError(f"Video {video_id} not found on YouTube (deleted or rejected?)")
        return items[0]

    # ---- upload -----------------------------------------------------------
    @staticmethod
    def build_body(*, title: str, description: str, tags: list[str], category_id: str, privacy: str,
                   publish_at: Optional[dt.datetime], made_for_kids: bool, synthetic: bool) -> dict[str, Any]:
        status: dict[str, Any] = {"privacyStatus": privacy, "selfDeclaredMadeForKids": made_for_kids}
        if publish_at is not None:
            # Scheduled publishing requires privacyStatus=private; YouTube flips it to public at publishAt.
            status["privacyStatus"] = "private"
            status["publishAt"] = publish_at.replace(tzinfo=dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        if synthetic:
            status["containsSyntheticMedia"] = True
        return {
            "snippet": {"title": title[:100], "description": description[:5000], "tags": tags,
                        "categoryId": category_id or "22"},
            "status": status,
        }

    def start_upload(self, path: Path, body: dict[str, Any]) -> str:
        size = os.path.getsize(path)
        r = self._request(
            "POST", f"{UPLOAD_API}/videos",
            params={"uploadType": "resumable", "part": "snippet,status"},
            headers={"Content-Type": "application/json; charset=UTF-8", "X-Upload-Content-Length": str(size),
                     "X-Upload-Content-Type": "video/mp4"},
            content=json.dumps(body),
        )
        if r.status_code != 200 or "location" not in r.headers:
            _error(r)
        return r.headers["location"]

    def _upload_offset(self, session: str, size: int) -> Optional[int] | dict:
        """Ask the session how much it already has. Returns next offset, or the final video resource."""
        r = self._request("PUT", session, headers={"Content-Range": f"bytes */{size}", "Content-Length": "0"})
        if r.status_code in (200, 201):
            return r.json()
        if r.status_code == 308:
            rng = r.headers.get("range")
            return int(rng.split("-")[1]) + 1 if rng else 0
        if r.status_code == 404:
            return None  # session expired -> start over
        _error(r)
        return None

    def upload(self, session: str, path: Path, progress: Optional[Callable[[float], None]] = None) -> dict[str, Any]:
        """Upload (or resume) the file into a resumable session. Returns the created video resource."""
        size = os.path.getsize(path)
        state = self._upload_offset(session, size)
        if isinstance(state, dict):
            return state
        if state is None:
            raise TransientError("Upload session expired", payload={"session_expired": True})
        offset = state
        with open(path, "rb") as f:
            while offset < size:
                f.seek(offset)
                chunk = f.read(CHUNK)
                end = offset + len(chunk) - 1
                r = self._request("PUT", session, timeout=600, content=chunk,
                                  headers={"Content-Length": str(len(chunk)), "Content-Range": f"bytes {offset}-{end}/{size}"})
                if r.status_code in (200, 201):
                    if progress:
                        progress(1.0)
                    return r.json()
                if r.status_code == 308:
                    rng = r.headers.get("range")
                    offset = int(rng.split("-")[1]) + 1 if rng else 0
                    if progress:
                        progress(offset / size)
                    continue
                _error(r)
        raise TransientError("Upload ended without a final response")

    def set_thumbnail(self, video_id: str, image: Path) -> None:
        mime = "image/png" if image.suffix.lower() == ".png" else "image/jpeg"
        r = self._request("POST", f"{UPLOAD_API}/thumbnails/set", params={"videoId": video_id},
                          headers={"Content-Type": mime}, content=image.read_bytes(), timeout=120)
        if r.status_code != 200:
            _error(r)
