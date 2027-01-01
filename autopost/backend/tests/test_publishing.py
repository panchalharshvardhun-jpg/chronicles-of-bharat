"""End-to-end publishing against fake YouTube/Instagram servers."""
import datetime as dt

import pytest

from app.models import Account, utcnow
from app.platforms import youtube as yt
from app.services import accounts as acc_svc
from app.services import library, publisher, quota
from app.services.settings_store import set_setting
from tests.fakes import FakeInstagram, FakeYouTube, install


@pytest.fixture()
def live(db):
    """Dry-run and approval off, as after you have finished testing."""
    set_setting(db, "dry_run", False)
    set_setting(db, "approval_required", False)
    db.commit()
    return db


def _yt_account(db, fake):
    tok = {"access_token": "at", "refresh_token": "rt", "expires_at": (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=1)).isoformat()}
    return acc_svc.upsert_youtube(db, tok)


def _ig_account(db, fake):
    tok = {"access_token": "long-1", "user_id": fake.user_id,
           "expires_at": (dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=50)).isoformat(),
           "issued_at": dt.datetime.now(dt.timezone.utc).isoformat()}
    return acc_svc.upsert_instagram(db, tok)


def _run(db, pub, max_steps=10):
    for _ in range(max_steps):
        if pub.status in ("published", "scheduled", "failed", "simulated", "awaiting_approval"):
            break
        pub.next_attempt_at = None
        publisher.step(db, pub)
    return pub


def test_youtube_scheduled_upload_with_thumbnail(live, monkeypatch, vertical_video):
    db = live
    fake = FakeYouTube()
    install(monkeypatch, fake)
    account = _yt_account(db, fake)
    assert account.external_id == "UC_chan_1" and account.name == "Chronicles of Bharat"
    v = library.ingest_file(db, vertical_video)
    pub = library.assign(db, v, [account.id], scheduled_at=utcnow() + dt.timedelta(hours=3))[0]
    _run(db, pub)
    assert pub.status == "scheduled", pub.last_error
    session = next(iter(fake.sessions.values()))
    assert session["body"]["status"]["privacyStatus"] == "private" and "publishAt" in session["body"]["status"]
    assert session["body"]["snippet"]["title"] == pub.title
    assert fake.thumbnails[pub.remote_id] > 0 and pub.thumbnail_status == "uploaded"
    assert pub.remote_url == f"https://youtube.com/shorts/{pub.remote_id}"
    assert quota.youtube_used(db) >= 1600 + 50
    # publish time passes -> YouTube made it public
    fake.videos[pub.remote_id]["public"] = True
    pub.scheduled_at = utcnow() - dt.timedelta(minutes=1)
    publisher.step(db, pub)
    assert pub.status == "published"


def test_thumbnail_is_never_sent_before_processing(live, monkeypatch, vertical_video):
    db = live
    fake = FakeYouTube()
    fake.processing_polls_needed = 3
    install(monkeypatch, fake)
    account = _yt_account(db, fake)
    pub = library.assign(db, library.ingest_file(db, vertical_video), [account.id], scheduled_at=utcnow())[0]
    publisher.step(db, pub)        # prepare
    publisher.step(db, pub)        # upload
    assert pub.status == "processing" and not fake.thumbnails
    publisher.step(db, pub)        # still processing
    assert not fake.thumbnails
    _run(db, pub)
    assert pub.status == "published" and fake.thumbnails


def test_wrong_channel_is_never_uploaded(live, monkeypatch, vertical_video):
    db = live
    fake = FakeYouTube()
    install(monkeypatch, fake)
    account = _yt_account(db, fake)
    fake.channel_id = "UC_someone_else"      # token now points at another channel
    pub = library.assign(db, library.ingest_file(db, vertical_video), [account.id], scheduled_at=utcnow())[0]
    _run(db, pub)
    assert pub.status == "failed" and "Destination check failed" in pub.last_error
    assert not fake.sessions


