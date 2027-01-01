"""Background worker: a single thread inside the API process (or run alone: python -m app.worker).

Every WORKER_INTERVAL_SECONDS it: imports new files from the inbox, keeps tokens fresh,
re-slots overdue items, prepares drafts (metadata + thumbnails) and advances due publications.
All state is in the database, so a restart loses nothing.
"""
from __future__ import annotations

import logging
import threading
import time

from sqlalchemy import select

from .config import config
from .db import SessionLocal, init_db
from .models import DRAFT, Account, Publication
from .services import accounts as account_service
from .services import library, publisher
from .services.activity import log
from .services.scheduling import reflow_overdue

logger = logging.getLogger("autopost.worker")


class Worker:
    def __init__(self, interval: int | None = None):
        self.interval = interval or config.worker_interval_seconds
        self._stop = threading.Event()
        self._wake = threading.Event()
        self._thread: threading.Thread | None = None
        self._lock = threading.Lock()
        self.last_tick: float | None = None
        self.last_error: str = ""
        self._last_token_check = 0.0

    # ---------------------------------------------------------------
    def tick(self) -> dict:
        """One full pass. Safe to call manually (the dashboard's 'Run now')."""
        stats = {"imported": 0, "prepared": 0, "advanced": 0, "reflowed": 0}
        if not self._lock.acquire(blocking=False):
            return {**stats, "busy": True}
        db = SessionLocal()
        errors: list[str] = []

        def stage(name, fn):
            # each stage is isolated: a failure in one never stops the others
            try:
                fn()
                db.commit()
            except Exception as exc:
                db.rollback()
                errors.append(f"{name}: {exc!r}")
                logger.exception("worker stage %s failed", name)
                try:
                    log(db, f"Worker error in {name}: {exc!r}", level="error", category="system")
                    db.commit()
                except Exception:  # pragma: no cover
                    db.rollback()

        def do_import():
            stats["imported"] = len(library.scan_inbox(db))

        def do_tokens():
            if time.time() - self._last_token_check > 3600:
                account_service.refresh_tokens(db)
                self._last_token_check = time.time()

        def do_reflow():
            for account in db.scalars(select(Account).where(Account.paused.is_(False))).all():
                stats["reflowed"] += reflow_overdue(db, account)

        def do_prepare():
            drafts = db.scalars(select(Publication).where(Publication.status == DRAFT).order_by(Publication.id).limit(5)).all()
            for pub in drafts:
                publisher.step(db, pub)
                stats["prepared"] += 1

        def do_publish():
            for pub in publisher.due_publications(db):
                publisher.step(db, pub)
                stats["advanced"] += 1

        try:
            for name, fn in (("import", do_import), ("tokens", do_tokens), ("reflow", do_reflow),
                             ("prepare", do_prepare), ("publish", do_publish)):
                stage(name, fn)
            self.last_error = "; ".join(errors)
        finally:
            db.close()
            self.last_tick = time.time()
            self._lock.release()
        return stats

    def _run(self) -> None:
        db = SessionLocal()
        try:
            publisher.recover_after_restart(db)
        finally:
            db.close()
        while not self._stop.is_set():
            self.tick()
            self._wake.wait(self.interval)
            self._wake.clear()

    def start(self) -> None:
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, name="autopost-worker", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._stop.set()
        self._wake.set()
        if self._thread:
            self._thread.join(timeout=10)

    def wake(self) -> None:
        self._wake.set()

    @property
    def running(self) -> bool:
        return bool(self._thread and self._thread.is_alive())


worker = Worker()


if __name__ == "__main__":  # standalone worker process (e.g. a separate container)
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    init_db()
    worker.start()
    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        worker.stop()
