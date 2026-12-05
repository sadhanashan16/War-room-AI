"""Upgrade Priority Advisor (rule-based) and Upgrade Schedule Planner."""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.agents.upgrade_agent import UpgradeEconomyAgent
from app.database.session import utcnow
from app.models import UpgradeRecommendation, UpgradeSchedule, User, VillageProfile
from app.repositories import Repository
from app.schemas.upgrade import ScheduleItemIn, SchedulePlanIn
from app.services.village_service import VillageService
from app.utils.game_knowledge import (
    DEFENSE_PRIORITY,
    MAX_LEVEL_BY_TH_HINT,
    OFFENSE_PRIORITY,
    UPGRADE_BASE,
    th_multiplier,
)


def _aware(dt: datetime) -> datetime:
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


class UpgradeService:
    def __init__(self, db: Session):
        self.db = db
        self.rec_repo = Repository(UpgradeRecommendation, db)
        self.sched_repo = Repository(UpgradeSchedule, db)

    def _estimate_cost_hours(self, kind: str, th: int, level: int) -> tuple[str, int, float]:
        base = UPGRADE_BASE[kind]
        mult = th_multiplier(th) * (0.7 + 0.05 * max(level, 1))
        return base["resource"], int(base["cost"] * mult), round(base["hours"] * mult, 1)

    def _score_item(self, kind: str, name: str, level: int, max_lv: int | None, v: VillageProfile) -> tuple[float, str, str]:
        goals = set(v.goals or ["war"])
        offense_w = OFFENSE_PRIORITY.get(name, 0.55 if kind in ("troop", "spell", "hero") else 0.35)
        defense_w = DEFENSE_PRIORITY.get(name, 0.3)
        score = offense_w * (1.2 if "war" in goals else 1.0) + defense_w * (1.1 if "trophy" in goals else 0.8)

        cap = max_lv or (MAX_LEVEL_BY_TH_HINT.get(v.town_hall_level, 50) if kind == "hero" else v.town_hall_level + 2)
        gap = max(cap - level, 0)
        score += min(gap * 0.04, 0.35)

        res_type, cost, _ = self._estimate_cost_hours(kind, v.town_hall_level, level)
        avail = getattr(v, res_type, 0)
        affordable = avail >= cost
        if affordable:
            score += 0.15
        if kind in ("building", "hero") and v.builders_available > 0:
            score += 0.1

        reason = (
            f"{'War/offense' if offense_w >= defense_w else 'Defensive'} priority for TH{v.town_hall_level}; "
            f"level {level} (gap ~{gap}); {'affordable now' if affordable else f'needs {cost:,} {res_type}'}."
        )
        benefit = f"Raises {name} to level {level + 1}, improving {'attack power' if kind != 'building' or offense_w >= defense_w else 'base defense'}."
        return round(score, 3), reason, benefit

    def generate_priorities(self, user: User, limit: int = 10) -> list[UpgradeRecommendation]:
        v = VillageService(self.db).get(user)
        # Clear previous pending recommendations before regenerating
        old = list(self.db.scalars(
            select(UpgradeRecommendation).where(
                UpgradeRecommendation.user_id == user.id, UpgradeRecommendation.status == "pending"
            )
        ).all())
        for o in old:
            self.db.delete(o)
        self.db.flush()

        env = UpgradeEconomyAgent().recommend_and_schedule(
            town_hall_level=v.town_hall_level,
            builders_total=v.builders_total,
            builders_available=v.builders_available,
            resources={"gold": v.gold, "elixir": v.elixir, "dark_elixir": v.dark_elixir},
            goals=v.goals or ["war"],
            items=[
                {"kind": kind, "name": it.name, "level": it.level, "max_level": it.max_level, "is_upgrading": it.is_upgrading}
                for kind, items in [("hero", v.heroes), ("building", v.buildings), ("troop", v.troops), ("spell", v.spells)]
                for it in items
            ],
            active_upgrades=VillageService.active_upgrades(v),
            limit=limit,
        )
        saved = []
        for idx, c in enumerate(env.output["recommendations"], start=1):
            saved.append(self.rec_repo.create(
                user_id=user.id, priority=idx,
                target_type=c["target_type"], target_name=c["target_name"],
                current_level=c["current_level"], target_level=c["target_level"],
                priority_score=c["priority_score"], reason=c["reason"],
                resource_type=c["resource_type"], resource_cost=c["resource_cost"],
                duration_hours=c["duration_hours"], estimate_note=c["estimate_warning"],
                expected_benefit=c["expected_benefit"], dependencies=c["dependencies"],
                data_source="rule_based_estimates", status="pending",
            ))
        return saved

    def list_recommendations(self, user: User, page: int, page_size: int):
        return self.rec_repo.list_owned(
            user.id, order_by=UpgradeRecommendation.priority.asc(), page=page, page_size=page_size
        )

    def generate_schedule(self, user: User, data: SchedulePlanIn) -> list[UpgradeSchedule]:
        v = VillageService(self.db).get(user)
        recs = list(self.db.scalars(
            select(UpgradeRecommendation)
            .where(UpgradeRecommendation.user_id == user.id, UpgradeRecommendation.status == "pending")
            .order_by(UpgradeRecommendation.priority.asc())
        ).all())
        if not recs:
            recs = self.generate_priorities(user, limit=data.max_items)

        start_base = _aware(data.start_at or utcnow())
        slot_free = {slot: start_base for slot in range(1, v.builders_total + 1)}
        # Account for active building/hero upgrades occupying builders
        for idx, active in enumerate(VillageService.active_upgrades(v)):
            if active["kind"] in ("building", "hero") and idx < v.builders_total and active["completes_at"]:
                slot_free[idx + 1] = max(slot_free[idx + 1], _aware(active["completes_at"]))

        resources = {"gold": v.gold, "elixir": v.elixir, "dark_elixir": v.dark_elixir}
        created: list[UpgradeSchedule] = []
        for rec in recs[:data.max_items]:
            avail = resources.get(rec.resource_type, 0)
            sufficient = avail >= rec.resource_cost
            if data.include_only_affordable and not sufficient:
                continue
            if sufficient:
                resources[rec.resource_type] = avail - rec.resource_cost

            if rec.target_type in ("troop", "spell"):
                slot = 0  # Laboratory slot
                start_at = max([c.end_at for c in created if c.builder_slot == 0] or [start_base])
            else:
                slot = min(slot_free, key=lambda s: slot_free[s])
                start_at = slot_free[slot]

            end_at = start_at + timedelta(hours=rec.duration_hours)
            if slot > 0:
                slot_free[slot] = end_at

            conflicts = []
            if not sufficient:
                conflicts.append(f"Insufficient {rec.resource_type}: need {rec.resource_cost:,}, have {avail:,}.")
            if rec.dependencies:
                conflicts.extend(rec.dependencies)

            sched = self.sched_repo.create(
                user_id=user.id, recommendation_id=rec.id,
                target_type=rec.target_type, target_name=rec.target_name,
                builder_slot=slot, start_at=start_at, end_at=end_at,
                resource_type=rec.resource_type, resource_cost=rec.resource_cost,
                resources_sufficient=sufficient, status="planned", conflicts=conflicts,
            )
            created.append(sched)
        return created

    def add_schedule_item(self, user: User, data: ScheduleItemIn) -> UpgradeSchedule:
        v = VillageService(self.db).get(user)
        start_at = _aware(data.start_at)
        end_at = start_at + timedelta(hours=data.duration_hours)
        existing = list(self.db.scalars(
            select(UpgradeSchedule).where(
                UpgradeSchedule.user_id == user.id,
                UpgradeSchedule.builder_slot == data.builder_slot,
                UpgradeSchedule.status == "planned",
            )
        ).all())
        conflicts = []
        for ex in existing:
            if _aware(ex.start_at) < end_at and start_at < _aware(ex.end_at):
                conflicts.append(f"Builder slot {data.builder_slot} overlaps with {ex.target_name} ({ex.start_at.isoformat()} - {ex.end_at.isoformat()}).")
        avail = getattr(v, data.resource_type, 0)
        sufficient = avail >= data.resource_cost
        if not sufficient:
            conflicts.append(f"Insufficient {data.resource_type}: need {data.resource_cost:,}, have {avail:,}.")
        return self.sched_repo.create(
            user_id=user.id, recommendation_id=data.recommendation_id,
            target_type=data.target_type, target_name=data.target_name,
            builder_slot=data.builder_slot, start_at=start_at, end_at=end_at,
            resource_type=data.resource_type, resource_cost=data.resource_cost,
            resources_sufficient=sufficient, status="planned", conflicts=conflicts, notes=data.notes,
        )

    def list_schedule(self, user: User, page: int, page_size: int):
        return self.sched_repo.list_owned(user.id, order_by=UpgradeSchedule.start_at.asc(), page=page, page_size=page_size)

    def delete_schedule(self, user: User, schedule_id: int) -> None:
        self.sched_repo.delete(self.sched_repo.get_owned(schedule_id, user.id))
