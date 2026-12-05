"""Lightweight async background scheduler integrated with FastAPI lifespan."""
from __future__ import annotations

import asyncio
import logging
import threading

from app.automation.service import AutomationService
from app.database.session import SessionLocal

logger = logging.getLogger("warroom.automation.scheduler")

_GLOBAL_SCHEDULER_LOCK = threading.Lock()
_ACTIVE_SCHEDULER_ID: int | None = None


class AutomationScheduler:
    def __init__(self, interval_seconds: int = 300):
        self.interval_seconds = max(interval_seconds, 5)
        self._task: asyncio.Task | None = None
        self._running = False

    @property
    def is_running(self) -> bool:
        return self._running and self._task is not None and not self._task.done()

    async def _loop(self) -> None:
        while self._running:
            try:
                db = SessionLocal()
                try:
                    AutomationService(db).run_all(trigger_type="scheduled")
                    db.commit()
                except Exception:
                    db.rollback()
                    logger.exception("Automation cycle failed")
                finally:
                    db.close()
            except Exception:
                logger.exception("Automation scheduler error")
            await asyncio.sleep(self.interval_seconds)

    def start(self) -> bool:
        global _ACTIVE_SCHEDULER_ID
        with _GLOBAL_SCHEDULER_LOCK:
            if self.is_running or (_ACTIVE_SCHEDULER_ID is not None and _ACTIVE_SCHEDULER_ID != id(self)):
                logger.info("Duplicate scheduler start skipped")
                return False
            self._running = True
            self._task = asyncio.create_task(self._loop(), name="warroom-automation-scheduler")
            _ACTIVE_SCHEDULER_ID = id(self)
            logger.info("Automation scheduler started (interval=%ss)", self.interval_seconds)
            return True

    async def stop(self) -> None:
        global _ACTIVE_SCHEDULER_ID
        self._running = False
        if self._task is not None:
            self._task.cancel()
            try:
                await self._task
            except asyncio.CancelledError:
                pass
            self._task = None
        with _GLOBAL_SCHEDULER_LOCK:
            if _ACTIVE_SCHEDULER_ID == id(self):
                _ACTIVE_SCHEDULER_ID = None
        logger.info("Automation scheduler stopped")
