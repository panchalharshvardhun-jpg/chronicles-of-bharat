"""Encryption for OAuth tokens at rest, and optional password protection for the dashboard."""
from __future__ import annotations

import base64
import hashlib
import json
import os
import secrets
from typing import Any

from cryptography.fernet import Fernet, InvalidToken
from fastapi import HTTPException, Request, status
from fastapi.security import HTTPBasic

from .config import config

_fernet: Fernet | None = None


def _load_key() -> bytes:
    if config.secret_key:
        # Any string works: derive a 32-byte Fernet key from it.
        digest = hashlib.sha256(config.secret_key.encode()).digest()
        return base64.urlsafe_b64encode(digest)
    key_file = config.data_dir / "secret.key"
    config.data_dir.mkdir(parents=True, exist_ok=True)
    if key_file.exists():
        return key_file.read_bytes().strip()
    key = Fernet.generate_key()
    key_file.write_bytes(key)
    os.chmod(key_file, 0o600)
    return key


def fernet() -> Fernet:
    global _fernet
    if _fernet is None:
        _fernet = Fernet(_load_key())
    return _fernet


def encrypt_json(data: dict[str, Any]) -> str:
    return fernet().encrypt(json.dumps(data).encode()).decode()


def decrypt_json(token: str) -> dict[str, Any]:
    if not token:
        return {}
    try:
        return json.loads(fernet().decrypt(token.encode()))
    except InvalidToken as exc:  # key changed -> credentials unusable, must reconnect
        raise ValueError("Stored credentials cannot be decrypted (APP_SECRET_KEY changed?). Reconnect the account.") from exc


_basic = HTTPBasic(auto_error=False)


async def require_admin(request: Request) -> None:
    """HTTP Basic auth when ADMIN_PASSWORD is set (always set it on a cloud server)."""
    if not config.admin_password:
        return
    creds = await _basic(request)
    ok = (
        creds is not None
        and secrets.compare_digest(creds.username, config.admin_user)
        and secrets.compare_digest(creds.password, config.admin_password)
    )
    if not ok:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Basic"},
        )
