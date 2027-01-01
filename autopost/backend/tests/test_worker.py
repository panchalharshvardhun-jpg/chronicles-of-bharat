import shutil

from app.config import config
from app.models import Account
from app.services import library
from app.worker import Worker


def test_one_broken_account_does_not_stop_the_worker(db, vertical_video, vertical_video_2):
    # Instagram account without a usable token (e.g. half-finished connection)
    db.add(Account(platform="instagram", external_id="1", name="broken", auth_status="connected", token_enc=""))
    yt = Account(platform="youtube", external_id="UC1", name="ok", auth_status="connected")
    db.add(yt)
    db.commit()
    v = library.ingest_file(db, vertical_video)
    library.assign(db, v, [yt.id])
    db.commit()
    config.inbox_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy(vertical_video_2, config.inbox_dir / "k.mp4")
    w = Worker(interval=1)
    w.tick()
    stats = w.tick()                      # second pass imports the (now size-stable) inbox file
    assert stats["imported"] == 1
    db.expire_all()
    assert v.publications[0].status == "awaiting_approval"   # draft was prepared despite the broken account
