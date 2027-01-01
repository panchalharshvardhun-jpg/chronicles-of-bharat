"""Static configuration, read once from environment variables (and an optional .env file).

Everything that you may want to change while the app runs (schedules, AI options,
approval mode, dry-run ...) lives in the database instead (see services/settings_store.py)
and is editable from the dashboard.
"""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parent.parent
PROJECT_DIR = BACKEND_DIR.parent


def _load_dotenv() -> None:
    """Minimal .env loader (KEY=VALUE lines). Real environment variables win."""
    for candidate in (PROJECT_DIR / ".env", BACKEND_DIR / ".env"):
        if not candidate.exists():
            continue
        for raw in candidate.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            key, value = key.strip(), value.strip().strip('"').strip("'")
            os.environ.setdefault(key, value)


_load_dotenv()


def _bool(name: str, default: bool) -> bool:
    value = os.environ.get(name)
    if value is None or value == "":
        return default
    return value.strip().lower() in {"1", "true", "yes", "on"}


def _int(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


@dataclass
class Config:
    # Where the dashboard is reachable. OAuth redirect URIs are derived from it.
    app_base_url: str = field(default_factory=lambda: os.environ.get("APP_BASE_URL", "http://localhost:8000").rstrip("/"))
    # Public https URL of this server (cloud). Needed for Instagram custom covers (cover_url).
    public_base_url: str = field(default_factory=lambda: os.environ.get("PUBLIC_BASE_URL", "").rstrip("/"))
    data_dir: Path = field(default_factory=lambda: Path(os.environ.get("DATA_DIR", str(PROJECT_DIR / "data"))).resolve())
    database_url: str = field(default_factory=lambda: os.environ.get("DATABASE_URL", ""))
    timezone: str = field(default_factory=lambda: os.environ.get("TIMEZONE", "Europe/Zurich"))

    secret_key: str = field(default_factory=lambda: os.environ.get("APP_SECRET_KEY", ""))
    admin_user: str = field(default_factory=lambda: os.environ.get("ADMIN_USER", "admin"))
    admin_password: str = field(default_factory=lambda: os.environ.get("ADMIN_PASSWORD", ""))

    google_client_id: str = field(default_factory=lambda: os.environ.get("GOOGLE_CLIENT_ID", ""))
    google_client_secret: str = field(default_factory=lambda: os.environ.get("GOOGLE_CLIENT_SECRET", ""))
    youtube_daily_quota: int = field(default_factory=lambda: _int("YOUTUBE_DAILY_QUOTA", 10000))
    youtube_upload_cost: int = field(default_factory=lambda: _int("YOUTUBE_UPLOAD_COST", 1600))

    instagram_app_id: str = field(default_factory=lambda: os.environ.get("INSTAGRAM_APP_ID", ""))
    instagram_app_secret: str = field(default_factory=lambda: os.environ.get("INSTAGRAM_APP_SECRET", ""))
    instagram_graph_version: str = field(default_factory=lambda: os.environ.get("INSTAGRAM_GRAPH_VERSION", "v23.0"))
    instagram_daily_publish_limit: int = field(default_factory=lambda: _int("INSTAGRAM_DAILY_PUBLISH_LIMIT", 50))

    anthropic_api_key: str = field(default_factory=lambda: os.environ.get("ANTHROPIC_API_KEY", ""))
    anthropic_model: str = field(default_factory=lambda: os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-5-6"))

    openai_api_key: str = field(default_factory=lambda: os.environ.get("OPENAI_API_KEY", ""))
    openai_image_model: str = field(default_factory=lambda: os.environ.get("OPENAI_IMAGE_MODEL", "gpt-image-1"))

    worker_enabled: bool = field(default_factory=lambda: _bool("WORKER_ENABLED", True))
    worker_interval_seconds: int = field(default_factory=lambda: _int("WORKER_INTERVAL_SECONDS", 30))

    def __post_init__(self) -> None:
        if not self.database_url:
            self.database_url = f"sqlite:///{self.data_dir / 'autopost.db'}"

    # ---- derived paths -------------------------------------------------
    @property
    def inbox_dir(self) -> Path:
        return self.data_dir / "inbox"

    @property
    def library_dir(self) -> Path:
        return self.data_dir / "library"

    @property
    def images_dir(self) -> Path:
        return self.data_dir / "images"

    @property
    def previews_dir(self) -> Path:
        return self.data_dir / "previews"

    def ensure_dirs(self) -> None:
        for d in (self.data_dir, self.inbox_dir, self.library_dir, self.images_dir, self.previews_dir):
            d.mkdir(parents=True, exist_ok=True)

    @property
    def google_redirect_uri(self) -> str:
        return f"{self.app_base_url}/api/oauth/google/callback"

    @property
    def instagram_redirect_uri(self) -> str:
        return f"{self.app_base_url}/api/oauth/instagram/callback"


config = Config()
