"""AI metadata (Anthropic API, optional) with a template fallback when no API key is set.

One call per video produces YouTube fields, the Instagram caption, a thumbnail headline and an
image prompt. Those suggestions are stored on the Video and then copied into each Publication,
where they can be edited per destination.
"""
from __future__ import annotations

import base64
import re
import tempfile
from pathlib import Path
from typing import Any

from sqlalchemy.orm import Session

from ..config import config
from ..models import Account, Publication, Video
from . import media
from .activity import log
from .settings_store import account_setting, get_setting

YT_TITLE_MAX = 100
YT_DESC_MAX = 5000
YT_TAGS_TOTAL_MAX = 500
IG_CAPTION_MAX = 2200
IG_HASHTAGS_MAX = 30

METADATA_TOOL = {
    "name": "save_metadata",
    "description": "Save the publishing metadata for this video.",
    "input_schema": {
        "type": "object",
        "properties": {
            "topic_summary": {"type": "string", "description": "One sentence: what the video is about."},
            "youtube_title": {"type": "string", "description": "Engaging, accurate title, max 90 characters, no clickbait lies."},
            "youtube_description": {"type": "string", "description": "2-4 short SEO-friendly paragraphs. No hashtags here."},
            "youtube_tags": {"type": "array", "items": {"type": "string"}, "description": "8-15 search keywords/phrases."},
            "youtube_hashtags": {"type": "array", "items": {"type": "string"}, "description": "3-5 hashtags without #."},
            "youtube_category_id": {"type": "string", "description": "YouTube category id, e.g. 27 Education, 22 People & Blogs, 24 Entertainment, 28 Science & Technology."},
            "instagram_caption": {"type": "string", "description": "Short hook-first caption, 1-3 lines, may use an emoji. No hashtags here."},
            "instagram_hashtags": {"type": "array", "items": {"type": "string"}, "description": "5-12 hashtags without #."},
            "call_to_action": {"type": "string", "description": "Short call to action."},
            "thumbnail_text": {"type": "string", "description": "2-5 word headline for the thumbnail, punchy, readable."},
            "image_prompt": {"type": "string", "description": "Prompt for an image generator: a striking background image for the thumbnail, no text in the image."},
        },
        "required": ["youtube_title", "youtube_description", "youtube_tags", "youtube_hashtags", "instagram_caption",
                     "instagram_hashtags", "call_to_action", "thumbnail_text", "image_prompt"],
    },
}


class MetadataError(Exception):
    pass


def _clean_tag(t: str) -> str:
    return re.sub(r"[<>#,]", "", str(t)).strip()


def _clean_hashtag(t: str) -> str:
    return re.sub(r"[^\w]", "", str(t).lstrip("#"), flags=re.UNICODE)


def sanitize(s: dict[str, Any]) -> dict[str, Any]:
    out = dict(s)
    title = re.sub(r"[<>]", "", out.get("youtube_title", "")).strip()
    out["youtube_title"] = title[:YT_TITLE_MAX].rstrip()
    out["youtube_description"] = re.sub(r"[<>]", "", out.get("youtube_description", "")).strip()[:YT_DESC_MAX]
    tags, total = [], 0
    for t in out.get("youtube_tags", []) or []:
        t = _clean_tag(t)
        cost = len(t) + (2 if " " in t else 0) + (1 if tags else 0)
        if t and total + cost <= YT_TAGS_TOTAL_MAX and t.lower() not in {x.lower() for x in tags}:
            tags.append(t)
            total += cost
    out["youtube_tags"] = tags
    out["youtube_hashtags"] = [h for h in dict.fromkeys(_clean_hashtag(h) for h in out.get("youtube_hashtags", []) or []) if h][:15]
    out["instagram_hashtags"] = [h for h in dict.fromkeys(_clean_hashtag(h) for h in out.get("instagram_hashtags", []) or []) if h][:IG_HASHTAGS_MAX]
    out["instagram_caption"] = out.get("instagram_caption", "").strip()
    out["thumbnail_text"] = out.get("thumbnail_text", "").strip()[:60]
    out["youtube_category_id"] = str(out.get("youtube_category_id") or "").strip() if str(out.get("youtube_category_id") or "").isdigit() else ""
    return out


def template_suggestions(video: Video, ai: dict) -> dict[str, Any]:
    topic = (video.topic or Path(video.original_name).stem).strip()
    nice = topic[:1].upper() + topic[1:]
    words = [w for w in re.findall(r"[A-Za-z0-9]+", topic) if len(w) > 2]
    tags = list(dict.fromkeys([topic] + words))[:12]
    hashtags = [w.lower() for w in words][:6]
    return sanitize({
        "topic_summary": nice,
        "youtube_title": nice,
        "youtube_description": f"{nice}.\n\n{ai.get('default_cta', '')}".strip(),
        "youtube_tags": tags,
        "youtube_hashtags": hashtags[:3] + ["shorts"] if video.shorts_ok else hashtags[:3],
        "instagram_caption": nice,
        "instagram_hashtags": hashtags,
        "call_to_action": ai.get("default_cta", ""),
        "thumbnail_text": " ".join(nice.split()[:4]),
        "image_prompt": f"Dramatic cinematic illustration about {topic}, rich colours, no text",
        "source": "template",
    })


