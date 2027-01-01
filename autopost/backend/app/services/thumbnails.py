"""Thumbnails (YouTube) and cover images (Instagram Reels).

Modes per publication:
  ai      generated image: background from the image provider (OpenAI Images) or, with the
          built-in "template" provider, the best frame of the video; plus a bold headline.
  frame   a frame from the video at `frame_time` seconds (auto when < 0), no text.
  manual  your own uploaded image.
  none    no custom thumbnail / cover.

Sizes: YouTube 1280x720 (16:9) for regular videos, 1080x1920 (9:16) for Shorts;
Instagram covers 1080x1920 with the headline kept inside the centre 4:5 area (profile grid crop)
and clear of the caption/UI zone at the bottom.
"""
from __future__ import annotations

import base64
import io
import tempfile
import time
from pathlib import Path

import httpx
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageStat
from sqlalchemy.orm import Session

from ..config import config
from ..models import Publication, Video
from . import media
from .activity import log
from .settings_store import get_setting

FONT_PATH = Path(__file__).resolve().parent.parent / "assets" / "fonts" / "Poppins-Bold.ttf"
YT_MAX_BYTES = 2 * 1024 * 1024


class ThumbnailError(Exception):
    pass


def target_size(pub: Publication) -> tuple[int, int]:
    if pub.platform == "instagram" or pub.video.shorts_ok:
        return 1080, 1920
    return 1280, 720


def cover_crop(img: Image.Image, size: tuple[int, int]) -> Image.Image:
    tw, th = size
    img = img.convert("RGB")
    scale = max(tw / img.width, th / img.height)
    resized = img.resize((max(tw, round(img.width * scale)), max(th, round(img.height * scale))), Image.LANCZOS)
    left, top = (resized.width - tw) // 2, (resized.height - th) // 2
    return resized.crop((left, top, left + tw, top + th))


