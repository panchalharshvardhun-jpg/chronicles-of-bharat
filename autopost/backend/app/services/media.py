"""ffprobe/ffmpeg helpers: hashing, probing, previews, frame grabs, Shorts/Reels suitability."""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
from dataclasses import dataclass, field
from pathlib import Path


class MediaError(Exception):
    pass


def sha256_file(path: Path, chunk: int = 4 * 1024 * 1024) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while block := f.read(chunk):
            h.update(block)
    return h.hexdigest()


def _need(tool: str) -> str:
    exe = shutil.which(tool)
    if not exe:
        raise MediaError(f"{tool} not found. Install ffmpeg (macOS: brew install ffmpeg).")
    return exe


@dataclass
class ProbeResult:
    duration: float = 0.0
    width: int = 0
    height: int = 0
    fps: float = 0.0
    video_codec: str = ""
    audio_codec: str = ""
    rotation: int = 0

    @property
    def display_size(self) -> tuple[int, int]:
        if abs(self.rotation) in (90, 270):
            return self.height, self.width
        return self.width, self.height


def probe(path: Path) -> ProbeResult:
    cmd = [_need("ffprobe"), "-v", "error", "-print_format", "json", "-show_format", "-show_streams", str(path)]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if proc.returncode != 0:
        raise MediaError(f"ffprobe failed: {proc.stderr.strip()[:300]}")
    data = json.loads(proc.stdout or "{}")
    res = ProbeResult()
    res.duration = float(data.get("format", {}).get("duration") or 0)
    for s in data.get("streams", []):
        if s.get("codec_type") == "video" and not res.video_codec:
            res.video_codec = s.get("codec_name", "")
            res.width, res.height = int(s.get("width") or 0), int(s.get("height") or 0)
            num, _, den = (s.get("avg_frame_rate") or "0/1").partition("/")
            try:
                res.fps = round(float(num) / float(den or 1), 3)
            except (ValueError, ZeroDivisionError):
                res.fps = 0.0
            rot = s.get("tags", {}).get("rotate")
            for sd in s.get("side_data_list", []) or []:
                if "rotation" in sd:
                    rot = sd["rotation"]
            try:
                res.rotation = int(float(rot or 0))
            except ValueError:
                res.rotation = 0
        elif s.get("codec_type") == "audio" and not res.audio_codec:
            res.audio_codec = s.get("codec_name", "")
    if not res.video_codec:
        raise MediaError("No video stream found")
    return res


@dataclass
class Suitability:
    shorts_ok: bool
    reels_ok: bool
    notes: list[str] = field(default_factory=list)


# YouTube Shorts: vertical or square, up to 3 minutes.
SHORTS_MAX_SECONDS = 180
# Instagram Reels via API: 3 s to 15 min; 9:16 recommended; H.264 + AAC; <= 300 MB recommended.
REELS_MIN_SECONDS, REELS_MAX_SECONDS = 3, 15 * 60
REELS_MAX_BYTES = 300 * 1024 * 1024


def assess(p: ProbeResult, size_bytes: int) -> Suitability:
    w, h = p.display_size
    notes: list[str] = []
    vertical_or_square = h >= w > 0
    ratio = (w / h) if h else 0
    shorts_ok = vertical_or_square and 0 < p.duration <= SHORTS_MAX_SECONDS
    if not vertical_or_square:
        notes.append("Landscape video: will upload to YouTube as a regular video, not a Short.")
    if p.duration > SHORTS_MAX_SECONDS:
        notes.append(f"Longer than {SHORTS_MAX_SECONDS}s: not a YouTube Short.")
    reels_ok = REELS_MIN_SECONDS <= p.duration <= REELS_MAX_SECONDS and vertical_or_square
    if p.duration < REELS_MIN_SECONDS:
        notes.append("Shorter than 3s: Instagram rejects Reels this short.")
    if p.duration > REELS_MAX_SECONDS:
        notes.append("Longer than 15 min: too long for an Instagram Reel.")
    if vertical_or_square and abs(ratio - 9 / 16) > 0.02:
        notes.append("Not exactly 9:16: Instagram may crop or letterbox it.")
    if p.video_codec not in ("h264", "hevc"):
        notes.append(f"Video codec {p.video_codec}: H.264 is the safest for both platforms.")
    if p.audio_codec and p.audio_codec != "aac":
        notes.append(f"Audio codec {p.audio_codec}: Instagram expects AAC.")
    if not p.audio_codec:
        notes.append("No audio track.")
    if size_bytes > REELS_MAX_BYTES:
        notes.append("Larger than 300 MB: Instagram may reject it.")
    return Suitability(shorts_ok=shorts_ok, reels_ok=reels_ok, notes=notes)


def grab_frame(video: Path, out: Path, at_seconds: float, width: int | None = None) -> Path:
    out.parent.mkdir(parents=True, exist_ok=True)
    vf = ["-vf", f"scale={width}:-2"] if width else []
    cmd = [_need("ffmpeg"), "-y", "-loglevel", "error", "-ss", f"{max(0.0, at_seconds):.3f}", "-i", str(video),
           "-frames:v", "1", *vf, "-q:v", "2", str(out)]
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=120)
    if proc.returncode != 0 or not out.exists():
        raise MediaError(f"ffmpeg frame grab failed: {proc.stderr.strip()[:300]}")
    return out


def sample_frames(video: Path, duration: float, out_dir: Path, count: int = 3, width: int = 512) -> list[Path]:
    """Evenly spaced frames (used for AI vision and to pick a thumbnail background)."""
    frames = []
    for i in range(count):
        t = duration * (i + 1) / (count + 1) if duration > 0 else 0
        frames.append(grab_frame(video, out_dir / f"sample_{i}.jpg", t, width))
    return frames
