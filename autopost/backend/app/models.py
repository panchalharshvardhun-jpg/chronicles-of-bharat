"""Database tables.

Account       one connected YouTube channel or Instagram account (any number of each)
Video         one file in the library (unique by SHA-256)
Publication   one video -> one account: its own metadata, thumbnail, schedule and status
ActivityLog   everything that happened (uploads, errors, retries, API status)
QuotaUsage    API units/posts used per provider key and day
Setting       runtime settings editable from the dashboard
OAuthState    short-lived CSRF state for OAuth flows
"""
from __future__ import annotations

import datetime as dt
from typing import Any, Optional

from sqlalchemy import JSON, Boolean, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .db import Base


def utcnow() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc).replace(tzinfo=None)


# Publication statuses
DRAFT = "draft"                          # metadata not generated / not yet queued
AWAITING_APPROVAL = "awaiting_approval"  # manual approval mode: waits for you
QUEUED = "queued"                        # approved, waiting for its time
UPLOADING = "uploading"
PROCESSING = "processing"                # uploaded, platform is processing
SCHEDULED = "scheduled"                  # YouTube: uploaded as private with publishAt in the future
PUBLISHED = "published"
SIMULATED = "simulated"                  # dry-run: everything except the real API calls
FAILED = "failed"
CANCELLED = "cancelled"

ACTIVE_STATUSES = {DRAFT, AWAITING_APPROVAL, QUEUED, UPLOADING, PROCESSING, SCHEDULED, PUBLISHED}
TERMINAL_STATUSES = {PUBLISHED, SIMULATED, FAILED, CANCELLED}


class Account(Base):
    __tablename__ = "accounts"
    __table_args__ = (UniqueConstraint("platform", "external_id", name="uq_account_platform_external"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    platform: Mapped[str] = mapped_column(String(20), index=True)          # youtube | instagram
    external_id: Mapped[str] = mapped_column(String(100))                 # YouTube channel id / IG user id
    name: Mapped[str] = mapped_column(String(200), default="")
    handle: Mapped[str] = mapped_column(String(200), default="")
    profile_image: Mapped[str] = mapped_column(Text, default="")
    account_type: Mapped[str] = mapped_column(String(50), default="")      # IG: BUSINESS / MEDIA_CREATOR
    auth_status: Mapped[str] = mapped_column(String(30), default="connected")  # connected|expired|error|disconnected
    auth_error: Mapped[str] = mapped_column(Text, default="")
    token_enc: Mapped[str] = mapped_column(Text, default="")               # encrypted JSON, never returned by the API
    token_expires_at: Mapped[Optional[dt.datetime]] = mapped_column(DateTime, nullable=True)
    paused: Mapped[bool] = mapped_column(Boolean, default=False)
    use_global_schedule: Mapped[bool] = mapped_column(Boolean, default=True)
    schedule: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)   # {"times": ["12:00","18:00"], "days": [0..6]}
    settings: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)   # account-specific overrides
    extra: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)      # e.g. uploads playlist id
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)

    publications: Mapped[list["Publication"]] = relationship(back_populates="account")


class Video(Base):
    __tablename__ = "videos"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    original_name: Mapped[str] = mapped_column(String(300))
    path: Mapped[str] = mapped_column(Text)
    sha256: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    size_bytes: Mapped[int] = mapped_column(Integer, default=0)
    duration: Mapped[float] = mapped_column(Float, default=0.0)
    width: Mapped[int] = mapped_column(Integer, default=0)
    height: Mapped[int] = mapped_column(Integer, default=0)
    fps: Mapped[float] = mapped_column(Float, default=0.0)
    video_codec: Mapped[str] = mapped_column(String(50), default="")
    audio_codec: Mapped[str] = mapped_column(String(50), default="")
    shorts_ok: Mapped[bool] = mapped_column(Boolean, default=False)
    reels_ok: Mapped[bool] = mapped_column(Boolean, default=False)
    suitability_notes: Mapped[list[str]] = mapped_column(JSON, default=list)
    preview_path: Mapped[str] = mapped_column(Text, default="")
    topic: Mapped[str] = mapped_column(Text, default="")                   # your own description (helps the AI)
    transcript: Mapped[str] = mapped_column(Text, default="")
    ai_suggestions: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)
    status: Mapped[str] = mapped_column(String(20), default="ready")       # ready | archived
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)

    publications: Mapped[list["Publication"]] = relationship(back_populates="video")