def fit_background(img: Image.Image, size: tuple[int, int]) -> Image.Image:
    """Cover-crop, but when the aspect ratios differ a lot (landscape -> 9:16) use a blurred fill
    behind the whole image so the subject is not cropped away."""
    tw, th = size
    src_ratio, dst_ratio = img.width / img.height, tw / th
    if abs(src_ratio - dst_ratio) / dst_ratio < 0.35:
        return cover_crop(img, size)
    bg = cover_crop(img, size).filter(ImageFilter.GaussianBlur(40))
    scale = min(tw / img.width, th / img.height)
    fg = img.convert("RGB").resize((round(img.width * scale), round(img.height * scale)), Image.LANCZOS)
    bg.paste(fg, ((tw - fg.width) // 2, (th - fg.height) // 2))
    return bg


def _sharpness(img: Image.Image) -> float:
    edges = img.convert("L").filter(ImageFilter.FIND_EDGES)
    return ImageStat.Stat(edges).var[0]


def best_frame(video: Video) -> Image.Image:
    with tempfile.TemporaryDirectory() as tmp:
        frames = media.sample_frames(Path(video.path), video.duration, Path(tmp), count=5, width=1280)
        imgs = [Image.open(f).convert("RGB") for f in frames]
        for im in imgs:
            im.load()
    return max(imgs, key=_sharpness)


def frame_at(video: Video, seconds: float) -> Image.Image:
    t = seconds if seconds >= 0 else video.duration * 0.3
    t = min(max(0.0, t), max(0.0, video.duration - 0.1))
    with tempfile.TemporaryDirectory() as tmp:
        f = media.grab_frame(Path(video.path), Path(tmp) / "frame.jpg", t)
        img = Image.open(f).convert("RGB")
        img.load()
    return img


def _font(size: int) -> ImageFont.FreeTypeFont:
    try:
        return ImageFont.truetype(str(FONT_PATH), size)
    except OSError:
        return ImageFont.load_default(size)


def _wrap(draw: ImageDraw.ImageDraw, text: str, font, max_width: int) -> list[str]:
    words, lines, line = text.split(), [], ""
    for w in words:
        test = f"{line} {w}".strip()
        if draw.textlength(test, font=font) <= max_width or not line:
            line = test
        else:
            lines.append(line)
            line = w
    if line:
        lines.append(line)
    return lines


def _hex(color: str) -> tuple[int, int, int]:
    color = color.lstrip("#")
    try:
        return tuple(int(color[i:i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]
    except (ValueError, IndexError):
        return (255, 197, 49)


def overlay_headline(img: Image.Image, text: str, accent: str = "#FFC531") -> Image.Image:
    """Darken for contrast and draw a bold, outlined headline inside the safe area."""
    img = img.convert("RGB")
    w, h = img.size
    vertical = h > w
    shade = Image.new("L", (1, h))
    for y in range(h):
        # darker towards the text band
        rel = y / h
        centre = 0.42 if vertical else 0.62
        shade.putpixel((0, y), int(170 * max(0.0, 1 - abs(rel - centre) / 0.55)))
    shade = shade.resize((w, h))
    img = Image.composite(Image.new("RGB", (w, h), (0, 0, 0)), img, shade)
    text = (text or "").strip().upper()
    if not text:
        return img
    draw = ImageDraw.Draw(img)
    # safe area: vertical covers keep text in the centre 4:5 crop, above the bottom UI zone
    box_w = int(w * (0.80 if vertical else 0.86))
    box_top, box_bottom = (int(h * 0.27), int(h * 0.60)) if vertical else (int(h * 0.38), int(h * 0.90))
    size = int(h * (0.075 if vertical else 0.16))
    while size > 24:
        font = _font(size)
        lines = _wrap(draw, text, font, box_w)
        line_h = int(size * 1.12)
        if len(lines) <= 3 and line_h * len(lines) <= box_bottom - box_top and all(draw.textlength(l, font=font) <= box_w for l in lines):
            break
        size -= 4
    font = _font(size)
    lines = _wrap(draw, text, font, box_w)
    line_h = int(size * 1.12)
    total = line_h * len(lines)
    y = box_top + (box_bottom - box_top - total) // 2
    acc = _hex(accent)
    bar_w = int(w * 0.18)
    draw.rectangle([(w - bar_w) // 2, y - int(size * 0.45), (w + bar_w) // 2, y - int(size * 0.3)], fill=acc)
    stroke = max(3, size // 14)
    for i, line in enumerate(lines):
        lw = draw.textlength(line, font=font)
        fill = acc if i == len(lines) - 1 and len(lines) > 1 else (255, 255, 255)
        draw.text(((w - lw) / 2, y + i * line_h), line, font=font, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0))
    return img


def openai_background(prompt: str, vertical: bool) -> Image.Image:
    if not config.openai_api_key:
        raise ThumbnailError("OPENAI_API_KEY is not set")
    resp = httpx.post(
        "https://api.openai.com/v1/images/generations",
        headers={"Authorization": f"Bearer {config.openai_api_key}"},
        json={"model": config.openai_image_model, "prompt": prompt, "n": 1,
              "size": "1024x1536" if vertical else "1536x1024"},
        timeout=180,
    )
    if resp.status_code != 200:
        raise ThumbnailError(f"Image API error {resp.status_code}: {resp.text[:300]}")
    item = resp.json()["data"][0]
    if item.get("b64_json"):
        raw = base64.b64decode(item["b64_json"])
    else:
        raw = httpx.get(item["url"], timeout=120).content
    return Image.open(io.BytesIO(raw)).convert("RGB")


def save_jpeg(img: Image.Image, path: Path, max_bytes: int = YT_MAX_BYTES) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    quality = 92
    while True:
        buf = io.BytesIO()
        img.save(buf, "JPEG", quality=quality, optimize=True, progressive=True)
        if buf.tell() <= max_bytes or quality <= 50:
            path.write_bytes(buf.getvalue())
            return path
        quality -= 8


def _out_path(pub: Publication, kind: str) -> Path:
    return config.images_dir / f"pub{pub.id}_{pub.platform}_{kind}_{int(time.time())}.jpg"


def build(db: Session, pub: Publication) -> str:
    """Create the thumbnail/cover for a publication according to its mode. Returns the path or ''."""
    mode = pub.thumbnail_mode
    video = pub.video
    size = target_size(pub)
    settings = get_setting(db, "thumbnails")
    if mode == "none":
        pub.thumbnail_path, pub.thumbnail_status = "", "skipped"
        return ""
    if mode == "manual":
        if not pub.thumbnail_path or not Path(pub.thumbnail_path).exists():
            raise ThumbnailError("Manual thumbnail mode but no image uploaded")
        img = Image.open(pub.thumbnail_path)
        out = save_jpeg(fit_background(img, size), _out_path(pub, "manual"))
    elif mode == "frame":
        out = save_jpeg(fit_background(frame_at(video, pub.frame_time), size), _out_path(pub, "frame"))
    else:  # ai
        bg: Image.Image | None = None
        if settings.get("provider") == "openai":
            prompt = (video.ai_suggestions or {}).get("image_prompt") or f"Cinematic illustration about {video.topic}, no text"
            try:
                bg = openai_background(prompt, vertical=size[1] > size[0])
            except (ThumbnailError, httpx.HTTPError) as exc:
                log(db, f"Image generation failed for publication #{pub.id}, using a video frame: {exc}",
                    level="warning", category="thumbnail", publication_id=pub.id)
        if bg is None:
            bg = best_frame(video)
        text = pub.thumbnail_text or (video.ai_suggestions or {}).get("thumbnail_text", "")
        out = save_jpeg(overlay_headline(fit_background(bg, size), text, settings.get("accent_color", "#FFC531")),
                        _out_path(pub, "ai"))
    pub.thumbnail_path = str(out)
    pub.thumbnail_status = "pending"
    log(db, f"{'Cover' if pub.platform == 'instagram' else 'Thumbnail'} created for publication #{pub.id} ({mode})",
        category="thumbnail", publication_id=pub.id, account_id=pub.account_id)
    db.flush()
    return str(out)


def store_upload(pub: Publication, data: bytes, filename: str) -> str:
    try:
        img = Image.open(io.BytesIO(data))
        img.verify()
    except Exception as exc:
        raise ThumbnailError(f"Not a valid image: {exc}") from exc
    path = config.images_dir / f"pub{pub.id}_upload_{int(time.time())}{Path(filename).suffix.lower() or '.jpg'}"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return str(path)
