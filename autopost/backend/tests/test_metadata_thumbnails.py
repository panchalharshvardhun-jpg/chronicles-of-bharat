import io
import types
from pathlib import Path

from PIL import Image

from app.config import config
from app.models import Account
from app.services import library, metadata, publisher, thumbnails
from app.services.settings_store import set_setting


def _pub(db, video, platform="youtube"):
    from sqlalchemy import select
    a = db.scalar(select(Account).where(Account.platform == platform))
    if a is None:
        a = Account(platform=platform, external_id=f"X{platform}", name=platform, auth_status="connected")
        db.add(a)
        db.flush()
    return library.assign(db, video, [a.id])[0]


def test_template_metadata_without_api_key(db, vertical_video):
    v = library.ingest_file(db, vertical_video)
    s = metadata.generate_for_video(db, v)
    assert s["source"] == "template" and "Vasco" in s["youtube_title"]
    assert "shorts" in s["youtube_hashtags"]


def test_sanitize_enforces_platform_limits():
    s = metadata.sanitize({
        "youtube_title": "<b>" + "x" * 150, "youtube_description": "d", "youtube_tags": ["a" * 60] * 20 + ["dup", "DUP"],
        "youtube_hashtags": ["#one", "two words"], "instagram_caption": "c",
        "instagram_hashtags": [f"tag{i}" for i in range(40)], "thumbnail_text": "t", "youtube_category_id": "27",
    })
    assert len(s["youtube_title"]) == 100 and "<" not in s["youtube_title"]
    assert sum(len(t) for t in s["youtube_tags"]) <= 500
    assert s["youtube_hashtags"] == ["one", "twowords"]
    assert len(s["instagram_hashtags"]) == 30


def test_ai_metadata_uses_anthropic_tool_call(db, vertical_video, monkeypatch):
    captured = {}

    class FakeMessages:
        def create(self, **kw):
            captured.update(kw)
            block = types.SimpleNamespace(type="tool_use", input={
                "youtube_title": "Vasco da Gama Reaches Calicut (1498)", "youtube_description": "In 1498...",
                "youtube_tags": ["vasco da gama", "calicut"], "youtube_hashtags": ["history", "india"],
                "youtube_category_id": "27", "instagram_caption": "The voyage that changed trade.",
                "instagram_hashtags": ["history"], "call_to_action": "Follow for more.",
                "thumbnail_text": "The Sea Route", "image_prompt": "ships at Calicut"})
            return types.SimpleNamespace(content=[block])

    class FakeClient:
        def __init__(self, **kw):
            self.messages = FakeMessages()

    import anthropic
    monkeypatch.setattr(anthropic, "Anthropic", FakeClient)
    monkeypatch.setattr(config, "anthropic_api_key", "sk-test")
    v = library.ingest_file(db, vertical_video)
    s = metadata.generate_for_video(db, v)
    assert s["source"] == "ai" and s["youtube_title"].startswith("Vasco")
    images = [c for c in captured["messages"][0]["content"] if c["type"] == "image"]
    assert len(images) == 3                                   # vision frames were sent
    assert captured["tool_choice"]["name"] == "save_metadata"


def test_separate_metadata_per_platform(db, vertical_video):
    v = library.ingest_file(db, vertical_video)
    yt = _pub(db, v, "youtube")
    ig = _pub(db, v, "instagram")
    for p in (yt, ig):
        publisher.prepare(db, p)
    assert yt.title and yt.tags and yt.category_id == "27" and "#shorts" in metadata.youtube_full_description(yt)
    assert ig.caption and "#" in metadata.instagram_full_caption(ig) and not ig.tags


def test_ai_thumbnail_sizes_and_limits(db, vertical_video, landscape_video):
    v = library.ingest_file(db, vertical_video)
    l = library.ingest_file(db, landscape_video)
    short_pub, long_pub, ig_pub = _pub(db, v), _pub(db, l), _pub(db, l, "instagram")
    for p in (short_pub, long_pub, ig_pub):
        p.thumbnail_text = "The Sea Route to India"
        thumbnails.build(db, p)
    sizes = [Image.open(p.thumbnail_path).size for p in (short_pub, long_pub, ig_pub)]
    assert sizes == [(1080, 1920), (1280, 720), (1080, 1920)]
    assert all(Path(p.thumbnail_path).stat().st_size <= 2 * 1024 * 1024 for p in (short_pub, long_pub, ig_pub))


def test_frame_and_manual_modes(db, vertical_video):
    v = library.ingest_file(db, vertical_video)
    p = _pub(db, v)
    p.thumbnail_mode, p.frame_time = "frame", 2.0
    thumbnails.build(db, p)
    assert Path(p.thumbnail_path).exists()
    buf = io.BytesIO()
    Image.new("RGB", (800, 800), (200, 30, 30)).save(buf, "PNG")
    p.thumbnail_path = thumbnails.store_upload(p, buf.getvalue(), "mine.png")
    p.thumbnail_mode = "manual"
    thumbnails.build(db, p)
    assert Image.open(p.thumbnail_path).size == (1080, 1920)


def test_openai_failure_falls_back_to_frame(db, vertical_video, monkeypatch):
    set_setting(db, "thumbnails", {"provider": "openai"})
    monkeypatch.setattr(config, "openai_api_key", "")
    v = library.ingest_file(db, vertical_video)
    p = _pub(db, v)
    thumbnails.build(db, p)
    assert Path(p.thumbnail_path).exists()
