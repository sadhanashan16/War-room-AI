"""AutomationService: manages job registry, execution history, enable/disable controls, and manual/event triggers."""
from __future__ import annotations

from typing import Any

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.automation.jobs import (
    adaptive_intelligence_update_job,
    feedback_processing_job,
    game_data_refresh_job,
    player_data_refresh_job,
    upgrade_reevaluation_job,
    war_briefing_job,
)
from app.automation.registry import JobSpec, job_registry
from app.core.config import settings
from app.core.exceptions import NotFoundError
from app.models import AutomationExecution, AutomationJob, User

DEFAULT_SPECS = [
    JobSpec("game_data_refresh", "Validate game knowledge and permitted CoC API metadata.", game_data_refresh_job, 3600),
    JobSpec("player_data_refresh", "Refresh player profiles via official CoC API when configured.", player_data_refresh_job, 900),
    JobSpec("feedback_processing", "Sync recorded attack outcomes and feedback into player memory.", feedback_processing_job, 300),
    JobSpec("adaptive_intelligence_update", "Recompute stats, behaviour profiles, and recommendations.", adaptive_intelligence_update_job, 600),
    JobSpec("upgrade_reevaluation", "Complete finished upgrades and refresh upgrade priorities.", upgrade_reevaluation_job, 300),
    JobSpec("war_briefing", "Generate war briefing and run orchestration when needed.", war_briefing_job, 900),
]

for _spec in DEFAULT_SPECS:
    if job_registry.get(_spec.name) is None:
        job_registry.register(_spec)

# Backward-compatible job name aliases mapped to canonical Phase 3 jobs
LEGACY_ALIASES = {
    "refresh_village_upgrades": "upgrade_reevaluation",
    "refresh_intelligence_snapshots": "adaptive_intelligence_update",
    "sync_battles_to_memory": "feedback_processing",
}


class AutomationService:
    def __init__(self, db: Session):
        self.db = db

    @staticmethod
    def _resolve_name(job_name: str) -> str:
        canonical = LEGACY_ALIASES.get(job_name, job_name)
        if job_registry.get(canonical) is None:
            raise NotFoundError(f"Automation job '{job_name}' not found")
        return canonical

    def list_jobs(self) -> list[str]:
        return [s.name for s in job_registry.all_specs()] + list(LEGACY_ALIASES.keys())

    def list_user_jobs(self, user: User) -> list[AutomationJob]:
        rows = []
        for spec in job_registry.all_specs():
            rows.append(job_registry.ensure_job_row(self.db, spec, user_id=user.id))
        return rows

    def set_job_enabled(self, user: User, job_name: str, enabled: bool, interval_seconds: int | None = None) -> AutomationJob:
        canonical = self._resolve_name(job_name)
        spec = job_registry.get(canonical)
        if spec is None:
            raise NotFoundError(f"Unknown automation job: {job_name}")
        row = job_registry.ensure_job_row(self.db, spec, user_id=user.id)
        row.enabled = enabled
        if interval_seconds is not None:
            row.interval_seconds = max(interval_seconds, 10)
        self.db.flush()
        return row

    def run_job(self, job_name: str, *, user: User | None = None, trigger_type: str = "manual") -> dict[str, Any]:
        canonical = self._resolve_name(job_name)
        ev = job_registry.execute(
            self.db, canonical, user_id=user.id if user else None, trigger_type=trigger_type
        )
        res = dict(ev.result or {})
        # Preserve backward-compatible keys for legacy aliases
        if job_name == "refresh_intelligence_snapshots" and "users_updated" in res:
            res["users_refreshed"] = res["users_updated"]
        return {
            "job": job_name,
            "canonical_job": canonical,
            "execution_id": ev.id,
            "status": ev.status,
            "attempts": ev.attempts,
            "duration_ms": ev.duration_ms,
            "error_message": ev.error_message,
            "result": res,
        }

    def run_all(self, *, user: User | None = None, trigger_type: str = "scheduled") -> dict[str, Any]:
        out: dict[str, Any] = {}
        for spec in job_registry.all_specs():
            ev = job_registry.execute(
                self.db, spec.name, user_id=user.id if user else None, trigger_type=trigger_type
            )
            out[spec.name] = ev.result if ev.status == "completed" else {"status": ev.status, "error": ev.error_message}
        # Populate legacy summary keys when called without user scope
        if user is None:
            out["refresh_village_upgrades"] = out.get("upgrade_reevaluation", {})
            iu = out.get("adaptive_intelligence_update", {})
            out["refresh_intelligence_snapshots"] = {"users_refreshed": iu.get("users_updated", 0)}
            fp = out.get("feedback_processing", {})
            out["sync_battles_to_memory"] = {"memories_synced": fp.get("memories_synced", 0)}
        return out

    def trigger_event(self, event_name: str, *, user: User | None = None) -> list[dict[str, Any]]:
        """Event-triggered job routing (e.g., battle_completed, village_updated)."""
        event_map = {
            "battle_completed": ["feedback_processing", "adaptive_intelligence_update"],
            "village_updated": ["upgrade_reevaluation"],
            "base_analyzed": ["war_briefing"],
        }
        targets = event_map.get(event_name, [])
        return [self.run_job(name, user=user, trigger_type="event") for name in targets]

    def list_history(
        self, user: User, *, job_name: str | None = None, page: int = 1, page_size: int = 20
    ) -> tuple[list[AutomationExecution], int]:
        stmt = select(AutomationExecution).where(AutomationExecution.user_id == user.id)
        if job_name:
            stmt = stmt.where(AutomationExecution.job_name == self._resolve_name(job_name))
        total = self.db.scalar(select(func.count()).select_from(stmt.subquery())) or 0
        stmt = stmt.order_by(AutomationExecution.id.desc()).offset((page - 1) * page_size).limit(page_size)
        return list(self.db.scalars(stmt).all()), total

    def status(self, user: User) -> dict[str, Any]:
        jobs = self.list_user_jobs(user)
        return {
            "automation_enabled": settings.AUTOMATION_ENABLED,
            "interval_seconds": settings.AUTOMATION_INTERVAL_SECONDS,
            "jobs_count": len(jobs),
            "enabled_jobs": [j.job_name for j in jobs if j.enabled],
            "disabled_jobs": [j.job_name for j in jobs if not j.enabled],
        }
