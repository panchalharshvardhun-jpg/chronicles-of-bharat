import datetime as dt
import shutil
from zoneinfo import ZoneInfo

import pytest

from app.config import config
from app.models import Account, Publication
from app.services import library, media
from app.services.scheduling import reflow_overdue, upcoming_slots
from app.services.settings_store import set_setting

ZRH = ZoneInfo("Europe/Zurich")


def _acc(db, platform="youtube", ext="UC1", name="Chan 1", **kw):
    a = Account(platform=platform, external_id=ext, name=name, auth_status="connected", **kw)
    db.add(a)
    db.flush()
    return a


def test_probe_and_suitability(vertical_video, landscape_video):
    v = media.probe(vertical_video)
    s = media.assess(v, vertical_video.stat().st_size)
    assert (v.width, v.height) == (540, 960) and 3.5 < v.duration < 4.5
    assert s.shorts_ok and s.reels_ok
    l = media.probe(landscape_video)
    sl = media.assess(l, landscape_video.stat().st_size)
    assert not sl.shorts_ok and not sl.reels_ok
    assert any("Landscape" in n for n in sl.notes)


def test_ingest_and_duplicate_detection(db, vertical_video):
    v = library.ingest_file(db, vertical_video)
    assert v.shorts_ok and v.preview_path and v.topic == "vasco da gama"
    with pytest.raises(library.DuplicateVideo):
        library.ingest_file(db, vertical_video)


def test_watch_folder_imports_after_size_is_stable(db, vertical_video_2):
    config.inbox_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy(vertical_video_2, config.inbox_dir / "new.mp4")
    assert library.scan_inbox(db) == []            # first sighting: maybe still copying
    imported = library.scan_inbox(db)              # size unchanged: import
    assert len(imported) == 1 and not (config.inbox_dir / "new.mp4").exists()
    shutil.copy(vertical_video_2, config.inbox_dir / "again.mp4")
    library.scan_inbox(db), library.scan_inbox(db)
    assert (config.inbox_dir / "duplicates" / "again.mp4").exists()


def test_default_two_slots_per_day_zurich(db):
    a = _acc(db)
    slots = upcoming_slots(db, a, 4, after=dt.datetime(2027, 3, 1, 6, 0))   # 07:00 Zurich
    local = [s.replace(tzinfo=dt.timezone.utc).astimezone(ZRH) for s in slots]
    assert [(l.day, l.hour) for l in local] == [(1, 12), (1, 18), (2, 12), (2, 18)]


def test_dst_is_respected(db):
    a = _acc(db)
    summer = upcoming_slots(db, a, 1, after=dt.datetime(2027, 7, 1, 5, 0))[0]
    assert summer == dt.datetime(2027, 7, 1, 10, 0)   # 12:00 CEST = 10:00 UTC


def test_accounts_have_independent_schedules(db, vertical_video, vertical_video_2):
    a = _acc(db)
    b = _acc(db, ext="UC2", name="Chan 2", use_global_schedule=False,
             schedule={"times": ["09:30"], "days": [5, 6]})
    v1 = library.ingest_file(db, vertical_video)
    v2 = library.ingest_file(db, vertical_video_2)
    p1 = library.assign(db, v1, [a.id, b.id])
    p2 = library.assign(db, v2, [a.id, b.id])
    a_times = sorted([p1[0].scheduled_at, p2[0].scheduled_at])
    assert a_times[0] != a_times[1]                 # never two posts in one slot
    for p in (p1[1], p2[1]):
        local = p.scheduled_at.replace(tzinfo=dt.timezone.utc).astimezone(ZRH)
        assert local.weekday() in (5, 6) and (local.hour, local.minute) == (9, 30)


def test_same_video_not_assigned_twice_to_same_account(db, vertical_video):
    a = _acc(db)
    ig = _acc(db, platform="instagram", ext="1784", name="IG")
    v = library.ingest_file(db, vertical_video)
    library.assign(db, v, [a.id, ig.id])            # same video to several destinations: fine
    with pytest.raises(library.DuplicatePublication):
        library.assign(db, v, [a.id])
    again = library.assign(db, v, [a.id], allow_duplicate=True)   # explicit authorisation
    assert again[0].allow_duplicate


def test_global_schedule_change_and_reflow_after_pause(db, vertical_video):
    set_setting(db, "global_schedule", {"times": ["08:00", "12:00", "20:00"], "days": list(range(7))})
    a = _acc(db)
    v = library.ingest_file(db, vertical_video)
    pub = library.assign(db, v, [a.id])[0]
    pub.scheduled_at = dt.datetime(2020, 1, 1, 11, 0)   # long overdue (account was paused)
    db.flush()
    assert reflow_overdue(db, a) == 1
    local = pub.scheduled_at.replace(tzinfo=dt.timezone.utc).astimezone(ZRH)
    assert pub.scheduled_at > dt.datetime(2026, 1, 1) and local.hour in (8, 12, 20)
