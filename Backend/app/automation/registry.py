"""Automation job registry with concurrency protection, bounded retries, and execution history."""
from __future__ import annotations

import logging
import threading
import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database.session import utcnow
from app.models.automation import AutomationExecution, AutomationJob

logger = logging.getLogger("warroom.automation.registry")


@dataclass(frozen=True)
class JobSpec:
    name: str
    description: str
    fn: Callable[..., dict[str, Any]]
    default_interval_seconds: int = 300
    max_retries: int = 2
    backoff_base_seconds: float = 0.05


class JobRegistry:
    def __init__(self):
        self._jobs: dict[str, JobSpec] = {}
        self._locks: dict[str, threading.Lock] = {}
        self._meta_lock = threading.Lock()

    def register(self, spec: JobSpec) -> None:
        self._jobs[spec.name] = spec

    def get(self, name: str) -> JobSpec | None:
        return self._jobs.get(name)

    def all_specs(self) -> list[JobSpec]:
        return list(self._jobs.values())

    def _lock_for(self, key: str) -> threading.Lock:
        with self._meta_lock:
            if key not in self._locks:
                self._locks[key] = threading.Lock()
            return self._locks[key]

    def ensure_job_row(self, db: Session, spec: JobSpec, user_id: int | None = None) -> AutomationJob:
        row = db.scalar(
            select(AutomationJob).where(
                AutomationJob.job_name == spec.name,
                AutomationJob.user_id == user_id if user_id is not None else AutomationJob.user_id.is_(None),
            )
        )
        if row is None:
            row = AutomationJob(
                user_id=user_id,
                job_name=spec.name,
                description=spec.description,
                enabled=True,
                interval_seconds=spec.default_interval_seconds,
                config={},
            )
            db.add(row)
            db.flush()
        return row

    def execute(
        self,
        db: Session,
        name: str,
        *,
        user_id: int | None = None,
        trigger_type: str = "manual",
        max_retries: int | None = None,
    ) -> AutomationExecution:
        spec = self._jobs[name]
        job_row = self.ensure_job_row(db, spec, user_id=user_id)

        if not job_row.enabled and trigger_type == "scheduled":
            ev = AutomationExecution(
                job_id=job_row.id,
                user_id=user_id,
                job_name=name,
                trigger_type=trigger_type,
                status="skipped",
                attempts=0,
                started_at=utcnow(),
                completed_at=utcnow(),
                duration_ms=0.0,
                result={"reason": "job_disabled"},
            )
            db.add(ev)
            db.flush()
            return ev

        lock_key = f"{name}:{user_id if user_id is not None else 'global'}"
        lock = self._lock_for(lock_key)
        if not lock.acquire(blocking=False):
            ev = AutomationExecution(
                job_id=job_row.id,
                user_id=user_id,
                job_name=name,
                trigger_type=trigger_type,
                status="skipped",
                attempts=0,
                started_at=utcnow(),
                completed_at=utcnow(),
                duration_ms=0.0,
                result={"reason": "already_running"},
            )
            db.add(ev)
            db.flush()
            return ev

        t0 = time.perf_counter()
        started = utcnow()
        retries = spec.max_retries if max_retries is None else max_retries
        attempts = 0
        last_err: str | None = None
        result_data: dict[str, Any] = {}

        try:
            for attempt in range(1, retries + 2):
                attempts = attempt
                try:
                    result_data = spec.fn(db, user_id=user_id)
                    last_err = None
                    break
                except Exception as exc:  # noqa: BLE001
                    last_err = f"{type(exc).__name__}: {exc}"
                    logger.warning("Job %s attempt %s/%s failed: %s", name, attempt, retries + 1, last_err)
                    if attempt <= retries:
                        time.sleep(spec.backoff_base_seconds * (2 ** (attempt - 1)))

            elapsed = round((time.perf_counter() - t0) * 1000, 2)
            completed = utcnow()
            status = "failed" if last_err else "completed"

            job_row.last_run_at = completed
            job_row.last_status = status
            job_row.last_error = last_err
            if status == "completed":
                job_row.last_success_at = completed

            ev = AutomationExecution(
                job_id=job_row.id,
                user_id=user_id,
                job_name=name,
                trigger_type=trigger_type,
                status=status,
                attempts=attempts,
                started_at=started,
                completed_at=completed,
                duration_ms=elapsed,
                result=result_data if not last_err else {},
                error_message=last_err,
            )
            db.add(ev)
            db.flush()
            return ev
        finally:
            lock.release()


job_registry = JobRegistry()