def test_transient_error_resumes_same_upload_session(live, monkeypatch, vertical_video):
    db = live
    monkeypatch.setattr(yt, "CHUNK", 32 * 1024)
    fake = FakeYouTube()
    fake.fail_next = [503]
    install(monkeypatch, fake)
    account = _yt_account(db, fake)
    pub = library.assign(db, library.ingest_file(db, vertical_video), [account.id], scheduled_at=utcnow())[0]
    publisher.step(db, pub)                     # prepare
    publisher.step(db, pub)                     # upload -> 503
    assert pub.status == "queued" and pub.attempts == 1 and pub.upload_session and pub.next_attempt_at
    _run(db, pub)
    assert pub.status == "published" and len(fake.sessions) == 1 and len(fake.videos) == 1


def test_restart_mid_upload_does_not_duplicate(live, monkeypatch, vertical_video):
    db = live
    fake = FakeYouTube()
    install(monkeypatch, fake)
    account = _yt_account(db, fake)
    pub = library.assign(db, library.ingest_file(db, vertical_video), [account.id], scheduled_at=utcnow())[0]
    publisher.step(db, pub)
    client = acc_svc.youtube_client(db, account)
    # simulate: session created and the whole file sent, then the process died before saving the result
    pub.upload_session = client.start_upload(__import__("pathlib").Path(v_path := pub.video.path), {"snippet": {}, "status": {}})
    client.upload(pub.upload_session, __import__("pathlib").Path(v_path))
    pub.status = "uploading"
    db.commit()
    publisher.recover_after_restart(db)
    assert pub.status == "queued"
    _run(db, pub)
    assert pub.status == "published" and len(fake.videos) == 1


def test_quota_exhausted_postpones(live, monkeypatch, vertical_video):
    db = live
    fake = FakeYouTube()
    install(monkeypatch, fake)
    account = _yt_account(db, fake)
    quota._row(db, "youtube", "project").units = 9000
    pub = library.assign(db, library.ingest_file(db, vertical_video), [account.id], scheduled_at=utcnow())[0]
    publisher.step(db, pub)
    publisher.step(db, pub)
    assert pub.status == "queued" and pub.next_attempt_at > utcnow() + dt.timedelta(minutes=5) and not fake.sessions


def test_thumbnail_rejection_does_not_fail_video(live, monkeypatch, vertical_video):
    db = live
    fake = FakeYouTube()
    fake.thumbnail_status = 403
    install(monkeypatch, fake)
    account = _yt_account(db, fake)
    pub = library.assign(db, library.ingest_file(db, vertical_video), [account.id], scheduled_at=utcnow())[0]
    _run(db, pub)
    assert pub.status == "published" and pub.thumbnail_status == "failed"


def test_revoked_token_marks_account(live, monkeypatch, vertical_video):
    db = live
    fake = FakeYouTube()
    install(monkeypatch, fake)
    account = _yt_account(db, fake)
    tok = acc_svc.load_token(account)
    tok["expires_at"] = None
    acc_svc.save_token(account, tok)
    fake.token_error = "invalid_grant"
    pub = library.assign(db, library.ingest_file(db, vertical_video), [account.id], scheduled_at=utcnow())[0]
    publisher.step(db, pub)
    publisher.step(db, pub)
    assert account.auth_status == "expired" and pub.status == "queued"
    publisher.step(db, pub)                   # account not connected -> waits, no failure
    assert pub.status == "queued"


def test_dry_run_and_approval_are_default(db, monkeypatch, vertical_video):
    fake = FakeYouTube()
    install(monkeypatch, fake)
    account = _yt_account(db, fake)
    pub = library.assign(db, library.ingest_file(db, vertical_video), [account.id], scheduled_at=utcnow())[0]
    publisher.step(db, pub)
    assert pub.status == "awaiting_approval"
    publisher.step(db, pub)
    assert pub.status == "awaiting_approval"           # nothing happens without approval
    publisher.approve(db, pub)
    publisher.step(db, pub)
    assert pub.status == "simulated" and not fake.sessions   # dry-run: no upload