def _frame_blocks(video: Video) -> list[dict]:
    blocks = []
    with tempfile.TemporaryDirectory() as tmp:
        for f in media.sample_frames(Path(video.path), video.duration, Path(tmp), count=3, width=512):
            blocks.append({"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                                       "data": base64.b64encode(f.read_bytes()).decode()}})
    return blocks


def _prompt(video: Video, ai: dict) -> str:
    fmt = "YouTube Short / Instagram Reel (vertical)" if video.shorts_ok else "video"
    parts = [
        f"Write publishing metadata for a {fmt} of {video.duration:.0f} seconds.",
        f"Language: {ai.get('language', 'English')}. Tone: {ai.get('tone', '')}.",
        f"File name: {video.original_name}",
    ]
    if ai.get("channel_context"):
        parts.append(f"About the channel: {ai['channel_context']}")
    if video.topic:
        parts.append(f"Creator's description of the video: {video.topic}")
    if video.transcript:
        parts.append(f"Transcript:\n{video.transcript[:6000]}")
    parts.append("Frames from the video are attached when available. Stay factually accurate: do not invent claims "
                 "that the video does not support. Call the save_metadata tool with the result.")
    return "\n".join(parts)


def ai_suggestions(db: Session, video: Video) -> dict[str, Any]:
    ai = get_setting(db, "ai")
    if not ai.get("enabled") or not config.anthropic_api_key:
        return template_suggestions(video, ai)
    try:
        import anthropic
    except ImportError as exc:  # pragma: no cover
        raise MetadataError("anthropic package not installed") from exc

    content: list[dict] = []
    if ai.get("use_vision"):
        try:
            content.extend(_frame_blocks(video))
        except media.MediaError as exc:
            log(db, f"Vision frames unavailable for video #{video.id}: {exc}", level="warning", category="ai")
    content.append({"type": "text", "text": _prompt(video, ai)})

    client = anthropic.Anthropic(api_key=config.anthropic_api_key, max_retries=3, timeout=120)
    try:
        resp = client.messages.create(
            model=ai.get("model") or config.anthropic_model,
            max_tokens=2000,
            tools=[METADATA_TOOL],
            tool_choice={"type": "tool", "name": "save_metadata"},
            messages=[{"role": "user", "content": content}],
        )
    except Exception as exc:  # anthropic.APIError and network errors
        raise MetadataError(f"Anthropic API error: {exc}") from exc
    for block in resp.content:
        if getattr(block, "type", "") == "tool_use":
            data = sanitize(dict(block.input))
            data["source"] = "ai"
            return data
    raise MetadataError("Anthropic API returned no metadata")


def generate_for_video(db: Session, video: Video, force: bool = False) -> dict[str, Any]:
    if video.ai_suggestions and not force:
        return video.ai_suggestions
    try:
        s = ai_suggestions(db, video)
    except MetadataError as exc:
        log(db, f"AI metadata failed for video #{video.id}, using template: {exc}", level="warning", category="ai",
            video_id=video.id)
        s = template_suggestions(video, get_setting(db, "ai"))
    video.ai_suggestions = s
    log(db, f"Metadata generated for video #{video.id} ({s.get('source')})", category="ai", video_id=video.id)
    db.flush()
    return s


def apply_to_publication(db: Session, pub: Publication, s: dict[str, Any]) -> None:
    account: Account = pub.account
    video: Video = pub.video
    cta = s.get("call_to_action", "")
    pub.cta = cta
    pub.thumbnail_text = pub.thumbnail_text or s.get("thumbnail_text", "")
    if pub.platform == "youtube":
        yt = get_setting(db, "youtube")
        extra_tags = account_setting(db, account, "default_hashtags") or []
        hashtags = list(dict.fromkeys(s.get("youtube_hashtags", []) + [_clean_hashtag(h) for h in extra_tags]))
        if video.shorts_ok and "shorts" not in [h.lower() for h in hashtags]:
            hashtags.append("shorts")
        pub.title = s.get("youtube_title", "")
        desc = s.get("youtube_description", "")
        if cta:
            desc = f"{desc}\n\n{cta}"
        pub.description = desc[:YT_DESC_MAX]
        pub.tags = s.get("youtube_tags", [])
        pub.hashtags = hashtags[:15]
        pub.category_id = s.get("youtube_category_id") or account_setting(db, account, "category_id") or yt["category_id"]
        pub.visibility = account_setting(db, account, "default_visibility") or "public"
    else:
        extra = account_setting(db, account, "default_hashtags") or []
        pub.caption = s.get("instagram_caption", "")
        pub.hashtags = list(dict.fromkeys(s.get("instagram_hashtags", []) + [_clean_hashtag(h) for h in extra]))[:IG_HASHTAGS_MAX]
        pub.title = s.get("youtube_title", "")[:100]  # internal label only
    pub.metadata_source = s.get("source", "ai")
    db.flush()


def youtube_full_description(pub: Publication) -> str:
    tags = " ".join(f"#{h}" for h in pub.hashtags)
    text = pub.description.strip()
    if tags:
        text = f"{text}\n\n{tags}"
    return text[:YT_DESC_MAX]


def instagram_full_caption(pub: Publication) -> str:
    parts = [pub.caption.strip()]
    if pub.cta and pub.cta not in pub.caption:
        parts.append(pub.cta.strip())
    if pub.hashtags:
        parts.append(" ".join(f"#{h}" for h in pub.hashtags[:IG_HASHTAGS_MAX]))
    return "\n\n".join(p for p in parts if p)[:IG_CAPTION_MAX]
