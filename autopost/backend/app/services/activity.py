from __future__ import annotations

import logging
from typing import Any, Optional

from sqlalchemy.orm import Session

from ..models import ActivityLog

logger = logging.getLogger("autopost")

_SECRET_HINTS = ("token", "secret", "password", "authorization", "api_key", "code")


def _scrub(details: dict[str, Any]) -> dict[str, Any]:
    clean: dict[str, Any] = {}
    for k, v in (details or {}).items():
        if any(h in k.lower() for h in _SECRET_HINTS):
            clean[k] = "***"
        elif isinstance(v, dict):
            clean[k] = _scrub(v)
        elif isinstance(v, str) and len(v) > 2000:
            clean[k] = v[:2000] + "..."
        else:
            clean[k] = v
    return clean


def log(
    db: Session,
    message: str,
    *,
    level: str = "info",
    category: str = "system",
    account_id: Optional[int] = None,
    publication_id: Optional[int] = None,
    video_id: Optional[int] = None,
    details: Optional[dict[str, Any]] = None,
) -> None:
    db.add(
        ActivityLog(
            level=level,
            category=category,
            account_id=account_id,
            publication_id=publication_id,
            video_id=video_id,
            message=message,
            details=_scrub(details or {}),
        )
    )
    getattr(logger, {"success": "info"}.get(level, level), logger.info)(f"[{category}] {message}")
    db.flush()
