import os
import subprocess
import tempfile
from pathlib import Path

_TMP = Path(tempfile.mkdtemp(prefix="autopost-test-"))
os.environ["DATA_DIR"] = str(_TMP / "data")
os.environ["DATABASE_URL"] = f"sqlite:///{_TMP / 'test.db'}"
os.environ["WORKER_ENABLED"] = "false"
os.environ["APP_SECRET_KEY"] = "test-secret"
os.environ["GOOGLE_CLIENT_ID"] = "gid"
os.environ["GOOGLE_CLIENT_SECRET"] = "gsecret"
os.environ["INSTAGRAM_APP_ID"] = "igid"
os.environ["INSTAGRAM_APP_SECRET"] = "igsecret"
os.environ["ANTHROPIC_API_KEY"] = ""
os.environ["ADMIN_PASSWORD"] = ""

import pytest  # noqa: E402

from app.db import Base, SessionLocal, engine, init_db  # noqa: E402
from app.services import library  # noqa: E402


def _make_video(path: Path, w: int, h: int, seconds: float, freq: int) -> Path:
    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error",
        "-f", "lavfi", "-i", f"testsrc2=size={w}x{h}:rate=30:duration={seconds}",
        "-f", "lavfi", "-i", f"sine=frequency={freq}:duration={seconds}",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-preset", "ultrafast", "-c:a", "aac", "-shortest", str(path),
    ], check=True)
    return path


@pytest.fixture(scope="session")
def sample_dir():
    d = _TMP / "samples"
    d.mkdir(exist_ok=True)
    return d


@pytest.fixture(scope="session")
def vertical_video(sample_dir):
    return _make_video(sample_dir / "b09_vasco_da_gama.mp4", 540, 960, 4, 440)


@pytest.fixture(scope="session")
def vertical_video_2(sample_dir):
    return _make_video(sample_dir / "kargil_1999.mp4", 540, 960, 5, 660)


@pytest.fixture(scope="session")
def landscape_video(sample_dir):
    return _make_video(sample_dir / "landscape_story.mp4", 960, 540, 4, 550)


@pytest.fixture()
def db():
    Base.metadata.drop_all(engine)
    init_db()
    library._seen_sizes.clear()
    s = SessionLocal()
    yield s
    s.close()
