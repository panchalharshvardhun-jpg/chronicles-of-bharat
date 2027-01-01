"""Runtime settings stored in the database, with safe defaults.

Safe by default: dry-run ON and manual approval ON until you switch them off in
Automation Settings, so nothing is published by accident on first start.
"""
from __future__ import annotations

import copy
from typing import Any

from sqlalchemy.orm import Session

from ..config import config
from ..models import Setting

DEFAULTS: dict[str, Any] = {
    "global_schedule": {"times": ["12:00", "18:00"], "days": [0, 1, 2, 3, 4, 5, 6]},
    "timezone": config.timezone,
    "approval_required": True,
    "dry_run": True,
    "ai": {
        "enabled": True,
        "model": config.anthropic_model,
        "use_vision": True,
        "language": "English",
        "tone": "curious, punchy, factual",
        "channel_context": "",
        "default_cta": "Follow for more stories like this.",
        "auto_generate_on_import": False,
    },
    "thumbnails": {
        "default_mode": "ai",          # ai | frame | manual | none
        "provider": "template",        # template (built-in, no API) | openai
        "upload_shorts_thumbnail": True,
        "accent_color": "#FFC531",
    },
    "youtube": {
        "default_visibility": "public",
        "category_id": "27",           # Education
        "upload_lead_hours": 6,        # upload this long before publish time, published via publishAt
        "made_for_kids": False,
        "contains_synthetic_media": False,
        "default_hashtags": [],
    },
    "instagram": {
        "share_to_feed": True,
        "default_hashtags": [],
        "prepare_minutes": 20,         # create the media container this long before publish time
    },
    "library": {
        "auto_assign_accounts": [],    # account ids new videos are assigned to automatically
        "max_retries": 5,
    },
}


def _merge(base: Any, override: Any) -> Any:
    if isinstance(base, dict) and isinstance(override, dict):
        out = copy.deepcopy(base)
        for k, v in override.items():
            out[k] = _merge(base.get(k), v) if k in base else v
        return out
    return copy.deepcopy(override) if override is not None else copy.deepcopy(base)


def get_setting(db: Session, key: str) -> Any:
    row = db.get(Setting, key)
    default = DEFAULTS.get(key)
    if row is None:
        return copy.deepcopy(default)
    return _merge(default, row.value) if isinstance(default, dict) else row.value


def all_settings(db: Session) -> dict[str, Any]:
    return {k: get_setting(db, k) for k in DEFAULTS}


def set_setting(db: Session, key: str, value: Any) -> Any:
    if key not in DEFAULTS:
        raise KeyError(key)
    current = get_setting(db, key)
    new_value = _merge(current, value) if isinstance(current, dict) and isinstance(value, dict) else value
    row = db.get(Setting, key)
    if row is None:
        db.add(Setting(key=key, value=new_value))
    else:
        row.value = new_value
    db.flush()
    return new_value


def account_setting(db: Session, account, key: str) -> Any:
    """Account override if present, else the platform-level default."""
    if key in (account.settings or {}):
        return account.settings[key]
    platform_defaults = get_setting(db, account.platform) or {}
    if key in platform_defaults:
        return platform_defaults[key]
    return get_setting(db, key) if key in DEFAULTS else None