def test_paused_account_waits(live, monkeypatch, vertical_video):
    db = live
    fake = FakeYouTube()
    install(monkeypatch, fake)
    account = _yt_account(db, fake)
    account.paused = True
    pub = library.assign(db, library.ingest_file(db, vertical_video), [account.id], scheduled_at=utcnow())[0]
    publisher.step(db, pub)
    publisher.step(db, pub)
    assert pub.status == "queued" and not fake.sessions


def test_instagram_reel_waits_for_processing_and_time(live, monkeypatch, vertical_video):
    db = live
    fake = FakeInstagram()
    install(monkeypatch, fake)
    account = _ig_account(db, fake)
    assert account.handle == "chronicles.of.bharat" and account.account_type == "MEDIA_CREATOR"
    when = utcnow() + dt.timedelta(minutes=10)
    pub = library.assign(db, library.ingest_file(db, vertical_video), [account.id], scheduled_at=when)[0]
    publisher.step(db, pub)                     # prepare
    publisher.step(db, pub)                     # container + upload (within 20 min prep window)
    assert pub.status == "processing" and pub.container_id
    form = fake.containers[pub.container_id]["form"]
    assert form["media_type"] == "REELS" and form["upload_type"] == "resumable" and "#" in form["caption"]
    publisher.step(db, pub)                     # IN_PROGRESS
    publisher.step(db, pub)                     # FINISHED but before publish time
    assert pub.status == "processing" and not fake.published
    pub.scheduled_at = utcnow() - dt.timedelta(seconds=1)
    publisher.step(db, pub)
    assert pub.status == "published" and pub.remote_url.startswith("https://www.instagram.com/reel/")
    assert quota.instagram_used(db, account.id) == 1


def test_instagram_cover_url_needs_public_base(live, monkeypatch, vertical_video):
    from app.config import config
    db = live
    fake = FakeInstagram()
    install(monkeypatch, fake)
    monkeypatch.setattr(config, "public_base_url", "https://autopost.example.com")
    account = _ig_account(db, fake)
    pub = library.assign(db, library.ingest_file(db, vertical_video), [account.id], scheduled_at=utcnow())[0]
    _run(db, pub)
    assert pub.status == "published"
    form = fake.containers[pub.container_id]["form"]
    assert form["cover_url"].startswith("https://autopost.example.com/media/images/pub")


def test_instagram_publish_limit_postpones(live, monkeypatch, vertical_video):
    db = live
    fake = FakeInstagram()
    fake.quota_usage = 50
    install(monkeypatch, fake)
    account = _ig_account(db, fake)
    pub = library.assign(db, library.ingest_file(db, vertical_video), [account.id], scheduled_at=utcnow())[0]
    for _ in range(4):
        pub.next_attempt_at = None
        publisher.step(db, pub)
    assert pub.status == "processing" and not fake.published and pub.next_attempt_at


def test_personal_instagram_account_rejected(db, monkeypatch):
    fake = FakeInstagram()
    orig = fake.handler

    def personal(request):
        r = orig(request)
        if request.url.path.endswith("/me"):
            import httpx
            return httpx.Response(200, json={"user_id": "1", "username": "me", "account_type": "PERSONAL"})
        return r
    fake.handler = personal
    install(monkeypatch, fake)
    from app.platforms.base import PlatformError
    with pytest.raises(PlatformError, match="personal account"):
        _ig_account(db, fake)


def test_duplicate_blocked_at_publish_time(live, monkeypatch, vertical_video):
    db = live
    fake = FakeYouTube()
    install(monkeypatch, fake)
    account = _yt_account(db, fake)
    v = library.ingest_file(db, vertical_video)
    first = library.assign(db, v, [account.id], scheduled_at=utcnow())[0]
    _run(db, first)
    second = library.assign(db, v, [account.id], scheduled_at=utcnow(), allow_duplicate=True)[0]
    second.allow_duplicate = False        # authorisation withdrawn
    _run(db, second)
    assert second.status == "failed" and "Duplicate blocked" in second.last_error and len(fake.videos) == 1