class Publication(Base):
    __tablename__ = "publications"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    video_id: Mapped[int] = mapped_column(ForeignKey("videos.id", ondelete="CASCADE"), index=True)
    account_id: Mapped[int] = mapped_column(ForeignKey("accounts.id", ondelete="CASCADE"), index=True)
    platform: Mapped[str] = mapped_column(String(20), index=True)
    status: Mapped[str] = mapped_column(String(30), default=DRAFT, index=True)
    scheduled_at: Mapped[Optional[dt.datetime]] = mapped_column(DateTime, nullable=True, index=True)  # UTC, naive
    auto_slot: Mapped[bool] = mapped_column(Boolean, default=True)

    # platform-specific metadata (editable)
    title: Mapped[str] = mapped_column(String(300), default="")
    description: Mapped[str] = mapped_column(Text, default="")
    tags: Mapped[list[str]] = mapped_column(JSON, default=list)
    hashtags: Mapped[list[str]] = mapped_column(JSON, default=list)
    category_id: Mapped[str] = mapped_column(String(10), default="")
    caption: Mapped[str] = mapped_column(Text, default="")
    cta: Mapped[str] = mapped_column(Text, default="")
    visibility: Mapped[str] = mapped_column(String(20), default="public")
    metadata_source: Mapped[str] = mapped_column(String(20), default="")   # ai | template | manual

    # thumbnail / cover
    thumbnail_mode: Mapped[str] = mapped_column(String(20), default="ai")  # ai | frame | manual | none
    thumbnail_path: Mapped[str] = mapped_column(Text, default="")
    thumbnail_text: Mapped[str] = mapped_column(String(200), default="")
    frame_time: Mapped[float] = mapped_column(Float, default=-1.0)         # seconds; <0 = auto
    thumbnail_status: Mapped[str] = mapped_column(String(30), default="")  # pending|uploaded|failed|skipped

    # publishing state
    approved: Mapped[bool] = mapped_column(Boolean, default=False)
    allow_duplicate: Mapped[bool] = mapped_column(Boolean, default=False)
    dry_run: Mapped[bool] = mapped_column(Boolean, default=False)
    remote_id: Mapped[str] = mapped_column(String(100), default="")       # YouTube video id / IG media id
    container_id: Mapped[str] = mapped_column(String(100), default="")    # IG container id
    upload_session: Mapped[str] = mapped_column(Text, default="")         # YouTube resumable session URI
    remote_url: Mapped[str] = mapped_column(Text, default="")
    progress: Mapped[float] = mapped_column(Float, default=0.0)           # 0..1 upload progress
    attempts: Mapped[int] = mapped_column(Integer, default=0)
    next_attempt_at: Mapped[Optional[dt.datetime]] = mapped_column(DateTime, nullable=True)
    lease_until: Mapped[Optional[dt.datetime]] = mapped_column(DateTime, nullable=True)
    last_error: Mapped[str] = mapped_column(Text, default="")
    published_at: Mapped[Optional[dt.datetime]] = mapped_column(DateTime, nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
    updated_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, onupdate=utcnow)

    video: Mapped[Video] = relationship(back_populates="publications")
    account: Mapped[Account] = relationship(back_populates="publications")


class ActivityLog(Base):
    __tablename__ = "activity_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    ts: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow, index=True)
    level: Mapped[str] = mapped_column(String(10), default="info")        # info | success | warning | error
    category: Mapped[str] = mapped_column(String(30), default="system")   # upload | auth | library | ai | quota ...
    account_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, index=True)
    publication_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True, index=True)
    video_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    message: Mapped[str] = mapped_column(Text)
    details: Mapped[dict[str, Any]] = mapped_column(JSON, default=dict)


class QuotaUsage(Base):
    __tablename__ = "quota_usage"
    __table_args__ = (UniqueConstraint("provider", "key", "day", name="uq_quota"),)

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    provider: Mapped[str] = mapped_column(String(20))   # youtube | instagram
    key: Mapped[str] = mapped_column(String(100))       # "project" for YouTube, account id for Instagram
    day: Mapped[str] = mapped_column(String(10))        # YYYY-MM-DD in the provider's reset timezone
    units: Mapped[int] = mapped_column(Integer, default=0)


class Setting(Base):
    __tablename__ = "settings"

    key: Mapped[str] = mapped_column(String(100), primary_key=True)
    value: Mapped[Any] = mapped_column(JSON)


class OAuthState(Base):
    __tablename__ = "oauth_states"

    state: Mapped[str] = mapped_column(String(100), primary_key=True)
    platform: Mapped[str] = mapped_column(String(20))
    reconnect_account_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    created_at: Mapped[dt.datetime] = mapped_column(DateTime, default=utcnow)
